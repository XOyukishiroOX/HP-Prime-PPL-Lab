"""Build PakBench from its PPL source and deterministic binary test vectors."""
from pathlib import Path
from struct import pack, pack_into, unpack_from
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from hashlib import sha256
from io import BytesIO
from random import Random
from PIL import Image, ImageDraw
import json, sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'dist'
APP = OUT/'PakBench.hpappdir'
PREFIX = 'PNG\0'.encode('utf-16le')
def string(data, kind=2):
    d = data+bytes(len(data)%2)
    return pack('<HHI',0xffff,kind,len(d)//2)+d+bytes(2)

def objects(items, alt=False):
    header = (0xfffe,0x16) if alt else (0xffff,6)
    return pack('<HHI',*header,len(items))+b''.join(reversed(items))

def words_to_png(b):
    assert len(b)==8192
    rgb=bytearray(4096*3)
    rgb[1::3],rgb[2::3]=b[1::2],b[::2]
    stream=BytesIO()
    Image.frombytes('RGB',(4096,1),bytes(rgb)).save(stream,'PNG',compress_level=9)
    return stream.getvalue()

def picture():
    # Integer colour ramps, edges, flat fields, and two independent corner markers.
    pic=Image.new("RGB",(320,240))
    pic.putdata([((x*3+y)%256,(x//16*17)%256,(y*3+x//3)%256)
                 for y in range(240) for x in range(320)])
    pen=ImageDraw.Draw(pic)
    for i,col in enumerate(['#072744','#227696','#38c3ae','#ffcf6a','#fb7554']):
        pen.rectangle((16+58*i,72,71+58*i,167),col)
    for x in range(0,320,8):
        pen.line((x,192,x,216),fill='white',width=x//80+1)
    pen.rectangle((0,0,31,31),'white')
    pen.rectangle((288,208,319,239),'black')
    return pic

def encoded(img,fmt,**kw):
    fp=BytesIO()
    img.save(fp,fmt,**kw)
    return fp.getvalue()

def fixtures():
    files={}
    data=bytearray(pack('<16384H',*(i*251%65536 for i in range(16384))))
    for j in range(8):
        # One fixed NUL, one interior NUL, one 0xffff and distinct tail per block.
        pack_into('<4H',data,4096*j,0,400+j,0xffff,0)
    data=bytes(data)
    page = data[:16384]
    pieces=[page[i:i+4096] for i in range(0,16384,4096)]
    files['bytes.bin']=data
    files['next.s']=string(data[16384:])
    files['odd.s']=string(data[1:16385])
    files['oddref.s']=string(data[4097:8193])
    files['cross.s']=string(data[14336:18432])
    for k in (2,18):
        files[f's{k:02x}.s']=string(page,k)
        for alt in (False,True):
            files[f'l{22 if alt else 6:02x}{k:02x}.pak']=objects(
                [string(x,k) for x in pieces],alt)
    files['text.s']=string(pack('<4096H',*(19968+(i*31)%8000 for i in range(4096))))
    pic=picture()
    files['grid.png']=encoded(pic,'PNG',compress_level=9)
    files['grid.jpg']=encoded(pic,'JPEG',quality=86,subsampling=2,progressive=False)
    files['picp.s']=string(PREFIX+files['grid.png'])
    files['picj.s']=string(PREFIX+files['grid.jpg'])
    files['pics.pak']=objects([files['picp.s'],files['picj.s']])
    rng=Random(5071)
    seq=[0,65535,1,0,0x8000,0xD800,0xDC00,0x7FFF]
    low=pack('<4096H',*(seq+[19968+((i*7+i//83)%127) for i in range(4088)]))
    high=pack('<8H',*seq)+rng.randbytes(8176)
    for name,d in [('low',low),('high',high)]:
        files[name+'.s']=string(d)
        files[name+'.p']=string(PREFIX+words_to_png(d))
    return files

def source_record(s):
    t=bytearray((ROOT/'templates/Main.template').read_bytes())
    ends={p+4+unpack_from('<I',t,p)[0] for p in (48,56,144)}
    assert len(ends)==1 and t[148:152]==bytes.fromhex('9b00c000')
    raw=(s+'\0').encode('utf-16le')
    t[152:ends.pop()]=raw
    for p in (48,56,144):
        pack_into('<I',t,p,152+len(raw)-p-4)
    return bytes(t)

def verify(files):
    def unstr(b,k=2):
        assert unpack_from('<HHI',b)==(65535,k,(len(b)-10)//2)
        assert len(b)%2==0 and b[-2:]==bytes(2)
        return b[8:-2]
    def items(b,k,alt):
        mark,kind,n=unpack_from('<HHI',b)
        assert (mark,kind)==((65534,22) if alt else (65535,6))
        p=8
        result=[]
        for i in range(n):
            q=p+10+2*unpack_from('<I',b,p+4)[0]
            result.append(unstr(b[p:q],k))
            p=q
        assert p==len(b)
        return result[::-1]
    raw=files['bytes.bin']
    for k in (2,18):
        assert unstr(files[f's{k:02x}.s'],k)==raw[:16384]
        for a in (False,True):
            parts=items(files[f'l{22 if a else 6:02x}{k:02x}.pak'],k,a)
            assert len(parts)==4 and b''.join(parts)==raw[:16384]
    assert unstr(files['odd.s'])[4096:8192]==unstr(files['oddref.s'])==raw[4097:8193]
    assert raw[14336:18432]==unstr(files['cross.s'])==raw[14336:16384]+unstr(files['next.s'])[:2048]
    for b,ext,key in zip(items(files['pics.pak'],2,False),('png','jpg'),('p','j'),strict=True):
        body=files['grid.'+ext]
        assert b==unstr(files['pic'+key+'.s'])==PREFIX+body+bytes(len(body)%2)
        with Image.open(BytesIO(b[8:])) as image:
            image.load()
            assert image.size==(320,240)
    for name in ('low','high'):
        payload=unstr(files[name+'.p'])
        assert payload.startswith(PREFIX)
        image=Image.open(BytesIO(payload[8:]))
        rgb=image.tobytes()
        assert image.size==(4096,1) and not any(rgb[0::3])
        assert pack('<4096H',*(g*256+b for g,b in zip(rgb[1::3],rgb[2::3])))==unstr(files[name+'.s'])

def archive(path,files):
    with ZipFile(path,'w') as z:
        for name,b in sorted(files.items()):
            z.writestr(ZipInfo(name),b,compress_type=ZIP_DEFLATED)
    with ZipFile(path) as z:
        assert z.testzip() is None and all(z.read(k)==v for k,v in files.items())
    print(path.name, path.stat().st_size,sha256(path.read_bytes()).hexdigest())

def build():
    APP.mkdir(parents=True,exist_ok=True)
    files=fixtures()
    verify(files)
    source=(ROOT/'PakBench.ppl').read_text(encoding='utf-8')
    assert not any(w in source.upper() for w in ('#CAS','HPPRIME','DEBUG(','PYTHON'))
    prgm=source_record(source)
    if '--compiled' in sys.argv:
        prgm=(ROOT/'evidence/PakBench.hpappprgm').read_bytes()
        match=(source+'\0').encode('utf-16le')
        assert prgm.find(match)>152 and prgm.count(match)==1
    files['PakBench.hpappprgm']=prgm
    files['PakBench.hpapp']=(ROOT/'templates/Blank.hpapp').read_bytes()
    for name,b in files.items():
        (APP/name).write_bytes(b)
    assert set(files)=={f.name for f in APP.iterdir()}
    meta={k:dict(bytes=len(v),sha256=sha256(v).hexdigest()) for k,v in sorted(files.items())}
    (OUT/'manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    print('verified',len(files),'files',sum(map(len,files.values())),'B')
    print({k:len(files[k]) for k in ('grid.png','grid.jpg','low.p','high.p')})
    archive(OUT/'PakBench.hpappdir.zip',{APP.name+'/'+k:b for k,b in files.items()})

if __name__=='__main__':
    build()
