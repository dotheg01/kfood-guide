import zipfile, sys, random, os, csv
SRC, OUT = sys.argv[1], sys.argv[2]
DISHES = {'면':['라면','수제비'],'국':['떡국_만두국'],'탕':['갈비탕'],'찜':['순대','계란찜'],'회':['물회','육회'],'튀김':['오징어튀김'],'죽':['호박죽']}
N=6
def nm(i):
    if i.flag_bits & 0x800: return i.filename
    try: return i.filename.encode('cp437').decode('cp949')
    except Exception: return i.filename
z=zipfile.ZipFile(SRC); outer={nm(i)[:-4]:i for i in z.infolist()}
rows=[]
for cat,dishes in DISHES.items():
    with z.open(outer[cat]) as f:
        iz=zipfile.ZipFile(f)
        for d in dishes:
            imgs=sorted([j for j in iz.infolist() if not j.is_dir() and nm(j).strip('/').split('/')[-2]==d and nm(j).lower().endswith(('.jpg','.jpeg','.png'))],key=nm)
            pick=random.Random('unseen'+d).sample(imgs,N)
            os.makedirs(f'{OUT}/{d}',exist_ok=True)
            for k,j in enumerate(pick):
                fn=f'{d}_{k:02d}{os.path.splitext(nm(j))[1].lower()}'
                open(f'{OUT}/{d}/{fn}','wb').write(iz.read(j)); rows.append([f'{d}/{fn}',d,cat,nm(j)])
            print(d,len(imgs),'->',N,flush=True)
csv.writer(open(f'{OUT}/manifest_unseen.csv','w',newline='',encoding='utf-8-sig')).writerows([['path','dish','category','source']]+rows)
print('total',len(rows))
