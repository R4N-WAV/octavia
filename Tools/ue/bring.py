"""Round 2 imports that need no graphics card: scanned textures, the map, mountains, water, deeper canal."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
ET=unreal
for f in sorted(glob.glob(SA+'\\Textures\\T_*.png')):
    n=os.path.splitext(os.path.basename(f))[0];k=n[2:].rsplit('_',1)[0]
    if k not in('Cobble','Stone','Plaster','Timber','Bark','Grass','Leather','Cloth','Rock','Wool','Floor','Forest','Map') and n!='T_Map':continue
    try:
        imp([f],G+'/Tex');t=need(f'{G}/Tex/{n}')
        if n.endswith('_N'):t.set_editor_property('compression_settings',ET.TextureCompressionSettings.TC_NORMALMAP);t.set_editor_property('srgb',False)
        elif n.endswith('_R'):t.set_editor_property('compression_settings',ET.TextureCompressionSettings.TC_MASKS);t.set_editor_property('srgb',False)
        if n=='T_Map':t.set_editor_property('lod_group',ET.TextureGroup.TEXTUREGROUP_UI);t.set_editor_property('mip_gen_settings',ET.TextureMipGenSettings.TMGS_NO_MIPMAPS);t.set_editor_property('compression_settings',ET.TextureCompressionSettings.TC_EDITOR_ICON)
        eal.save_loaded_asset(t);log('tex',n)
    except Exception as e:log('FAILED',n,repr(e)[:160])
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'meshes.py'),encoding='utf8').read();src=src[:src.index("w=os.environ.get('OCT_SET'")];exec(src,globals())
for f,d in((SA+'\\World\\props\\SM_FarLand.fbx',0),(SA+'\\World\\props\\SM_Water.fbx',0),(SA+'\\World\\fbx\\SM_Stonework.fbx',0)):
    try:go([f],G+'/World')
    except Exception as e:log('FAILED',f,repr(e)[:200])
log('BRING OK')
