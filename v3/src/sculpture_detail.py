"""Local, reproducible spring study at W, Q03 and Q06 plus contact closeups.
Standalone review only. The same figures are called by the Fudi scene.
"""
from fudi_detail import CAMERAS as COURT
from fudi import SPRING
from fudi_spring import make

def shot(eye,target,lens,aspect=1.5):
    x,y=SPRING[:2]
    return ((x+eye[0],y+eye[1],eye[2]),(x+target[0],y+target[1],target[2]),lens,aspect)

CAMERAS={k:COURT[k] for k in ('fudi_spring','fudi_rims','fudi_stone')}
CAMERAS.update({
    'sculpture_carrier':shot((-5.945,-.413,1.565),(-2.31,-1.703,.835),52,1.27),
    'sculpture_grip':shot((-3.554,-1.561,.945),(-2.47,-1.40,.602),71,1.50),
    'sculpture_face':shot((-3.773,-1.159,1.605),(-2.332,-1.647,1.383),83,1.32),
    'sculpture_yoke':shot((-2.192,-3.626,1.53),(-2.24,-1.75,.955),37,1.15),
    'sculpture_hands':shot((-.472,-.324,1.279),(.18,-.97,.85),60),
    'sculpture_draw':shot((2.163,-2.168,1.906),(.371,-1.114,.94),33,1.2),
    'sculpture_wash':shot((2.788,2.138,1.565),(1.13,1.091,.812),35,1.26),
    'sculpture_basin':shot((-.19,.11,1.076),(.959,1.086,.777),36,1.32),
    'sculpture_child':shot((-.946,1.582,1.338),(.317,1.502,.683),32,1.19),
})

def build(g,year):
    with g.at(*SPRING):
        make(g,str(year)=='2017')
