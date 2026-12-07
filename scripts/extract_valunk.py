import zipfile, sys, random, os, csv
sys.path.insert(0, os.path.expanduser('~'))
from list_dishes import nm, Slice, data_off
SRC, OUT = sys.argv[1], sys.argv[2]
D = {'구이':['곱창구이','장어구이'],'국':['무국','시래기국'],'밥':['알밥'],'면':['열무국수'],'조림':['갈치조림'],'찜':['김치찜','꼬막찜'],'찌개':['닭계장'],'전':['감자전'],'튀김':['새우튀김']}
N=5
f=open(SRC,'rb'); z=zipfile.ZipFile(f); outer={nm(i)[:-4]:i for i in z.infolist()}
rows=[]
for cat,dishes in D.items():
    i=outer[cat]; iz=zipfile.ZipFile(Slice(f,data_off(f,i),i.compress_size))
    for d in dishes:
        if os.path.exists(f'{OUT}/{d}/.ok'):
            rows += [[f'{d}/{x}',d,cat,''] for x in sorted(os.listdir(f'{OUT}/{d}')) if x!='.ok']; continue
        imgs=sorted([j for j in iz.infolist() if not j.is_dir() and nm(j).strip('/').split('/')[-2]==d and nm(j).lower().endswith(('.jpg','.jpeg','.png'))],key=nm)
        pick=random.Random('valunk'+d).sample(imgs,N)
        os.makedirs(f'{OUT}/{d}',exist_ok=True)
        for k,j in enumerate(pick):
            fn=f'{d}_{k:02d}{os.path.splitext(nm(j))[1].lower()}'
            open(f'{OUT}/{d}/{fn}','wb').write(iz.read(j)); rows.append([f'{d}/{fn}',d,cat,nm(j)])
        open(f'{OUT}/{d}/.ok','w').close(); print(d,len(imgs),'->',N,flush=True)
csv.writer(open(f'{OUT}/manifest_valunk.csv','w',newline='',encoding='utf-8-sig')).writerows([['path','dish','category','source']]+rows)
print('total',len(rows))
