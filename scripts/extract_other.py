import zipfile, sys, random, os, csv
sys.path.insert(0, os.path.expanduser('~'))
from list_dishes import nm, Slice, data_off
SRC, OUT = sys.argv[1], sys.argv[2]
D = {'구이':['갈비구이','고등어구이','훈제오리'],'국':['콩나물국','북엇국'],'기타':['후라이드치킨'],
     '밥':['유부초밥','새우볶음밥','주먹밥'],'면':['잔치국수','쫄면','콩국수','막국수'],
     '볶음':['라볶이','주꾸미볶음','두부김치'],'전':['김치전','동그랑땡'],'찌개':['동태찌개'],
     '찜':['갈비찜','해물찜','닭볶음탕'],'탕':['매운탕','추어탕'],'전골':['곱창전골'],'장':['간장게장']}
N=12
f=open(SRC,'rb'); z=zipfile.ZipFile(f); outer={nm(i)[:-4]:i for i in z.infolist()}
rows=[]
for cat,dishes in D.items():
    i=outer[cat]; iz=zipfile.ZipFile(Slice(f,data_off(f,i),i.compress_size))
    for d in dishes:
        if os.path.exists(f'{OUT}/{d}/.ok'):
            rows += [[f'{d}/{x}',d,cat,''] for x in sorted(os.listdir(f'{OUT}/{d}')) if x!='.ok']; continue
        imgs=sorted([j for j in iz.infolist() if not j.is_dir() and nm(j).strip('/').split('/')[-2]==d and nm(j).lower().endswith(('.jpg','.jpeg','.png'))],key=nm)
        pick=random.Random('other'+d).sample(imgs,N)
        os.makedirs(f'{OUT}/{d}',exist_ok=True)
        for k,j in enumerate(pick):
            fn=f'{d}_{k:02d}{os.path.splitext(nm(j))[1].lower()}'
            open(f'{OUT}/{d}/{fn}','wb').write(iz.read(j)); rows.append([f'{d}/{fn}',d,cat,nm(j)])
        open(f'{OUT}/{d}/.ok','w').close(); print(d,len(imgs),'->',N,flush=True)
csv.writer(open(f'{OUT}/manifest_other.csv','w',newline='',encoding='utf-8-sig')).writerows([['path','dish','category','source']]+rows)
print('total',len(rows))
