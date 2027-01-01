"""Transcode LCD's dict.bin v1.0.2 into a head table and independent String pages."""
from struct import unpack_from, pack
from collections import defaultdict

def encode(data):
    return pack("<%dH"%len(data),*data)

def decode(d):
    assert d[:8]==b"DICT\x02\x00\x01\x00"
    ns,nc,*counts=unpack_from('<8H',d,8)
    syl=[''.join(chr((x>>t&31)+96) for t in range(25,-1,-5) if x>>t&31)
         for x in unpack_from(f'<{ns}I',d,32)]
    assert sorted(set(syl))==syl
    co=32+4*ns
    idx=unpack_from(f'<{ns}H',d,co)+(nc,)
    base=co+2*ns*7
    freq=unpack_from(f'<{nc}H',d,base)
    wo=base+nc*2
    go=wo+sum(n*(i+1) for i,n in enumerate(counts,2))
    cc=go+sum(counts)*2
    cp=unpack_from(f'<{nc}H',d,cc)
    chars=[list(zip(freq[a:b],cp[a:b])) for a,b in zip(idx,idx[1:])]
    wc=cc+2*nc
    words=[]
    for n,count in enumerate(counts,2):
        wi=unpack_from(f'<{ns}H',d,co+2*ns*(n-1))+(count,)
        gi=unpack_from(f'<{count}H',d,go)
        assert sorted(gi)==list(range(count)) and wi[0]==0
        group=[0]*count
        for j in range(ns):
            for k in gi[wi[j]:wi[j+1]]:group[k]=j
        for k in range(count):
            v=int.from_bytes(d[wo:wo+n+1],'little')
            ids=tuple(v>>(9*q)&511 for q in range(n))
            assert ids[0]==group[k] and max(ids)<ns
            words.append((ids,unpack_from(f'<{n}H',d,wc)))
            wo+=n+1
            wc+=2*n
        go+=count*2
    assert wc==len(d)
    return syl,chars,words

def convert(d):
    syl,chars,words=decode(d)
    prefixes=sorted({s[:i] for s in syl for i in range(1,len(s))}-set(syl))
    keys=syl+prefixes
    keytext=''.join('|'+s.ljust(6) for s in keys)
    ids={s:i+1 for i,s in enumerate(keys)}
    # A full syllable is exact even if it is also a prefix. Other keys expand.
    aliases=[[i+1]+[ids[s[:j]] for j in range(1,len(s)) if s[:j] in prefixes]
             for i,s in enumerate(syl)]
    pairs=defaultdict(lambda:defaultdict(list))
    for seq,word in sorted(words,key=lambda w:-len(w[0])): # stable physical order
        for a in aliases[seq[0]]:
            for b in aliases[seq[1]]:
                pairs[a][b].append((seq,word))
    pool,meta,pages=[],[],[[]]
    maxbuf=0
    for ki,key in enumerate(keys,1):
        covered=[i for i,opt in enumerate(aliases) if ki in opt]
        assert covered==list(range(covered[0],covered[-1]+1))
        singles=[pair for i in covered for pair in chars[i]]
        if ki>len(syl):singles.sort()
        group=pairs[ki]
        # second-key codes, then relative offsets (including a sentinel), then buckets.
        body,idx=[],[]
        for records in group.values():
            idx.append(len(body))
            two=[v for seq,w in records if len(seq)==2 for v in w]
            body.extend([len(two),*two])
            for seq,w in records:
                if len(seq)>2:body.extend([len(seq),*(v+1 for v in seq[2:]),*w])
            maxbuf=max(maxbuf,len(body)-idx[-1]+len(singles))
        block=[*(1024+x for x in group),*idx,len(body),*body]
        assert len(block)<=30000
        if len(pages[-1])+len(block)>30000:pages.append([])
        meta.extend([covered[0]+1,covered[-1]+1,len(pool)+1,len(singles),
                     len(pages),len(pages[-1])+1,len(group)])
        pages[-1].extend(block)
        pool.extend(v for _,v in singles)
    assert maxbuf<=len(pool) and len(meta)+len(pool)+len(keytext)<30000
    result={'keys.s':keytext.encode('utf-16le'),'meta.s':encode(meta),'han.s':encode(pool)}
    result.update({f'w{i}.s':encode(p) for i,p in enumerate(pages,1)})
    print('keys',len(keys),'pool',len(pool),'max buffer',maxbuf,'pages',len(pages),'bytes',sum(map(len,result.values())))
    return result
