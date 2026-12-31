"""Blender 5.2 background build. Run with -- [indices, 0 based] or all by default."""
import bpy,math,sys
from mathutils import Vector,Matrix
from pathlib import Path
from math import sin,cos,pi,radians as rad
ROOT=Path(__file__).resolve().parents[1]/'assets'/'court'
ROOT.mkdir(parents=True,exist_ok=True)
# id, pigment, fabric, yaw, lean, pitch, eye, left/right hand targets, foot pose
CAST=[
 ('冕','ffd348','ad2037',-10,0,0,'calm',(-1.11,-.51,1.32),(.69,-1,1.59),'sit'),
 ('镜','89dbef','253c87',19,-13,13,'curious',(-.6,-.96,1.09),(.72,-1.05,1.85),'step'),
 ('玺','ff9863','293545',-20,8,10,'serious',(-.81,-.87,1.35),(.66,-1.06,1.28),'wide'),
 ('竹','a4e079','167569',26,7,0,'shut',(-1.23,-.35,1.77),(.48,-.92,.97),'lotus'),
 ('衡','ffe5b0','247187',0,0,-6,'curious',(-1.47,-.39,1.58),(1.47,-.39,1.58),'wide'),
 ('戈','ff7255','543354',-24,-24,15,'serious',(-1.41,-.46,1.87),(1.36,.05,1.08),'dash'),
 ('笔','c0a1ff','783d8a',-12,17,3,'worry',(-.35,-.87,1.09),(.45,-.87,1.83),'sit'),
 ('莲','ffb0c0','b4396c',9,-7,-4,'happy',(-.23,-1,1.54),(.23,-1,1.54),'lotus'),
 ('枢','5dd6b9','174e59',32,6,-13,'calm',(-1.21,-.28,1.06),(1.17,-.41,1.92),'sit'),
 ('火','ffb343','c22c20',-14,11,-13,'happy',(-1.02,-.32,2.49),(1.08,-.21,2.41),'jump'),
 ('花','87dfeb','167983',-23,-10,5,'wink',(-1.26,-.62,1.67),(.92,-.82,1.13),'step'),
 ('月','8889d4','41336e',33,21,-16,'shut',(-.62,-.87,1.34),(.71,-.82,1.32),'lotus'),
 ('山','a6b1c7','812239',-14,0,11,'serious',(.34,-1.06,1.27),(-.29,-1.11,1.06),'wide'),
 ('舟','66bdff','2553a1',19,13,4,'happy',(-.87,-.9,1.12),(1.19,-.47,2.14),'sit'),
 ('云','d2e6ff','8382c4',0,-66,-6,'shut',(-.69,-.79,1.86),(.34,-1,1.29),'curl'),
 ('棋','ebcca3','564653',-11,-7,-6,'worry',(-1.24,-.22,1.97),(1.29,-.26,.88),'dangle'),
 ('灯','ffe681','34517e',-26,-11,-7,'curious',(-1.28,-.51,2.12),(.75,-.68,1.04),'step'),
 ('鉴','aebcff','403378',12,0,4,'serious',(-1.26,-.49,1.65),(1.28,-.48,1.69),'wide'),
 ('苗','b8ec7f','436f30',-17,-15,25,'happy',(-.92,-.97,.91),(.43,-1.05,.93),'kneel'),
 ('盾','7dc9b1','25464e',26,9,15,'serious',(-.48,-1.04,1.24),(1.13,-.14,1.05),'dash'),
 ('结','ff9a96','923965',0,-4,0,'shut',(-.78,-.95,1.57),(.78,-.95,1.57),'lotus'),
 ('书','f5c27b','77462f',-12,6,3,'wink',(-.69,-1.12,1.26),(1.15,-.47,2.04),'step')]
G='f4bc55'; W='fff2cf'; K='211934'; J='42bbac'; B='754031'
scene=bpy.context.scene
scene.render.engine='CYCLES'
pref=bpy.context.preferences.addons['cycles'].preferences
try:
 pref.compute_device_type='OPTIX'; devices=pref.get_devices_for_type('OPTIX')
 for d in devices:d.use=d.type=='OPTIX'
 if any(d.use for d in devices):scene.cycles.device='GPU'
except Exception:pass
scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.cycles.max_bounces=5
scene.render.resolution_x=scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
scene.world.color=(.32,.35,.43);scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.39,.5,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.58
bpy.context.preferences.filepaths.save_version=0
M={}
def material(c):
 if c not in M:
  m=bpy.data.materials.new(c);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];rgb=tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,);p.inputs['Base Color'].default_value=rgb;m.diffuse_color=rgb
  p.inputs['Roughness'].default_value=.23 if c in (K,G) else .43
  if c==G:p.inputs['Metallic'].default_value=.65
  if c==skin:p.inputs['Subsurface Weight'].default_value=.045
  M[c]=m
 return M[c]
def obj(o,c,pos,rot=(0,0,0),parent=True):
 o.location=pos;o.rotation_euler=tuple(rad(a) for a in rot);o.data.materials.append(material(c));o.name=part
 if parent:o.parent=root
 return o
