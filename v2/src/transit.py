"""Zhongshan Park station · 2025 street/licensed IMG 01–03. Openings, not tunnels."""
from math import pi,cos,sin
from architecture import sign,STEEL,INK
import life,trees
GRAN='#a39f98';WHITE='#f5f3ed';GRAPH='#555956';GLASS='#c1e5ea';CRIMSON='#a92e26'
def exit_portal(g,no,stage):
    if stage==0:
        g.box(0,0,2,7,13,4,'#868986');return
    start=len(g.v)
    g.box(0,0,.198,7,13,.41,GRAN)
    g.box(0,1,.416,5.8,10,.026,'#202522')
    g.box(0,4.8,1.1,5.76,1,1.4,'#343836')
    for i in range(3):
        y=-6.7-.392*i; z=.412-.137*i
        g.box(0,y,z/2,(8.1+1.58*i if no==2 else 7.1+.62*i),.42,z,GRAN)
        for j in range(-3 if no==2 else -2,5 if no==2 else 4):g.box((j-.5)*1.19,y-.015,z/2,.012,.417,z+.004,'#505052')
        for u in (.075,.12,.165):g.box(0,y-u,z,(8.1+1.58*i if no==2 else 7.1+.62*i),.016,.006,'#777573')
        if i==1:
            g.box(0,y-.22,z-.057,.81,.024,.109,'#e2c13a')
            g.text('小心台阶',0,y-.235,z-.057,.55,.082,INK)
    for s in (-1,1):
        g.box(s*3.24,0,.695,.53,12.89,.59,GRAN)
        g.box(s*3.24,0,1.03,.59,12.98,.095,GRAPH)
        g.box(s*3.24,0,2.278,.044,12.34,2.45,GLASS)
        for i in range(9):
            y=1.5*i-6
            g.box(s*3.24,y,2.24,.082,.065,2.55,STEEL)
            if i%3==0:g.box(s*3.24,y,2.1,.29,.29,2.8,GRAPH)
        g.box(s*3.2,-6.25,2.1,.48,.48,3.4,STEEL if no<3 else WHITE)
        g.box(s*3.2,-6.50,1.94,.365,.04,2.64,'#c69b52')
        g.box(s*3.2,-6.53,1.94,.339,.032,2.61,CRIMSON)
        for i,letter in enumerate('事事如意福满门' if s>0 else '岁岁平安春常在'):
            g.text(letter,s*3.2,-6.551,3-i*.361,.23,.28,INK)
        for m in (.24,2.64):
            g.box(s*m,-1,.77,.139,5.8,.71,GLASS)
            g.box(s*m,-1,1.13,.155,5.76,.078,INK)
            for p in (-1,1):
                g.beam((s*m-.071,-1+2.85*p,.8),(s*m+.071,-1+2.85*p,.8),.371,GRAPH,20)
            g.box(s*m,-1,.526,.22,6.14,.21,'#82837e')
        for j in range(10):
            g.box(s*1.421,-3.4+j*.37,.46,2.24,.041,.029,'#a1a299')
        g.cyl(s*2.44,-3.85,1.1,.107,1.32,GRAPH)
        g.box(s*2.44,-3.85,1.77,.48,.16,.26,'#1b1c1c')
        g.box(s*2.44,-3.945,1.77,.28,.065,.04,'#46a077')
        g.box(s*1.56,-3.94,.78,.068,.076,.87,'#a28e60')
        g.box(s*1.56,-3.94,1.08,1.63,.076,.34,'#882d20')
        g.text('注意安全',s*1.56,-3.982,1.08,.81,.135,WHITE)
    # Roof recesses and sign
    g.box(0,-.98,3.77,7.12,15.56,.49,'#aaa9a6' if no<3 else '#323639')
    g.box(0,-6.24,3.61,7.01,.65,.58,'#5b5c5c' if no<3 else WHITE)
    g.box(0,-6.57,3.23,2.82,.25,.49,'#bbbcb8')
    g.box(-.85,-6.707,3.24,.46,.03,.19,'#a11923')
    g.text('S1',-.85,-6.73,3.24,.24,.145,WHITE)
    for s,x,z,w,h in [('无锡地铁',-1.49,3.5,.42,.12),('中山公园站',-.07,3.533,1.24,.207),('Zhongshan Park',-.07,3.32,1.19,.125),(str(no),1.02,3.48,.29,.44),('号口',1.422,3.55,.38,.19),('Entrance',1.42,3.33,.44,.09)]:
        g.text(s,x*.815,-6.715,z-.23,w*.815,h*.89,INK)
    for s in [-1,1]:
        for j in range(6):
            y=-7.82+j*2.4
            g.box(s*1.275,y,3.506,1.12,.73,.053,'#575c5b')
            g.box(s*1.275,y,3.47,.99,.63,.03,'#fff5c7')
        for k in range(5):g.box(s*(2.6+.16*k),-.8,3.51,.108,15.22,.038,'#2a2d2c')
        g.box(s*3.56,-.92,3.88,.11,15.71,.35,'#424749')
    for j in range(10):g.box((j-4.5)*.57,-.85,3.52,.012,15.54,.024,GRAPH)
    g.box(0,-8.79,3.8,7.33,.19,.22,'#414849')
    g.box(0,-8.79,4.017,7.54,.31,.077,INK)
    if no==3:
        g.box(0,-8.65,3.72,7.11,.27,.57,'#e8e8de')
        for j in range(84):
            x=(j-41.5)*.088
            for k in range(7):
                def pt(a):
                    return x,-8.8+a*1.35,4.06+.78*a+.28*a*a+.34*(x/3.68)**10
                g.beam(pt(k/7),pt((k+1)/7),.06,'#565a5d' if j%2 else '#74797c',6)
        for s in (-1,1):
            g.box(s*3.53,-8.1,4.92,.39,1.44,.31,'#717678')
            g.box(s*4.56,-1,.3,1.67,13,.6,'#776f69')
            for z in (.83,1.33):g.box(s*5.31,-1,z,.06,13,.07,GRAPH)
            for i in range(6):g.box(s*5.31,-7+i*2.5,1,.076,.076,.85,GRAPH)
    for i in range(2):
        g.box((-6.66 if no==2 else -4.62)-.53*i,-7.36,.43,.51,.52,.87,'#8b8982')
        g.box((-6.66 if no==2 else -4.62)-.53*i,-7.36,.74,.52,.57,.163,INK)
        g.box((-6.66 if no==2 else -4.62)-.53*i,-7.36,.89,.55,.59,.08,STEEL)
    if stage==3:
        for x in (-1.29,1.29):g.cyl(x,-6.53,3.5,.032,.5,STEEL,10)
        for k in range(12):g.box(-1.83+.032*k,-5.24,.423,.013,2.53,.015,'#77756f')
        g.cyl(2.12,-6.85,3.29,.091,.5,GRAPH,16)
        g.ball(2.12,-6.85,3.02,.113,.113,.116,INK,12)
    if no==2:
        # Exit 2 has a higher canopy relative to the measured width in the photograph.
        # Mesh.g.v uses exported Y-up positions. Keep steps and handrails fixed.
        for i in range(start,len(g.v)):
            x,h,z=g.v[i]
            g.v[i]=(x,h+.70*min(1,max(0,(h-1.23)/1.91)),z)
        if stage>=2:
            for j in range(7):
                with g.at(4.28,j*.81-5.7):trees.bush(g,32+j,1.19)
            g.box(-6.64,-5.19,.495,1.69,1.63,.99,'#dddedd')
            with g.at(-6.6,-5.21,.97):trees.tree(g,220,4.18,'pine')
            for j in range(16):
                g.box(0,-6.11-j*.034,.419,5.9,.016,.014,'#515050')
            for k in range(-3,4):
                g.box(k*.88,-5.24,.413,.014,2.31,.017,'#6e6a64')
            # Weathered non-slip step nosings and tile joints.
            for k in range(3):
                y=-6.7-.392*k;z=.412-.137*k
                for j in range(9):
                    b=(j-4)*1.06
                    if abs(b)<(7+1.58*k)/2:
                        g.box(b,y,z+.002,1.047,.361,.008,['#b1aaa0','#bdb9b0','#b7b0a4'][(j+2*k)%3])
                for i in (-1,1):
                    g.box(i*(3.63+k*.68),y-.216,z-.064,.227,.026,.083,'#d79238')
            for i in (-1,1):
                for j in (0,1,2):g.box(i*2.86,-8.89,4.43+.061*j,.057,.023,.024,'#919799')
                for j in range(6):
                    g.box(i*.94,-3.48+.452*j,.484,.086,.38,.034,'#a6adab')
