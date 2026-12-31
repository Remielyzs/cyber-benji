"""blender -b --factory-startup --python-exit-code 1 -P render_court.py -- 0 5 14"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import sculpt as s
import atelier
from sculpt import bpy,Vector,Matrix,rad,pi,sin,cos,ball,box,rod,ring,tube,blossom,scene,ROOT,CAST,G,W,K,J,B

def props(e,l,r):
 s.part='Relic'
 if e=='冕':
  box((0,.69,1.41),(2.31,.36,2.4),B,.16);box((0,.48,1.47),(2.04,.18,2.01),'891730',.11);box((0,0,.38),(2.48,1.33,.33),B,.12)
  for d in (-1,1):
   box((d*1.12,0,1.03),(.32,1.45,.26),G);rod((d*1.12,-.51,.37),(d*1.12,-.51,.99),.11,B);ball((d*1.12,.6,2.64),.18,G)
  box((.7,-1.07,1.73),(.28,.096,.98),W,.045,(0,12,0))
 elif e=='镜':
  rod(r,(.55,-1.1,2.25),.058,B);ring((.55,-1.1,2.41),.348,.045,G,True);ball((.35,-1.1,2.57),.049,W)
 elif e=='玺':
  box((0,-1.14,1.14),(1.15,.74,.43),'338971',.076);box((0,-1.14,1.03),(1.18,.76,.105),G);ring((0,-1.17,1.5),.211,.083,G,True)
 elif e=='竹':
  rod(l,(-1.25,-.38,2.43),.033,'549044');ball((-1.37,-.38,2.33),(.243,.055,.08),'73ca72',(0,25,0));ball((-1.12,-.38,2.52),(.22,.064,.083),'74df75',(0,-38,0))
 elif e=='衡':
  for h in [l,r]:
   x,y,z=h;rod((x,y,z-.54),(x,y,z+.22),.034,G);ball((x,y,z-.6),(.39,.35,.097),G);ball((x,y,z-.47),.17,J if x<0 else W)
 elif e=='戈':
  x,y,z=l;rod((x,y,.06),(x,y,2.9),.054,B);rod((x,y,2.83),(x,y,3.47),.178,'efedf0',0);ball((x,y,2.78),.12,G);tube([(x,y,2.74),(x+.44,y,2.52),(x+.69,y,2.72)],.082,'db1a36')
 elif e in ('笔','书'):
  for d in (-1,1):
   box((d*.35,-1.21,1.15),(.73,.095,.78),B,.035,(0,0,d*16));box((d*.35,-1.255,1.15),(.656,.085,.7),W,.037,(0,0,d*16))
   for j in range(3):box((d*.33,-1.314,1.32-j*.157),(.4,.037,.03),B,.01,(0,0,d*16))
  if e=='笔':
   for x in [-.49,.49]:ring((x,-.79,2.39),.298,.029,B,True)
   rod((-.19,-.79,2.41),(.19,-.79,2.41),.025,B)
  else:rod((.94,-.47,1.73),(1.62,-.47,3.01),.046,B)
 elif e=='莲':blossom((0,-1.14,1.58),.311,'ffabce')
 elif e=='枢':
  x,y,z=r;ring((x,y,2.21),.396,.047,G,True);ball((x,y,2.21),.18,J);ring((x,y,2.21),.34,.022,W)
 elif e=='火':
  for x,y,z in (l,r):ball((x,y,z+.37),.18,'ff681a');rod((x,y,z+.38),(x+.1,y,z+.8),.173,'ff9e17',0)
 elif e=='花':
  x,y,z=l;rod((x,y,.91),(x,y,2.62),.066,B);rod((x,y,2.57),(x,y,3.06),.144,W,0);ball((x,y,2.98),.056,'e14968');ball((.85,-1,1.16),(.59,.13,.379),'daa45f')
  for i,c in enumerate(['d63047',J,G,'663fc0']):ball((.57+i*.18,-1.128,1.18+.137*sin(i)),.081,c)
 elif e=='月':
  ball((0,-.11,.21),(1.04,.71,.256),'67539c');ball((0,-.1,.12),(1.08,.74,.16),G)
  tube([(-1.48,-.15,1.71),(-1.39,-.25,.48),(-.25,-.41,-.03),(1.11,-.22,.23),(1.59,0,1.18)],.151,G)
 elif e=='舟':
  ball((0,-.07,.27),(1.89,.83,.563),B)
  for y in (-.58,.49):
   tube([(-1.88,y,1.03),(-1.41,y,.51),(0,y,.37),(1.38,y,.51),(1.91,y,1.01)],.16,'a75225')
   tube([(-1.89,y,1.16),(-1.4,y,.65),(0,y,.51),(1.4,y,.65),(1.91,y,1.15)],.061,G)
  for j in range(3):
   x=-1.16+j*1.16;ring((x,-.834,.144),.114,.037,G,True);ball((x,-.818,.144),.096,K)
  tube([(-1.84,-.71,-.1),(-1.45,-.78,-.23),(-.9,-.86,-.12),(-.28,-.92,-.24),(.23,-.91,-.12),(.73,-.87,-.24),(1.29,-.77,-.11),(1.8,-.71,-.22)],.083,'47afda')
  rod((-1.49,-1.03,.81),(1.53,-.4,2.31),.053,'c88841');ball((-1.49,-1.03,.81),(.17,.09,.4),G,(0,63,0))
 elif e=='云':
  for j in range(-2,3):ball((j*.58,.12,.04+.098*abs(j)),(.737,.784,.386),W,parent=False)
 elif e=='棋':
  box((0,0,3.59),(3.3,.12,.12),B)
  for p in [l,r]:rod(p,(p[0],0,3.59),.014,G);ball((p[0],0,3.59),.079,G)
 elif e=='灯':
  x,y,z=l;ring((x,y,z-.26),.235,.036,G,True);ball((x,y,z-.81),(.389,.354,.47),'ff8821')
  for j in (-.405,.405):rod((x,y,z-.865+j),(x,y,z-.755+j),.287,G)
  for j in [-1,0,1]:tube([(x+j*.12,y-.13,z-.41),(x+j*.21,y-.34,z-.81),(x+j*.12,y-.13,z-1.21)],.023,G)
  rod((x,y,z-1.22),(x,y,z-1.58),.06,'cf2332')
 elif e=='鉴':
  for x,y,z in [l,r]:
   rod((x,y,z-.25),(x,y,z+.46),.038,G);ball((x,y,z+.63),(.364,.08,.36),J if x<0 else 'ff805c');ring((x,y-.066,z+.63),.359,.043,G,True)
   if x<0:tube([(x-.17,y-.11,z+.65),(x-.06,y-.11,z+.52),(x+.17,y-.11,z+.77)],.037,W)
   else:
    for d in (-1,1):rod((x-.139,y-.11,z+.63+d*.139),(x+.139,y-.11,z+.63-d*.139),.035,W)
 elif e=='苗':
  rod((-.25,-1.21,.34),(-.25,-1.21,.99),.342,'be5e3a',.528);ring((-.25,-1.21,.98),.501,.071,G);ball((-.25,-1.21,.987),(.461,.46,.068),'4e2d2c');rod((-.25,-1.21,1),(-.25,-1.21,1.53),.035,'57a732')
  for d in (-1,1):ball((-.25+d*.17,-1.21,1.42),(.244,.08,.114),'8ee836',(0,-d*35,0))
 elif e=='盾':
  ball((-.51,-1.18,1.05),(.914,.151,.908),G);ball((-.51,-1.24,1.05),(.839,.15,.836),s.silk);ring((-.51,-1.374,1.05),.54,.039,G,True);ball((-.51,-1.4,1.05),.184,J)
 elif e=='结':
  for d in (-1,1):
   ring((d*.265,-1.17,1.51),.356,.078,G if d<0 else J,True);tube([(d*.11,-1.17,1.34),(d*.22,-1.2,1.06),(d*.19,-1.21,.75)],.059,'c02d35');ball((d*.19,-1.21,.744),.08,G)

def build(i, costume=None):
 e,s.skin,s.silk,yaw,roll,pitch,s.eye,s.L,s.R,s.feet=CAST[i];s.e=e
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 bpy.ops.object.empty_add();s.root=bpy.context.object;s.root.name='Body · '+e
 s.M.clear()
 atelier.face();s.clothes()
 if costume:costume()
 else:s.headgear();props(e,s.L,s.R);atelier.ornaments()
 s.root.rotation_euler=(rad(pitch),rad(roll),rad(yaw));s.root.location=Vector((0,0,1.45))-s.root.rotation_euler.to_matrix()@Vector((0,0,1.45))
 if e=='云':s.root.location.z-=.14
 bpy.context.view_layer.update()
 # Center the complete posed figure in an orthographic studio.
 bpy.ops.object.camera_add(location=(0,-12,3.75));cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';target=Vector((0,0,1.55));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
 inv=cam.matrix_world.inverted();pts=[inv@o.matrix_world@Vector(p) for o in scene.objects if o.type in ('MESH','CURVE') for p in o.bound_box];xx=[p.x for p in pts];yy=[p.y for p in pts];cam.location+=cam.rotation_euler.to_matrix()@Vector(((min(xx)+max(xx))/2,(min(yy)+max(yy))/2,0));cam.data.ortho_scale=max(max(xx)-min(xx),max(yy)-min(yy))*1.085
 for loc,power,size,col in [((-4,-5,7),680,5,(1,.86,.73)),((4,-4,4),370,4,(.69,.85,1)),((1,3,6),930,3,(1,.78,.57))]:
  bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=col;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath='//'+e+'.png';bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(e+'.blend')),compress=True,relative_remap=False);scene.render.filepath=str(ROOT/(e+'.png'));bpy.ops.render.render(write_still=True);print('DONE',i,e,flush=True)

if __name__=='__main__':
 indices=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 for i in (map(int,indices) if indices else range(len(CAST))):build(i)
