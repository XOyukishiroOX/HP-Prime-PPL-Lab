"""Build on PC with Python >=3.10, standard library only."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
from struct import pack, unpack_from
import re

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"

def program(template, text):
    # Keep only the original app's blank state, Main source record and view metadata.
    pos = template.index(bytes.fromhex("be004001")) - 4
    end = pos + 4 + unpack_from("<I", template, pos)[0]
    body = bytearray(template[:48]+template[pos:pos+104])
    assert body[148:]==bytes.fromhex("9b00c000")
    body += (text+"\0").encode("utf-16le")
    for p in (48,56,144):
        body[p:p+4]=pack("<I",len(body)-p-4)
    return bytes(body)+template[end:]

def native(data):
    assert len(data)%2==0
    return pack("<HHI",65535,2,len(data)//2)+data+b"\0\0"

def release(name,src,files,orig):
    folder=OUT/(name+".hpappdir")
    folder.mkdir(parents=True,exist_ok=True)
    (OUT/(name+".ppl")).write_bytes(src.encode())
    # Optional output of the G1 editor Check. Never splice stale compiled code.
    body=program(orig["SuperChinese.hpappprgm"],src)
    compiled=ROOT/"evidence"/(name+".hpappprgm")
    if compiled.exists():
        data=compiled.read_bytes()
        payload=(src+"\0").encode("utf-16le")
        if data.count(payload)==1 and data.find(payload)>152:
            body=data
            print(name, "matching G1-compiled program")
        else:
            print(name, "compiled copy differs, using source-only program")
    files={name+".hpapp":orig["SuperChinese.hpapp"],
           name+".hpappprgm":body, **files}
    with ZipFile(OUT/(folder.name+".zip"),"w") as z:
        for k,v in files.items():
            (folder/k).write_bytes(v)
            z.writestr(ZipInfo(folder.name+"/"+k),v,compress_type=ZIP_DEFLATED)
    print(name,len(src),len(files),sum(map(len,files.values())))

def inputs():
    return {f.name:f.read_bytes() for f in (ROOT/"LCD").iterdir() if f.is_file()}

def gui(code,engine):
    # Use the PPL frontend shipped separately, not the old embedded Python version.
    code=code.replace('\r\n','\n')
    code=code[:code.index('// 函数树')]+'// SCFast 2026-12-31. GPL-3.0. Derived from LCD v0.3.0.\n'+code[code.index('// 常量'):]
    code=code[:code.index('EXPORT ch_chars;')]+engine+'\nfxDone;\nEXPORT SCText;\n\n'+code[code.index('// 初始化\n'):]
    code=code.replace('ch_chars := {}; ch_lens := {};','fxClear();')
    code=re.sub(r'ch_chars := \{\};\s+ch_lens := \{\};','fxClear();',code)
    code=code.replace('SIZE(ch_chars)','fxN')
    code=code.replace('cand := ch_chars[idx];\n    clen := ch_lens[idx];','cand := fxItem(idx);\n    clen := cand(2);\n    cand := cand(1);')
    code=re.sub(r's := ch_chars\[(i|idx)\];',r's := GET(fxItem(\1),1);',code)
    code=code.replace('    // 中文模式下查候选（嵌入式 Python 写入 ch_chars）','')
    code=code[:code.index('        LOCAL r := sc_query')]+'''        fxFind(py);
'''+code[code.index('    ELSE\n        fxClear();'):]
    assert 'ch_chars' not in code and 'ch_lens' not in code
    code=code.replace('    init_vars();','    RECT_P();\n    init_vars();').replace('    draw_vkb();\n    draw_column();','    update_input();\n    draw_vkb();\n    draw_column();')
    # Avoid taking a second candidate from the suffix on the same touch.
    code=code.replace('                select_candidate(i);',"""                LOCAL contact;
                REPEAT
                    contact := MOUSE;
                UNTIL SIZE(contact[1]) == 0;
                select_candidate(i);""")
    assert code.count("contact := MOUSE;")==1
    code=code.replace('KILL; // Exit','fxDone := 1; // return the entered text')
    code=code[:code.index('// 主程序')]+'''// 主程序
EXPORT SCInput()
BEGIN
 LOCAL retText;
 fxDone:=0;
 IFERR
  IF fxLoad()==0 THEN MSGBOX("SCFast 数据不匹配"); RETURN ""; END;
  init();
  REPEAT
   user_input();
  UNTIL fxDone;
 THEN
  MSGBOX("SCFast 运行错误，请检查目录中的词库");
 END;
 retText:=text;
 fxClear(); fxKeys:=""; fxMeta:=""; fxHan:=""; fxPage:=""; fxPid:=0;
 RETURN retText;
END;

START()
BEGIN
 LOCAL resultText:=SCInput();
 SCText:=resultText;
 IF DIM(resultText) THEN MSGBOX(resultText); END;
END;

KEY KA_Dot()
BEGIN
 RETURN SCInput();
END;
'''
    return code

def baseline(src):
    s=src.replace('SuperChinese.AFilesB','AFilesB').replace('EXPORT ','')
    s=s[s.index('// 引擎内部状态'):]
    return 'True:=1,False:=0;\n'+s

def build():
    from dictionary import convert
    orig=inputs()
    data={k:native(b) for k,b in convert(orig['dict.bin']).items()}
    engine=(ROOT/'fast.ppl').read_text(encoding='utf8')
    release("SCFast",gui(orig["SuperChinese.hpprgm"].decode(),engine),
            {"icon.png":orig["icon.png"],**data},orig)
    s='// LCD SuperChinese + SCBench. GPL-3.0, 2026-12-31\n#pragma mode( separator(.,;) integer(h32) )\n'
    s+=baseline(orig['SuperChineseEngine.hpprgm'].decode())+'\n'+engine+'\n'
    s+=(ROOT/"bench.ppl").read_text(encoding='utf8')
    raw=encode_sample()
    files={"raw.bin":raw, "raw.s":native(raw[:16384]), "m32.s":native(raw[:32768]), "m64.s":native(raw)}
    release("SCBench",s,{**files,"dict.bin":orig["dict.bin"],**data},orig)

def encode_sample():
    return pack('<32768H',*(k*251%65536 for k in range(32768)))

if __name__=='__main__':build()