def build(g,stage):
    for no,x,y,a in [(1,-41,-28,0),(2,16,-28,0),(3,19,105,pi)]:
        g.group('11 · S1 中山公园站 · '+str(no)+'号口')
        with g.at(x,y,.09 if no==3 else .02,a):
            exit_portal(g,no,stage)
            if stage>=2:
                g.box(0,-11.5,-.025,11.52,10,.056,'#76736d')
                for i in range(-6,6):
                    for j in range(12):g.box(.958*(i+.5),-7.02-j*.826,.009,.948,.814,.011,'#b7b3ac' if j%6 else '#98928d')
                if no!=2:
                    for k in range(10):g.box(-1.83+.037*k,-11.8,.024,.022,8.41,.014,'#88847e')
                else:
                    for k in range(13):g.box((k-6)*.861,-11.1,.019,.011,6.89,.007,'#585550')
                    for k in range(8):g.box(0,-8.16-.87*k,.02,11.39,.013,.009,'#585550')
                if no==1:
                    for k in range(11):
                        with g.at(5.7,k*.88-7,.011,2.67):life.bike(g,k)
                    g.box(9,2,2.77,2.6,7,.176,GRAPH)
                    g.box(9.83,2,1.36,.17,7,2.76,GLASS)
                    for yy in (-1,2,5):g.box(9.7,yy,1.36,.11,.12,2.78,GRAPH)