def ball(p,s,c,rot=(0,0,0),parent=True):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24);o=bpy.context.object;o.scale=(s,s,s) if isinstance(s,(float,int)) else s
 for f in o.data.polygons:f.use_smooth=True
 return obj(o,c,p,rot,parent)
def box(p,s,c,r=.05,rot=(0,0,0),parent=True):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object
 for v in o.data.vertices:v.co=Vector([a*b for a,b in zip(v.co,s)])
 mod=o.modifiers.new('Soft edges','BEVEL');mod.width=r;mod.segments=5;mod.harden_normals=True
 return obj(o,c,p,rot,parent)
def rod(a,b,r,c,end=None,parent=True):
 v=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=r,radius2=r if end is None else end,depth=v.length);o=bpy.context.object;obj(o,c,(Vector(a)+Vector(b))/2,parent=parent);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();mod=o.modifiers.new('Edge','BEVEL');mod.width=min(.022,r*.23);mod.segments=3;return o
def tube(pts,r,c,loop=False,parent=True):
 cu=bpy.data.curves.new(part,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;cu.resolution_u=16;cu.use_fill_caps=True
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1);sp.use_cyclic_u=loop
 for pt,v in zip(sp.bezier_points,pts):pt.co=v;pt.handle_left_type=pt.handle_right_type='AUTO'
 o=bpy.data.objects.new(part,cu);scene.collection.objects.link(o);return obj(o,c,(0,0,0),parent=parent)
def ring(p,r,thick,c,vert=False,parent=True):
 x,y,z=p; tube([(x+r*cos(i*pi/6),y if vert else y+r*sin(i*pi/6),z+r*sin(i*pi/6) if vert else z) for i in range(12)],thick,c,True,parent)
def shell(low,high,extra,c):
 vs=[];faces=[]
 for j in range(41):
  t=low+(high-low)*j/40;rr=cos(t)*(1-.20*sin(t))+extra
  for i in range(80):
   a=pi*i/40;vs.append((rr*cos(a),.83*rr*sin(a),1.47+1.25*sin(t)))
   if j:
    n=(j-1)*80+i;k=(j-1)*80+(i+1)%80;faces.append((n,k,k+80,n+80))
 mesh=bpy.data.meshes.new(part);mesh.from_pydata(vs,[],faces);mesh.update();o=bpy.data.objects.new(part,mesh);scene.collection.objects.link(o);obj(o,c,(0,0,0))
 for f in mesh.polygons:f.use_smooth=True

def face():
 global part
 part='Pear';shell(-pi/2,pi/2,0,skin)
 part='Face'
 for d in (-1,1):
  x=d*.49;ball((x,-.255,2.37),(.43,.426,.405),skin)
  if eye in ('shut','happy') or (eye=='wink' and d==1):
   h=.067 if eye=='happy' else -.057;tube([(x-.16,-.663,2.38),(x,-.695,2.38+h),(x+.16,-.663,2.38)],.031,K)
  else:
   ball((x,-.614,2.39),(.246,.105,.242),'486539');ball((x,-.684,2.39),(.193,.092,.198),'151526');ball((x-.061,-.766,2.46),.046,'ffffff');ball((x+.066,-.763,2.34),.021,'ffffff')
  if eye in ('serious','worry'):
   h=.074 if eye=='serious' else -.064;tube([(x-d*.17,-.685,2.57-h),(x,-.69,2.61),(x+d*.15,-.63,2.61+h)],.034,K)
  ball((d*.54,-.532,1.985),(.124,.044,.056),'f69483',(0,0,33*d))
 if eye=='happy':ball((0,-.716,1.99),(.163,.056,.105),'54243a',(18,0,0));ball((0,-.775,1.95),(.086,.02,.04),'ff9390')
 elif eye=='curious':ball((0,-.72,2),(.063,.04,.074),K)
 else:
  h=-.055 if eye in ('serious','worry') else .061;tube([(-.194,-.702,2+h),(0,-.74,2),(.194,-.702,2+h)],.022,K)

