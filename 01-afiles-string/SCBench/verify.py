"""Check both ZIPs, String frames and the full set of materialized candidates."""
from collections import defaultdict
from struct import unpack_from,iter_unpack
from zipfile import ZipFile
from build import OUT,inputs,encode_sample
from dictionary import decode

def packaged(name):
    with ZipFile(OUT/(name+'.hpappdir.zip')) as z:
        assert z.testzip() is None
        files={k.split('/')[-1]:z.read(k) for k in z.namelist()}
        assert len(files)==len(z.namelist()) and all(k.startswith(name+'.hpappdir/') for k in z.namelist())
    for fn,b in files.items():
        assert (OUT/(name+'.hpappdir')/fn).read_bytes()==b
    text=(OUT/(name+'.ppl')).read_text(encoding='utf8')
    assert files[name+'.hpappprgm'].count((text+'\0').encode('utf-16le'))==1
    assert 'START()' in text and '#PYTHON' not in text
    for k,b in files.items():
        if k.endswith('.s'):
            assert unpack_from('<HHI',b)==(65535,2,len(b)//2-5) and b[-2:]==b'\0\0'
    return files

def check():
    orig=inputs()
    fast=packaged('SCFast')
    bench=packaged('SCBench')
    assert bench['dict.bin']==orig['dict.bin']
    assert bench['raw.bin']==encode_sample()
    for name,nb in [('raw.s',16384),('m32.s',32768),('m64.s',65536)]:
        assert bench[name][8:-2]==bench['raw.bin'][:nb]
    assert all(bench[k]==v for k,v in fast.items() if k.endswith('.s'))
    def units(name):
        return [v[0] for v in iter_unpack('<H',fast[name+'.s'][8:-2])]
    syl,chars,records=decode(orig['dict.bin'])
    t=fast['keys.s'][8:-2].decode('utf-16le')
    assert len(t)==3409
    keys=[t[p+1:p+7].rstrip() for p in range(0,len(t),7)]
    assert keys[:len(syl)]==syl and len(set(keys))==len(keys)
    assert set(keys)=={s[:i] for s in syl for i in range(1,len(s)+1)}
    pool=units('han')
    meta=units('meta')
    pages={i:units('w'+str(i)) for i in range(1,16)}
    # Reconstruct expected groups independently from the original ID ranges.
    ref=defaultdict(list)
    valid=[]
    for x,key in enumerate(keys):
        valid.append([i for i,s in enumerate(syl) if (s==key if key in syl else s.startswith(key))])
    expanded=[[k for k,v in enumerate(valid) if i in v] for i in range(len(syl))]
    for seq,w in records:
        for ka in expanded[seq[0]]:
            for kb in expanded[seq[1]]:
                ref[ka,kb].append((seq[2:],w))
    expected=len(ref)
    n=0
    for x,key in enumerate(keys):
        lo,hi,cp,nc,pid,start,c=meta[7*x:7*x+7]
        assert valid[x]==list(range(lo-1,hi))
        a=[e for si in valid[x] for e in chars[si]]
        if key not in syl:a.sort()
        assert pool[cp-1:cp-1+nc]==[v for _,v in a]
        p=pages[pid]
        base=start+2*c
        for j in range(c):
            y=p[start-1+j]-1025
            l,r=p[start-1+c+j:start+1+c+j]
            assert 0<=l<r<=len(p)-base and r-l+nc<=len(pool)
            b=p[base+l:base+r]
            assert b[0]%2==0
            out=[]
            i=1+b[0]
            while i<len(b):
                size=b[i]
                assert 3<=size<=7
                out.append((tuple(v-1 for v in b[i+1:i+size-1]),tuple(b[i+size-1:i+2*size-1])))
                i+=2*size-1
            assert i==len(b)
            out.extend(((),tuple(b[k:k+2])) for k in range(1,1+b[0],2))
            assert out==sorted(ref.pop((x,y)),key=lambda w:-len(w[1])),(key,keys[y])
            n+=len(out)
    assert not ref
    print(f'PASS: {len(syl)} syllables, {sum(map(len,chars))} character records, {len(records)} words')
    print(f'PASS: {len(keys)} single groups, {expected} pair groups, {n} ordered records including prefix expansions')
    print('PASS: both packages, raw samples, source equality and native String frames')
if __name__=='__main__':check()
