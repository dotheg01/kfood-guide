import zipfile, sys, collections, io, struct
SRC=sys.argv[1]
def nm(i):
    if i.flag_bits & 0x800: return i.filename
    try: return i.filename.encode('cp437').decode('cp949')
    except Exception: return i.filename
class Slice(io.RawIOBase):
    def __init__(s,f,off,size): s.f,s.off,s.size,s.pos=f,off,size,0
    def seekable(s): return True
    def readable(s): return True
    def seek(s,p,w=0):
        s.pos = p if w==0 else (s.pos+p if w==1 else s.size+p); return s.pos
    def tell(s): return s.pos
    def read(s,n=-1):
        if n is None or n<0: n=s.size-s.pos
        n=max(0,min(n,s.size-s.pos)); s.f.seek(s.off+s.pos); b=s.f.read(n); s.pos+=len(b); return b
    def readinto(s,b):
        d=s.read(len(b)); b[:len(d)]=d; return len(d)
def data_off(f,i):
    f.seek(i.header_offset); h=f.read(30); n,e=struct.unpack('<HH',h[26:30]); return i.header_offset+30+n+e
if __name__=='__main__':
    f=open(SRC,'rb'); z=zipfile.ZipFile(f)
    for i in z.infolist():
        iz=zipfile.ZipFile(Slice(f,data_off(f,i),i.compress_size)); c=collections.Counter()
        for j in iz.infolist():
            n=nm(j)
            if not j.is_dir() and n.lower().endswith(('.jpg','.jpeg','.png')): c[n.strip('/').split('/')[-2]]+=1
        print(nm(i)[:-4], i.compress_type, ' '.join(f'{k}:{v}' for k,v in sorted(c.items())), flush=True)
