"""Presentation-only adjustments in local coordinates. Never save into source art."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def tube(name, parent, material, coords, thickness):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=thickness
    data.bevel_resolution=3;data.use_fill_caps=True
    spline=data.splines.new('POLY');spline.points.add(len(coords)-1)
    for pt,xyz in zip(spline.points,coords):pt.co=(*xyz,1)
    obj=bpy.data.objects.new(name,data);obj.parent=parent;data.materials.append(material)
    bpy.context.scene.collection.objects.link(obj)


def apply(e):
    objects=bpy.context.scene.objects
    def prop(i):return objects['Relic'+(f'.{i:03}' if i else '')]
    parent=objects['Pear'].parent
    if e=='冕':
        # Keep the spacing and hang the gold beads on two fine staffs.
        for d in [-1,1]:
            tube('Bead stem',parent,prop(3).active_material,[(d*1.12,-.47,1.1),(d*1.12,-.47,2.192)],.018)
    elif e=='笔':
        for i in range(10):prop(i).location.y+=.105
        for i in range(10,13):prop(i).location.y+=.028
        for d in [-1,1]:
            tube('Glasses arm',parent,prop(10).active_material,[(d*.788,-.762,2.39),(d*.866,-.52,2.40),(d*.835,-.34,2.40)],.021)
    elif e=='书':prop(10).location.y-=.17
    elif e=='舟':
        wave=prop(11);wave.location.z+=.065;wave.location.y+=.085
    elif e=='结':
        # The two loops pass over and under each other. Keep the outer sections at the grip.
        for i,d in [(0,-1),(3,1)]:
            for point in prop(i).data.splines[0].bezier_points:
                inner=max(0,min(1,(.39-abs(point.co.x))/.23))
                point.co.y+=d*.535*(point.co.z-1.51)*inner
    bpy.context.view_layer.update()


def verify(e):
    if e not in '冕笔书舟结':return
    objects=bpy.context.scene.objects;trees={}
    def tree(name):
        if name not in trees:
            o=objects[name];trees[name]=BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
        return trees[name]
    def pairs(x,y):return len(tree(x).overlap(tree(y)))
    def check(label,valid):
        print('CHECK',e,label,valid,flush=True)
        if not valid:raise ValueError(label)
    if e=='结':
        check('separate loops',pairs('Relic','Relic.003')==0)
        for i,d in [('Relic','Gesture.004'),('Relic.003','Gesture.009')]:check('thumb '+d,pairs(i,d)>0)
    if e=='书':
        check('in hand',pairs('Relic.010','Gesture.008')>0)
        check('clear cuff',all(not pairs('Relic.010','Gesture.00'+i) for i in '567'))
    if e=='冕':
        for n in ('Bead stem','Bead stem.001'):
            check(n,sum(pairs(n,o.name)>0 for o in objects if o.name.startswith('Finishing'))>=5)
    if e=='舟':check('hull',pairs('Relic.011','Relic')>0)
    if e=='笔':
        check('grip',pairs('Relic','Gesture.003')>0)
        for i,n in enumerate(('Glasses arm','Glasses arm.001')):
            check(n,pairs(n,'Relic.01'+str(i))>0 and any(pairs(n,o.name)>0 for o in objects if o.name.startswith('Expression')))
