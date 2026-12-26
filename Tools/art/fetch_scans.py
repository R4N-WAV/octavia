"""Fetch CC0 scans from Poly Haven. Records every source file in sources.json."""
import json,os,sys,urllib.request,hashlib,concurrent.futures as cf
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','SourceArt','PolyHaven');UA={'User-Agent':'asset-fetch/1.0'}
TEX=dict(Cobble='cobblestone_floor_04',Stone='rustic_stone_wall',Plaster='grey_plaster_03',Timber='weathered_brown_planks',Bark='bark_brown_02',Grass='leafy_grass',Leather='brown_leather',Cloth='rough_linen',Rock='rock_face_03',Wool='poly_wool_herringbone',Floor='old_planks_02',Forest='forest_leaves_02')
MOD='wine_barrel_01 wooden_bucket_01 GothicBed_01 WoodenTable_01 WoodenTable_02 round_wooden_table_01 WoodenChair_01 dining_chair_02 wooden_stool_01 Rockingchair_01 painted_wooden_bench wooden_bookshelf_worn painted_wooden_cabinet vintage_cabinet_01 GothicCabinet_01 vintage_wooden_drawer_01 Lantern_01 wooden_lantern_01 brass_pot_01 brass_pan_01 brass_goblets jug_01 wicker_basket_01 wicker_basket_02 spinning_wheel_01 stone_fire_pit book_encyclopedia_set_01 ceramic_vase_01 ceramic_vase_03 wooden_bowl_01 wooden_candlestick fern_02 shrub_01 shrub_03 nettle_plant celandine_01 periwinkle_plant dandelion_01 grass_medium_01 boulder_01 rock_moss_set_01 namaqualand_boulder_02 tree_stump_01 wooden_crate_01 food_apple_01 croissant fancy_picture_frame_01 hanging_picture_frame_01 chess_set mantel_clock_01'.split()
def js(u):return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read())
def dl(u,p,md5=None):
    if os.path.exists(p) and os.path.getsize(p):return os.path.getsize(p)
    b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
    if md5 and hashlib.md5(b).hexdigest()!=md5:raise Exception('checksum '+u)
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(b);return len(b)
J=[];SRC={}
def tex(k,n):
    f=js(f'https://api.polyhaven.com/files/{n}');L=[]
    for a,key in(('C','Diffuse'),('N','nor_dx'),('A','arm'),('H','Displacement')):
        if key in f:x=f[key]['2k']['jpg'];L.append((x['url'],f'{R}/tex/{k}_{a}.jpg',x.get('md5')))
        else:print('no',key,n)
    return n,L
def mod(n):
    f=js(f'https://api.polyhaven.com/files/{n}');x=f['gltf']['1k']['gltf'];L=[(x['url'],f'{R}/models/{n}/{n}.gltf',x.get('md5'))]
    for p,y in x['include'].items():L.append((y['url'],f'{R}/models/{n}/{p}',y.get('md5')))
    return n,L
with cf.ThreadPoolExecutor(10) as ex:
    fs=[ex.submit(tex,k,n) for k,n in TEX.items()]+[ex.submit(mod,n) for n in MOD]
    for f in fs:
        try:n,L=f.result();SRC[n]=dict(licence='CC0 1.0, polyhaven.com',page=f'https://polyhaven.com/a/{n}',files=[l[0] for l in L]);J+=L
        except Exception as e:print('skip',e)
    t=0;D=[ex.submit(dl,*j) for j in J]
    for d,j in zip(D,J):
        try:t+=d.result()
        except Exception as e:print('FAILED',j[0],e)
json.dump(SRC,open(R+'/sources.json','w'),indent=1);print('assets',len(SRC),'files',len(J),'MB',t//1048576)
