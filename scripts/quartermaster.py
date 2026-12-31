"""Blender -b -P scripts/quartermaster.py -- output-directory"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import render_court as studio
from render_court import s,atelier,box,ball,rod,tube,ring,G,K,W
studio.ROOT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
studio.ROOT.mkdir(exist_ok=True,parents=True)
s.scene.render.resolution_x=s.scene.render.resolution_y=1600
s.CAST.append(('令','b3cf64','46553a',-9,2,5,'serious',(-1.03,-.79,1.18),(1.13,-.68,1.52),'wide'))
atelier.STYLE['令']=('silk',-.06,'grit')
def costume():
    s.part='Lotus command cap'
    rod((0,0,2.61),(0,0,2.91),.75,'273728',.81)
    ball((0,0,2.97),(.982,.91,.248),'596a44',(0,-4,0))
    ball((0,-.55,2.762),(.76,.517,.065),'1c2427',(-4,0,0))
    ring((0,0,2.825),.794,.033,G)
    ball((0,-.835,2.968),(.19,.062,.187),'8f2935');ring((0,-.884,2.968),.173,.022,G,True)
    for j in (-1,0,1):ball((j*.068,-.914,2.973),(.04,.02,.107 if not j else .08),G,(0,j*38,0))
    s.part='Field jacket'
    for j in (-1,1):
        box((j*.83,-.36,1.681),(.44,.32,.095),'c08430',.04,(0,j*15,0))
        for i in range(3):box((j*(.74+i*.083),-.45,1.751-i*.022),(.034,.18,.023),W,.008)
        ball((j*.097,-.776,2.099),(.12,.045,.034),K,(0,j*13,0))
    for i,c in enumerate(('bc3240','f2d9a5','2d8b93')):box((.36+i*.078,-.867+i*.034,1.46),(.078,.06,.132),c,.008)
    s.part='Gridded order board'
    box((-1.03,-1.01,1.21),(.95,.103,1.032),'743c22',.061)
    box((-1.03,-1.07,1.21),(.847,.028,.917),W,.022)
    for i in range(-3,4):
        box((-1.03+i*.109,-1.091,1.21),(.008,.008,.81),'bdb88c',.001)
        box((-1.03,-1.091,1.21+i*.109),(.76,.008,.008),'bdb88c',.001)
    box((-1.03,-1.1,1.693),(.377,.09,.132),G,.035)
    for i in (0,1):box((-.92+i*.11,-1.117,1.21),(.096,.035,.096),'b72826',.006)
    for a,b in [((-.89,1.42),(-1.32,1.42)),((-1.32,1.42),(-1.204,1.52)),((-1.32,1.42),(-1.204,1.32))]:rod((a[0],-1.115,a[1]),(b[0],-1.115,b[1]),.026,'b72826')
    ball((-1.37,-1.109,1.075),(.102,.078,.121),s.skin)
    s.part='Brass measuring stick'
    box((1.298,-.76,2.057),(.218,.098,1.86),G,.027,(0,17,0))
    for i in range(13):box((1.174+i*.024,-.821,1.87+i*.078),(.129 if i%3==0 else .069,.013,.017),K,.003,(0,17,0))
    ball((1.568,-.759,2.95),(.059,.065,.059),'95242f')
    atelier.materials('silk')
studio.build(len(s.CAST)-1,costume)
