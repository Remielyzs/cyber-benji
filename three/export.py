"""blender -b --factory-startup --disable-autoexec -P export.py -- <blend folder> <output>"""
import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adjust
source,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True)
for path in sorted(source.glob('*.blend'),key=lambda p:p.stem!='镜'):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    adjust.apply(path.stem)
    bpy.ops.object.select_all(action='DESELECT')
    objects=[o for o in bpy.context.scene.objects if o.type in ('MESH','CURVE')]
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.convert(target='MESH')
    adjust.verify(path.stem)
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.object.join()
    ob=bpy.context.object;ob.name='Frog Emperor';ob.data.name='Court'
    for mat in ob.data.materials:
        if mat and mat.use_nodes:
            bs=mat.node_tree.nodes.get('Principled BSDF')
            if bs:
                for link in list(bs.inputs['Normal'].links):mat.node_tree.links.remove(link)
    result=bpy.ops.export_scene.gltf(filepath=str(out/(path.stem+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_texcoords=False,export_animations=False,export_cameras=False,export_lights=False,export_yup=True)
    assert 'FINISHED' in result
    print('EXPORTED',path.stem,len(objects),len(ob.data.polygons),flush=True)
