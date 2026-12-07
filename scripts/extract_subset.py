import zipfile, sys, random, os, csv
SRC, OUT = sys.argv[1], sys.argv[2]
DISHES = {  # category zip -> dishes
 '밥':['비빔밥','김밥','김치볶음밥'], '구이':['불고기','삼겹살','닭갈비','떡갈비'],
 '볶음':['제육볶음','떡볶이'], '무침':['잡채'], '찌개':['김치찌개','된장찌개','순두부찌개'],
 '탕':['삼계탕','곰탕_설렁탕','감자탕'], '국':['육개장','미역국'],
 '면':['물냉면','비빔냉면','짜장면','짬뽕','칼국수'], '만두':['만두'], '전':['파전','계란말이'],
 '쌈':['보쌈'], '찜':['족발','찜닭'], '기타':['양념치킨'], '김치':['배추김치'],
}
N_PER = 40
random.seed(42)
def nm(i):
    if i.flag_bits & 0x800: return i.filename
    try: return i.filename.encode('cp437').decode('cp949')
    except Exception: return i.filename
z = zipfile.ZipFile(SRC)
outer = {nm(i)[:-4]: i for i in z.infolist()}
rows=[]
for cat, dishes in DISHES.items():
    with z.open(outer[cat]) as f:
        iz = zipfile.ZipFile(f)
        for d in dishes:
            imgs = [j for j in iz.infolist() if not j.is_dir()
                    and nm(j).strip('/').split('/')[-2]==d
                    and nm(j).lower().endswith(('.jpg','.jpeg','.png'))]
            imgs.sort(key=nm)
            pick = random.Random(d).sample(imgs, min(N_PER, len(imgs)))
            done = os.path.exists(f'{OUT}/{d}/.ok')
            os.makedirs(f'{OUT}/{d}', exist_ok=True)
            for k, j in enumerate(pick):
                ext = os.path.splitext(nm(j))[1].lower()
                fn = f'{d}_{k:03d}{ext}'
                if not done:
                    with open(f'{OUT}/{d}/{fn}','wb') as w: w.write(iz.read(j))
                rows.append([f'{d}/{fn}', d, cat, 'test' if k>=30 else 'train', nm(j)])
            open(f'{OUT}/{d}/.ok','w').close()
            print(d, len(imgs), '->', len(pick), flush=True)
with open(f'{OUT}/manifest.csv','w',newline='',encoding='utf-8-sig') as w:
    csv.writer(w).writerows([['path','dish','category','split','source']]+rows)
print('total', len(rows))
