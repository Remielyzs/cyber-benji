"""Art direction for the 22 sculpted characters. Coordinates are local to the body."""
from math import sin,cos,sqrt,pi
import sculpt as s
from sculpt import ball,tube,rod,ring,box,G,W,K

# Finish, gaze and expression. Body proportions are shared in sculpt.shell.
STYLE={
 '冕':('silk',-.025,'smirk'), '镜':('porcelain',.05,'oh'),
 '玺':('brocade',0,'grit'), '竹':('linen',0,'zen'),
 '衡':('porcelain',-.06,'hmm'), '戈':('armour',-.035,'roar'),
 '笔':('velvet',-.045,'wince'), '莲':('silk',0,'beam'),
 '枢':('jade',.042,'smirk'), '火':('lacquer',0,'laugh'),
 '花':('silk',-.04,'tongue'), '月':('velvet',0,'zen'),
 '山':('armour',.02,'grit'), '舟':('lacquer',0,'laugh'),
 '云':('plush',0,'snore'), '棋':('porcelain',.065,'panic'),
 '灯':('brocade',-.06,'oh'), '鉴':('armour',.05,'hmm'),
 '苗':('linen',0,'beam'), '盾':('jade',-.034,'grit'),
 '结':('silk',0,'zen'), '书':('linen',-.03,'smirk')}


def finish(mat,rough,metal=0,coat=0,sheen=0,grain=None,trans=0):
    tree=mat.node_tree; p=tree.nodes['Principled BSDF']
    for name,val in [('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',.18),('Sheen Weight',sheen),('Transmission Weight',trans)]:
        p.inputs[name].default_value=val
    if grain:
        noise=tree.nodes.new('ShaderNodeTexNoise');noise.location=(-610,-260);noise.inputs['Scale'].default_value=grain[0];noise.inputs['Detail'].default_value=3
        bump=tree.nodes.new('ShaderNodeBump');bump.location=(-320,-240);bump.inputs['Strength'].default_value=grain[1];bump.inputs['Distance'].default_value=.022
        tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])


def materials(kind):
    finish(s.material(G),.235,.84,.28,grain=(95,.055))
    finish(s.material(s.J),.18,.04,.44,trans=.28)
    finish(s.material(s.B),.35,coat=.33,grain=(23,.09))
    finish(s.material('738397'),.29,.84,.23,grain=(98,.1))
    textile=s.material(s.silk); skin=s.material(s.skin)
    if kind in ('porcelain','lacquer'):
        finish(textile,.24,.12,.55);finish(skin,.245,coat=.43)
    elif kind=='jade':
        finish(textile,.24,.09,.38,trans=.18);finish(skin,.26,coat=.35,trans=.14)
    elif kind=='armour':
        finish(textile,.285,.68,.27,grain=(103,.11));finish(skin,.37,coat=.12)
    elif kind in ('plush','velvet'):
        finish(textile,.77,sheen=.86,grain=(94,.5));finish(skin,.55,sheen=.23,grain=(152,.13))
        if kind=='plush':finish(s.material(W),.86,sheen=.78,grain=(68,.52))
    elif kind=='linen':finish(textile,.69,sheen=.27,grain=(114,.39))
    else:finish(textile,.33,.07,.12,.46,(159,.12))


def front(x,z):
    h=(z-1.47)/1.25
    return -.83*sqrt(max(.001,(1-h*h)*(1-.2*h)**2-x*x))


