import struct, sys, pickle
def read(path):
    b=open(path,'rb').read(); o=0
    def i32():
        nonlocal o; v=struct.unpack_from('<i',b,o)[0]; o+=4; return v
    def u32():
        nonlocal o; v=struct.unpack_from('<I',b,o)[0]; o+=4; return v
    def s():
        nonlocal o; n=i32(); v=b[o:o+n].decode('utf-8','replace'); o+=n; return v
    def f():
        nonlocal o; v=struct.unpack_from('<f',b,o)[0]; o+=4; return v
    t=i32()
    if t==17:
        hl=u32(); start=o; o=start+hl
    else:
        i32(); s(); s(); s(); s()
    i32(); n=i32(); recs={}
    for _ in range(n):
        u32(); typ=i32(); i32(); name=s(); sid=s(); flags=u32()
        r=dict(type=typ,name=name,sid=sid,bool={},float={},int={},vec3={},vec4={},str={},file={},refs={})
        c=i32()
        for _ in range(c): k=s(); r['bool'][k]=b[o]!=0; o+=1
        c=i32()
        for _ in range(c): k=s(); r['float'][k]=f()
        c=i32()
        for _ in range(c): k=s(); r['int'][k]=i32()
        c=i32()
        for _ in range(c): k=s(); r['vec3'][k]=(f(),f(),f())
        c=i32()
        for _ in range(c): k=s(); r['vec4'][k]=(f(),f(),f(),f())
        c=i32()
        for _ in range(c): k=s(); r['str'][k]=s()
        c=i32()
        for _ in range(c): k=s(); r['file'][k]=s()
        lc=i32()
        for _ in range(lc):
            ln=s(); cnt=i32(); lst=[]
            for _ in range(cnt): tgt=s(); lst.append((tgt,i32(),i32(),i32()))
            r['refs'][ln]=lst
        ic=i32()
        for _ in range(ic):
            s(); s(); o+=28; sc=i32()
            for _ in range(sc): s()
        if sid in recs:
            old=recs[sid]
            for k in ('bool','float','int','vec3','vec4','str','file'): old[k].update(r[k])
            for ln,l in r['refs'].items():
                cur=old['refs'].setdefault(ln,[])
                for e in l:
                    idx=[j for j,x in enumerate(cur) if x[0]==e[0]]
                    if all(v==2147483647 for v in e[1:]):
                        cur[:]=[x for x in cur if x[0]!=e[0]]
                    elif idx: cur[idx[0]]=e
                    else: cur.append(e)
            if flags&2: old['name']=name
        else: recs[sid]=r
    return recs
def load(paths):
    db={}
    for p in paths:
        for sid,r in read(p).items():
            if sid in db:
                old=db[sid]
                for k in ('bool','float','int','vec3','vec4','str','file'): old[k].update(r[k])
                for ln,l in r['refs'].items():
                    cur=old['refs'].setdefault(ln,[])
                    for e in l:
                        idx=[j for j,x in enumerate(cur) if x[0]==e[0]]
                        if all(v==2147483647 for v in e[1:]): cur[:]=[x for x in cur if x[0]!=e[0]]
                        elif idx: cur[idx[0]]=e
                        else: cur.append(e)
                if r['name']: old['name']=r['name'] if not old['name'] else old['name']
            else: db[sid]=r
    return db
if __name__=='__main__':
    D='/mnt/user-data/uploads/Kenshi/data/'
    db=load([D+'gamedata.base',D+'Newwworld.mod',D+'rebirth.mod'])
    pickle.dump(db,open(sys.argv[1],'wb'))
    print(len(db))
