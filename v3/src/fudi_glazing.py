"""Shopfront systems facing local -Y. The aperture is not filled behind the glass."""
from math import pi
from fudi_forms import bevel,oval

CLEAR='glass:#c4d7d6'
STEEL='steel:#bebbb4'
BLACK='metal:#31363a'
SEAL='rubber:#272823'
JAMB='steel:#837f77'
WARM='bronze:#c7a668'


def pivot_leaf(g,w,h,sign,angle,pull=1.37,metal=STEEL):
    """Local pivot at the bottom hinge. sign=-1 is the left leaf as seen from outside."""
    with g.at(0,0,a=sign*angle):
        u=-sign*w/2
        g.box(u,0,.5*h,w,.012,h-.035,CLEAR)
        for z in (.059,h-.048):
            bevel(g,u,0,z,w+.007,.037,.076,.004,metal)
            g.box(u,0,z+.039 if z<1 else z-.039,w,.021,.006,SEAL)
            g.cyl(-sign*.049,0,.024 if z<1 else h-.021,.018,.035,BLACK,12)
            for x in (-sign*.087,-sign*(w-.114)):
                for s in (-1,1):g.beam((x,.018*s,z),(x,.021*s,z),.005,BLACK,8)
        xx=-sign*(w-.091)
        for side in (-1,1):
            y=side*.067
            for z in (1.192-pull*.372,1.192+pull*.372):
                g.beam((xx,0,z),(xx,y,z),.011,metal,12)
                g.beam((xx,.008*side,z),(xx,.015*side,z),.026,metal,16)
                g.beam((xx,.014*side,z),(xx,.019*side,z),.019,JAMB,16)
            g.cyl(xx,y,1.192,.016,pull,metal,16)
            for t in (-1,1):
                g.cyl(xx,y,1.192+t*(pull/2-.006),.0164,.01,JAMB,16)
            g.box(-sign*(w-.041),side*.011,.168,.057,.012,.089,metal)
        # Slim near-transparent collision stripe.
        g.box(u,0,1.006,w-.015,.014,.027,'glass:#a4aca5')


def door(g,w,h,frame=BLACK,angle=1.24,handle=STEEL,pull=1.37):
    leaf=(w-.082)/2
    for s in (-1,1):
        with g.at(s*(w/2-.033),0):
            pivot_leaf(g,leaf,h-.049,s,angle,pull,handle)
        g.box(s*(w/2-.011),0,h/2,.024,.086,h,frame)
    g.box(0,0,h-.019,w,.089,.038,frame)
    g.box(0,0,.006,w,.166,.012,STEEL)
    for u in (-.22,.22):
        g.box(u,0,h-.055,.35,.042,.036,STEEL)


def bay(g,w,h,frame=BLACK,door_w=1.92,door_h=2.6,opened=True,
        metal=STEEL,base=.098,offset=0,panewidth=1.59,shared_left=False):
    """Continuous light, glazing beads, neoprene gaskets and double doors."""
    if door_w:
        with g.at(offset,0):
            door(g,door_w,door_h,frame,1.21 if opened else 0.,metal)
            if h-door_h>.16:
                g.box(0,0,(door_h+h)*.5,door_w,.013,h-door_h-.02,CLEAR)
                g.box(0,0,door_h,door_w,.096,.067,frame)
    ranges=[(-w/2,w/2)] if not door_w else [(-w/2,offset-door_w/2),(offset+door_w/2,w/2)]
    g.box(0,0,h-.028,w,.122,.055,frame)
    for a,b in ranges:
        if b-a<.09:continue
        n=max(1,round((b-a)/panewidth))
        step=(b-a)/n
        g.box((a+b)/2,0,base*.5,b-a,.124,base,frame)
        g.box((a+b)/2,0,base+.003,b-a,.031,.008,SEAL)
        for i in range(n):
            g.box(a+(i+.5)*step,0,(h+base)/2,step-.033,.012,h-base-.027,CLEAR)
        for j in range(n+1):
            if shared_left and j==0 and abs(a+w/2)<.00001:
                continue
            if j in (0,n):
                g.box(a+j*step,0,h*.5,.054,.118,h,frame)
            else:
                g.box(a+j*step,0,h*.5,.042,.085,h,frame)
                g.box(a+j*step,-.043,h*.5,.024,.007,h-.061,JAMB)
            g.box(a+j*step,0,h*.5,.066,.019,h-.012,SEAL)


def canopy(g,width,d=1.7,n=5,previous=0):
    step=width/n
    for j in range(n):
        x=(j+.5-n/2)*step
        g.box(x,-.5*d,0,step-.012,d,.023,'glass:#acc6c8')
        for k in (-1,1):
            x1=x+.38*step*k
            for y in (-.19,-d+.17):
                g.cyl(x1,y,.022,.031,.016,STEEL,10)
                g.cyl(x1,y,-.022,.022,.028,STEEL,10)
    for j in range(n+1):
        x=(j-n/2)*step
        if j>0 or not previous:
            g.box(x,-.5*d,-.065,.046,d,.128,BLACK)
            g.box(x,-.5*d,-.122,.097,d,.024,JAMB)
        if j%2==0 and (j>0 or not previous or previous%2==1):
            g.beam((x,-.18,.844),(x,-d+.147,.019),.015,STEEL,8)
            g.box(x,-.123,.828,.11,.182,.138,JAMB)
    g.box(0,-d,-.034,width,.053,.102,STEEL)
    g.box(0,-d+.028,-.073,width,.109,.043,BLACK)