def face():
    e=s.e;_,gaze,mood=STYLE[e]
    s.part='Pear';s.shell(-pi/2,pi/2,0,s.skin);s.part='Expression'
    for d in (-1,1):
        x=d*.49;ball((x,-.255,2.37),(.43,.426,.405),s.skin)
        closed=s.eye in ('shut','happy') or (s.eye=='wink' and d==1)
        if closed:
            h=.097 if s.eye=='happy' else -.064
            tube([(x-.172,-.658,2.39),(x,-.692,2.39+h),(x+.172,-.658,2.39)],.032,K)
            if mood=='snore':tube([(x-.128,-.651,2.315),(x,-.67,2.29),(x+.128,-.651,2.315)],.013,'7a6297')
        else:
            rad=.259 if mood in ('panic','oh','wince') else .23
            lift=.043 if mood=='panic' else (-.044 if e in '笔书' else 0)
            ball((x,-.608,2.39),(rad,.107,rad),'53663e')
            ball((x,-.671,2.39),(rad*.88,.081,rad*.88),'fff7e0')
            pupil=.125 if mood in ('panic','hmm') else .165
            xx=x+gaze;zz=2.39+lift
            ball((xx,-.727,zz),(pupil,.071,pupil*1.09),'170f22')
            ball((xx-.052,-.795,zz+.054),.041,'ffffff');ball((xx+.048,-.791,zz-.055),.019,'ffffff')
            if s.eye in ('serious','worry') or mood in ('smirk','hmm','oh'):
                h={'serious':.09,'worry':-.07}.get(s.eye, .059 if d==1 else -.016)
                tube([(x-d*.173,-.683,2.61-h),(x,-.682,2.64),(x+d*.139,-.635,2.64+h*.57)],.034,K)
        for k in range(3):
            a=d*(.44+k*.063);z=2.025+(.02 if k==1 else 0)
            ball((a,front(a,z)-.008,z),(.024,.023,.021),'fb987e')
    def lip(points,thick=.023):tube([(x,front(x,z)-.015,z) for x,z in points],thick,K)
    if mood in ('beam','laugh','roar','tongue','panic'):
        w,h={'beam':(.162,.103),'laugh':(.24,.144),'roar':(.182,.137),'tongue':(.153,.083),'panic':(.098,.119)}[mood]
        ball((0,-.717,2.005),(w,.062,h),'401832',(-20,0,0))
        if mood!='panic':ball((.045 if mood=='tongue' else 0,-.789,2.005-h*.56),(w*.58,.029,.082 if mood=='tongue' else h*.34),'fe7774')
        if mood=='roar':box((0,-.764,2.072),(.21,.052,.069),W,.026)
    elif mood in ('snore','oh'):
        ball((0,-.724,2),(.078,.044,.081),K)
        if mood=='snore':
            bubble=s.material('abe2ff');finish(bubble,.13,coat=.8,trans=.68)
            ball((.127,-.819,2.054),.143,'abe2ff');ball((.097,-.943,2.104),.028,'ffffff')
    elif mood=='smirk':lip([(-.189,1.99),(-.02,1.966),(.139,2.011),(.213,2.093)],.029)
    elif mood=='grit':lip([(-.18,1.979),(-.09,2.028),(.109,2.028),(.19,1.975)],.032)
    elif mood=='hmm':lip([(-.139,2.01),(-.013,2),(.11,2.037)],.026)
    elif mood=='wince':lip([(-.2,1.99),(-.105,2.04),(0,1.984),(.105,2.04),(.2,1.99)])
    else:lip([(-.19,2.048),(0,1.968),(.19,2.048)],.026)
    if mood in ('panic','wince'):
        d=-1 if mood=='panic' else 1
        ball((.814*d,-.521,2.19),(.079,.076,.114),'65d5f2');rod((.814*d,-.521,2.21),(.825*d,-.519,2.38),.075,'65d5f2',.004)
    if mood=='panic':
        for d in (-1,1):ball((.527*d,-.651,2.125),(.059,.052,.078),'91e8ff')


def ornaments():
    e=s.e;kind=STYLE[e][0];s.part='Finishing'
    if kind in ('silk','brocade'):
        for j in range(-6,7):
            a=j*.18
            x=.94*sin(a);y=-.79*cos(a);z=.70+.046*(j%2)
            ball((x,y,z),(.036,.037,.041),G)
    if e=='冕':
        for d in (-1,1):
            for j in range(5):
                ball((d*1.12,-.47,1.26+j*.233),.061,G)
            ball((d*1.12,-.52,1.2),.122,s.J)
        for j in range(-2,3):ball((.125*j,-.496,2.993),.043,G)
    if e=='云':
        # Curly fleece along the cushion and cap, with silhouette visible at card size.
        for i in range(32):
            a=pi*i/16
            ball((1.46*cos(a),.51*sin(a),.15+.12*abs(cos(a))),(.263,.29,.2+.041*sin(7*a)),W,parent=False)
    if e=='棋':
        for x in (-.23,0,.23):ball((x,-.362,2.812),.039,G)
    if e=='火':
        m=s.material('ff681a');p=m.node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(1,.082,.007,1);p.inputs['Emission Strength'].default_value=1.15
    if e=='灯':
        p=s.material('ff8821').node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(1,.13,.015,1);p.inputs['Emission Strength'].default_value=1.4
    materials(kind)