def clothes():
 global part
 part='Silk';shell(-1.15,.18,.04,silk);shell(.14,.20,.056,G);shell(-1.17,-1.12,.052,G)
 for d in (-1,1):tube([(d*.92,-.26,1.71),(d*.65,-.65,1.58),(0,-.902,1.25)],.063,W)
 if e in '戈山盾':
  for z in (.79,1.01,1.23):
   for x in (-.48,-.24,0,.24,.48):ball((x,-.86+.52*x*x+.43*(z-1.25)**2,z),(.14,.077,.14),G if x==0 else '738397')
 elif e in '云月竹':
  for z in (1.56,1.69):ball((0,0,z),(1.055,.92,.164),W if e=='云' else silk)
  ball((.57,-.79,1.28),(.17,.106,.49),W if e=='云' else silk,(0,-27,0))
 else:
  tube([(0,-.91,1.25),(.33,-.844,1.04),(.55,-.65,.74)],.045,G)
 ball((0,-.914,1.28),(.133,.06,.133),G);ball((0,-.97,1.28),(.081,.036,.081),J)
 part='Gesture'
 for d,p in ((-1,L),(1,R)):
  a=(.81*d,-.12,1.48);b=Vector(p);mid=(Vector(a)+b)*.5;mid.x+=d*.21;mid.z-=.16
  cuff=mid.lerp(b,.63);tube([a,mid,cuff],.20,silk);rod(mid.lerp(b,.49),cuff,.219,G);tube([cuff,b],.141,skin);ball(b,(.212,.18,.195),skin);ball(b+Vector((-.12*d,-.075,.08)),.095,skin)
 part='Feet'
 positions={'sit':((-.64,-.61,.31),(.64,-.61,.31)),'wide':((-.72,-.12,.2),(.72,-.12,.2)),'jump':((-.73,-.2,.04),(.93,.18,.58)),'lotus':((-.37,-.73,.37),(.37,-.73,.37)),'dash':((-.81,-.38,.09),(1.11,.43,.36)),'step':((-.56,-.55,.45),(.56,0,.12)),'curl':((-.6,-.31,.37),(.42,-.55,.16)),'dangle':((-.39,.02,-.12),(.54,-.2,.04)),'kneel':((-.72,-.28,.4),(.58,.23,.21))}
 for d,p in zip((-1,1),positions[feet]):
  if feet in ('sit','lotus','kneel','step'):
   knee=Vector((d*.53,-.46,.48));ball(knee,(.32,.34,.31),silk);tube([(d*.42,-.11,.53),knee,p],.205,skin)
  else:rod((.4*d,0,.53),p,.18,skin)
  ball(p,(.304,.395,.211),skin,(25 if feet in ('sit','step','lotus') else 0,0,d*23))

def blossom(p,r,c):
 x,y,z=p
 for i in range(6):
  a=pi*i/3;ball((x+r*cos(a)*.62,y,z+r*sin(a)*.62),(r*.54,r*.23,r*.34),c,(0,-60*i,0))
 ball((x,y-r*.21,z),r*.31,G)

def headgear():
 global part
 part='Crown'
 if e=='云':
  ball((0,.02,2.71),(.83,.5,.33),silk);tube([(0,0,2.79),(.6,0,2.99),(1.02,0,2.57)],.17,silk);ball((1.03,0,2.48),.22,W)
  for i in range(13):ball((.73*cos(i*pi/12),-.45*sin(i*pi/12),2.7),.134,W)
  return
 if e=='竹':rod((0,.03,2.75),(0,.03,3.21),1.13,'df9c46',.07);ring((0,.03,2.75),1.12,.046,G);return
 if e in '花莲苗':
  if e=='苗':
   tube([(0,0,2.62),(0,0,2.95),(.08,0,3.15)],.043,'448a39')
   for d in (-1,1):ball((d*.21,0,3.05),(.31,.088,.135),'77ce36',(0,-d*32,0))
  else:
   for i in range(3):blossom(((i-1)*.45,-.22,2.77+(.12 if i==1 else 0)),.27 if i!=1 else .344,'ff7fae' if e=='花' else 'ffe1eb')
  return
 if e=='月':
  ball((0,0,2.71),(.54,.42,.26),silk);tube([(.34,0,2.8),(0,0,2.93),(-.06,0,3.21),(.11,0,3.43)],.087,G);return
 if e=='火':
  for d in (-1,0,1):rod((d*.29,0,2.6),(d*.54,0,3.65-abs(d)*.4),.265,'ff5d1a',.023)
  ball((0,-.22,2.95),(.19,.1,.31),G);return
 ball((0,.015,2.73),(.51,.415,.28),silk);ring((0,.015,2.724),.45,.047,G);ball((0,-.425,2.78),.084,G)
 if e=='冕':
  box((0,0,3.01),(1.65,.98,.128),K);box((0,0,3.07),(1.69,1.01,.053),G,.019)
  for d in (-1,1):
   for x in (.65,.8):
    rod((x*d,-.435,2.98),(x*d,-.435,2.51),.012,G)
    for j in range(5):ball((x*d,-.435,2.93-j*.092),.039,J if j%2 else G)
 elif e in '戈山盾':
  for d in (-1,1):
   if e=='戈':tube([(d*.16,0,2.91),(d*.59,.1,3.51),(d*1.45,.51,3.35)],.083,'dc3345')
   else:rod((d*.31,0,2.74),(d*.79,.05,3.3),.149,G,.015)
 elif e in '衡书鉴':box((0,0,2.81),(2.49,.17,.139),K);ball((0,0,3.02),.137,G)
 elif e=='玺':
  for i in (-1,0,1):rod((i*.29,0,2.72),(i*.49,0,3.36-abs(i)*.17),.197,G,.026)
 elif e=='棋':
  for i in (-1,0,1):box((i*.29,0,3.02),(.21,.34,.33),W if i else K)
 elif e=='枢':
  ring((0,-.2,3.04),.29,.08,G,True)
  for i in range(8):box((.37*sin(i*pi/4),-.2,3.04+.37*cos(i*pi/4)),(.115,.15,.155),G,.02,(0,45*i,0))
 else:ball((0,0,3),.141,G);rod((-.72,0,2.82),(.72,0,2.82),.033,G)
