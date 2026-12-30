"""Greenhouse, swept glass, door trim and cabin fixtures for road vehicles."""
from traffic_forms import *

SEAT='leather:#493f38'
SEAMLIGHT='leather:#81786c'
DASH='plastic:#292725'
PAD='fabric:#363633'
BACK='fabric:#77716c'
BELT='fabric:#1e1e21'

class Cabin:
    def __init__(self,c):
        self.c=c
        self.near=c.level>=2
        self.n=16 if self.near else (8 if c.level else 4)
        if c.wagon:
            self.edges=np.array([(-2.089,-1.982),(-1.971,-1.809),(-1.13,-1.127),
                       (-1.077,-1.058),(-.161,-.204),(-.073,-.116),(.769,.293),(.96,.391)])
        elif c.cab:
            self.edges=np.array([(-1.754,-1.137),(-1.377,-.933),(-1.114,-.921),
                       (-1.052,-.889),(-.21,-.222),(-.114,-.13),(.684,.303),(.942,.375)])
        else:
            self.edges=np.array([(-1.821,-1.133),(-1.374,-1.034),(-1.11,-.963),
                       (-1.045,-.894),(-.181,-.218),(-.081,-.129),(.768,.351),(.987,.431)])

    def upper(self,x):
        c=self.c
        return c.roof-.05-.034*(x+.51)**2-.066*np.maximum(0,x-.068)

    def width(self,x,t):
        base=self.c.half(x,self.c.top(x))-.033
        width=.666+(.03 if self.c.wagon else 0.)-.019*(x+.425)**2
        return (1-t)*base+t*width+.023*np.sin(t*pi)

    def flank(self,x,t,s,bias=0):
        z=(1-t)*(self.c.top(x)+.009)+t*self.upper(x)
        z+=.017*np.sin(t*pi)
        return np.stack(np.broadcast_arrays(x,s*(self.width(x,t)+bias),z),axis=-1)

    def doorframes(self,g,s):
        c=self.c
        edges=self.edges
        grid_x=np.unique(np.r_[np.linspace(edges[0,0],edges[-1,0],self.n*2),
                          c.breaks[(c.breaks>edges[0,0])&(c.breaks<edges[-1,0])]])
        side=c.side(s,grid_x,c.top(grid_x))
        rim=self.flank(grid_x,0,s)
        sheet(g,[side,rim],c.paint,reverse=s>0)
        if c.level:
            line(g,rim,.007,DARK if c.cab else CHROME,6)
        for j,(a,b) in enumerate(zip(edges,edges[1:])):
            glass=j%2==1
            if glass:
                vals=[(0,0),(.013,.044),(.03,.015),(.054,.006),(.089,.0),
                      (.37,.0),(.693,.0),(.834,.0),(.875,.009),
                      (.902,.026),(.916,.059),(1.,0)]
                if j==1 and c.cab:vals[5:6]=[(.17,0),(.216,.0),(.37,.0)]
                if not c.level:vals=[(0,0),(.011,.02),(.5,.0),(.919,.03),(1.,0)]
                w=5 if j==1 else 8
                rows=[];left=[];right=[]
                def section(t,frac):
                    return (1-t)*(a[0]+(b[0]-a[0])*frac)+t*(a[1]+(b[1]-a[1])*frac)
                for t,f in vals:
                    coords=section(t,np.linspace(f,1-f,w))
                    if j==1 and c.cab:
                        # The small aft pane is clipped at lower left.
                        coords-=min(.097,t*.444)*max(0,1-t)*np.linspace(1.,0.,w)
                    rows.append(self.flank(coords,t,s))
                    left.append(self.flank(section(t,0)-(.0 if not (j==1 and c.cab)
                        else min(.097,t*.444)*max(0,1-t)),t,s))
                    right.append(self.flank(section(t,1),t,s))
                p=np.array(rows)
                # Separate openings, rather than glass over an opaque side.
                sheet(g,p[1:-1],SMOKE if c.level else 'auto:#333f45',reverse=s>0)
                for u in ([0,1],[-2,-1]):sheet(g,p[u],c.paint,reverse=s>0)
                sheet(g,[left,p[:,0]],c.paint,reverse=s<0)
                sheet(g,[p[:,-1],right],c.paint,reverse=s<0)
                if c.level:
                    q=np.vstack([p[1],p[2:-2,-1],p[-2,::-1],p[-3:1:-1,0]])
                    line(g,q,.009,DARK,7,loop=True)
                    if not c.cab:
                        line(g,q+s*.0042*Y,.0038,CHROME,6,loop=True)
                    if j==3:
                        t=np.linspace(.017,.911,self.n)
                        q=self.flank(section(t,.181),t,s,.002)
                        line(g,q,.011,DARK,7)
                    # Visible light-coloured rubber at the base of the glass.
                    line(g,p[1]+s*.007*Y,.002,AL,5)
            else:
                t=np.linspace(0,1,self.n)
                x=t[:,None]*(np.linspace(a[1],b[1],5))+(1-t[:,None])*np.linspace(a[0],b[0],5)
                if j==0 and c.cab:
                    x-=np.minimum(.097,t[:,None]*.444)*(1-t[:,None])*np.linspace(0,1,5)
                p=self.flank(x,t[:,None],s)
                sheet(g,p,c.paint if j!=4 or c.cab else DARK,reverse=s>0)
                if c.level and j in (2,4):
                    line(g,p[:,2]+s*Y*.001,.0025,DARK,6)
                    line(g,p[:,1]+s*Y*.002,.0028,c.paint,6)
                if c.level and j==6:
                    line(g,p[:,3]+s*Y*.003,.0048,DARK,6)
        if c.level:self.mirror(g,s)

    def mirror(self,g,s):
        c=self.c
        h=.925+c.lift
        g.beam((.694,s*.778,h-.045),(.665,s*.945,h-.032),.029,DARK,12)
        # Tapered body swept from stalk to outer cap.
        r=[]
        for y,dx,dz in [(.868,.031,.024),(.896,.049,.038),(.934,.055,.048),
                        (.995,.052,.05),(1.019,.039,.043),(1.033,.009,.011)]:
            t=np.arange(16)*tau/16
            r.append(np.column_stack([.664+dx*np.cos(t),np.full_like(t,y*s),h+dz*np.sin(t)]))
        sheet(g,r,c.paint,True,reverse=s>0)
        bead(g,[.631,s*.964,h],(.016,.064,.038),CHROME,13)
        if self.near:
            line(g,[(.633,s*.91,h-.034),(.663,s*.99,h-.036),(.674,s*1.023,h-.023)],.0048,DARK)

    def windscreen(self,g,front):
        c=self.c
        x0,x1=self.edges[-1 if front else 0]
        t=np.linspace(0,1,self.n)
        u=np.linspace(-1,1,2*self.n-1)
        side=1 if front else -1
        def point(t,u):
            x=x0+(x1-x0)*t
            roof=self.flank(x,t,1)
            effective=(1-u**2)
            ox=(.026 if front else .021)*np.sin(pi*t)*effective*side
            oz=(.01+.032*t)*effective
            return np.stack(np.broadcast_arrays(x+ox,roof[...,1]*u,roof[...,2]+oz),axis=-1)
        p=point(t[:,None],u)
        sheet(g,p,SMOKE if c.level else 'auto:#3f454b',reverse=not front)
        first=np.column_stack((np.full_like(u,x0),u*c.half(x0,c.top(x0)),c.top(x0)+.019*(1-u**2)))
        sheet(g,[first,p[0]],c.paint,reverse=not front)
        if c.level:
            for q in [p[0],p[-1],p[:,0],p[:,-1]]:
                line(g,q,.009,TRIM,7)
            if front:
                for i in (-1,1):
                    # A pair of wipers with a shared rest line at the cowl.
                    t=np.linspace(.037,.146,9)
                    q=point(t,np.linspace(i*.474,i*.474-.4,9))+.017*X
                    line(g,q,.0058,DARK,7)
                    q=point(np.linspace(.11,.149,15),np.linspace(i*.47-.51,i*.47+.197,15))+.009*X
                    line(g,q,.0068,TRIM,7)
                    g.beam(q[3],q[10],.0065,DARK)
                g.beam((.53,0,c.roof-.116),(.392,0,c.roof-.162),.011,DARK,8)
                rounded(g,[.379,0,c.roof-.159],[.026,.235,.074],.011,DARK,3)
                rounded(g,[.363,0,c.roof-.158],[.007,.223,.068],.003,CHROME,3)
            elif self.near:
                for k in range(8):
                    q=point(.14+.075*k,np.linspace(-.88,.88,11))
                    line(g,q-.003*X,.00086,'metal:#695148',4)

    def roof(self,g):
        c=self.c
        u=np.linspace(-1,1,2*self.n-1)
        x=np.linspace(self.edges[0,1],self.edges[-1,1],self.n*2)[:,None]
        w=self.width(x,1.)
        xx=x+np.zeros_like(u)
        y=w*u
        z=self.upper(x)+.042*(1-u**2)+.009*np.sin(np.pi*(x-x[0])/(x[-1]-x[0]))*(1-u**2)
        p=np.stack([xx,y,z],axis=-1)
        sheet(g,p,c.paint,reverse=True)
        if c.level:
            sheet(g,p-.026*Z,'fabric:#635e55')
            for side in (-1,1):
                line(g,p[:,0 if side<0 else -1],.008,c.paint,7)
                if c.wagon:
                    row=p[:,3 if side<0 else -4]
                    q=row[2:-2].copy()
                    q[:,2]+=.037+.034*np.sin(np.linspace(0,pi,len(q)))
                    line(g,q,.021,AL,8)
                    for j in (0,-1):
                        g.beam(row[2:-2][j],q[j],.028,AL,8)
            if c.wagon or (c.design%3==1 and not c.cab):
                # Tinted roof panel follows the crown.
                pane=p[3:-3,4:-4]+.004*Z
                sheet(g,pane,'auto:#353c40',reverse=True)
                line(g,np.vstack((pane[0],pane[1:,-1],pane[-1,-2::-1],pane[-2:0:-1,0])),
                     .004,TRIM,6,loop=True)
            if not c.cab:
                x0=self.edges[0,1]+.212
                z0=self.upper(x0)+.05
                bead(g,[x0,0,z0],(.093,.037,.031),c.paint,12)
                g.beam([x0,0,z0],[x0-.078,0,z0+.074],.016,c.paint,8)

    def build(self,g):
        for s in (-1,1):self.doorframes(g,s)
        for front in (False,True):self.windscreen(g,front)
        self.roof(g)
        if self.c.level:self.interior(g)

    def interior(self,g):
        c=self.c
        h=c.lift
        near=self.near
        rounded(g,[0,0,.246+h],[2.76,1.447,.098],.041,DARK,3)
        for s in (-1,1):
            rounded(g,[-.056,.729*s,.569+h],[2.478,.071,.556],.029,DASH,3)
            if near:
                rounded(g,[.022,.671*s,.661+h],[.52,.09,.071],.027,SEAT)
                line(g,[(.213,.702*s,.759+h),(.25,.673*s,.746+h),(.335,.679*s,.751+h),
                        (.35,.708*s,.76+h)],.007,CHROME)
                # Shoulder belt on the B pillar, hanging unfastened.
                line(g,[(-.167,.667*s,1.185+h),(-.145,.683*s,.71+h),
                        (-.168,.679*s,.44+h)],.014,BELT,6)
        # Rear bench and individual head restraints.
        rounded(g,[-.884,0,.469+h],[.44,1.32,.122],.052,SEAT,4)
        rounded(g,[-1.076,0,.717+h],[.148,1.321,.448],.064,SEAT)
        for s in (-1,1):
            self.headrest(g,-1.084,s*.412,.957+h)
            y=s*.36
            rounded(g,[.005,y,.449+h],[.465,.463,.146],.069,SEAT)
            tilt=.247
            ax=np.column_stack([[cos(tilt),0,sin(tilt)],Y,[-sin(tilt),0,cos(tilt)]])
            rounded(g,[-.178,y,.706+h],[.146,.461,.55],.064,SEAT,5,ax)
            self.headrest(g,-.253,y,1.043+h)
            if near:
                # Raised bolsters and stitched channels.
                for k in (-1,1):
                    bead(g,[-.12,y+k*.19,.745+h],(.068,.049,.223),SEAT,15,ax)
                    bead(g,[.008,y+k*.197,.496+h],(.21,.039,.061),SEAT,16)
                    line(g,[(-.051,y+k*.116,.571+h),(-.086,y+k*.132,.752+h),
                            (-.146,y+k*.141,.934+h)],.0029,SEAMLIGHT,6)
                    line(g,[(-.125,y+k*.113,.524+h),(.122,y+k*.133,.532+h),
                            (.193,y+k*.146,.522+h)],.0025,SEAMLIGHT,6)
                rounded(g,[-.057,y-s*.218,.544+h],[.032,.023,.044],.007,DARK,3)
                g.box(-.057,y-s*.218,.566+h,.022,.018,.005,RED)
        # Instrument panel, driver on the left, wheel and central tunnel.
        rounded(g,[.623,0,.717+h],[.482,1.421,.225],.082,DASH)
        bead(g,[.531,.343,.832+h],(.156,.198,.097),DASH,n=16)
        rounded(g,[.097,0,.398+h],[.674,.18,.23],.043,DARK)
        p=np.array([.244,.338,.828+h])
        t=unit([-.254,0,.966])
        normal=unit(np.cross(Y,t))
        g.beam(p+[.192,0,-.11],p,.029,TRIM,9)
        ring(g,p,Y,t,.17,.017,TRIM,30 if near else 18,7)
        bead(g,p,(.039,.083,.064),DASH)
        for a in [0.,pi,pi*1.5]:
            g.beam(p,p+(cos(a)*Y+sin(a)*t)*.164,.017,TRIM,7)
        if near:
            ring(g,p+normal*.012,Y,t,.144,.003,AL,24,6)
            # Cluster on the driver-facing edge of the cowl, with raised
            # bezels, index ticks, a pointer and a small centre trip display.
            for j,y in enumerate((.277,.405)):
                o=np.array([.351,y,.849+h])
                lathe(g,o,-X,Y,[(-.041,.057),(-.013,.061),(.003,.06),(.003,.055)],AL,32)
                lathe(g,o,-X,Y,[(-.006,.056),(.001,.056)],DARK,32,True)
                for k in range(29):
                    b=tau*(k/38-.118)
                    t=Y*cos(b)+Z*sin(b)
                    g.beam(o-.002*X+.051*t,o-.002*X+(.043 if k%4 else .04)*t,
                           .00105,'paint:#eee8dc',4)
                g.beam(o-.004*X,o-.004*X+.039*(Y*(.82 if j else -.58)+Z*.52),
                       .0022,'paint:#e44027',5)
                g.beam(o-.005*X,o-.009*X,.0065,SHADOW,8)
            g.box(.345,.339,.812+h,.009,.044,.018,'screen:#cba465')
            g.beam(p+.061*X-.045*Z,p+.081*X+.178*Y+.002*Z,.011,DARK,9)
            g.beam(p+.061*X-.045*Z,p+.081*X-.178*Y+.002*Z,.011,DARK,9)
            rounded(g,p-.033*X,(.022,.081,.056),.01,DASH,4)
            ring(g,p-.046*X,Y,Z,.018,.0021,AL,18,5)
            for s in (-1,1):
                rounded(g,[.377,s*.111,.758+h],[.017,.145,.067],.007,DARK,3)
                for j in range(4):
                    g.box(.365,s*.111,.733+h+j*.014,.011,.123,.005,TRIM)
            rounded(g,[.372,0,.649+h],[.021,.263,.126],.009,'plastic:#172027',3)
            for j in range(8):
                g.box(.354,-.092+.027*j,.582+h,.009,.018,.011,AL)
            for j in range(3):
                g.beam((.364,-.064+j*.064,.516+h),(.339,-.064+j*.064,.516+h),.026,TRIM,11)
            g.beam((.146,0,.487+h),(.108,0,.59+h),.009,AL,8)
            bead(g,[.108,0,.591+h],(.028,.026,.036),TRIM,n=12)
            for j in range(2):
                ring(g,[-.058-.095*j,0,.516+h],X,Y,.039,.004,AL,15,5)

    def headrest(self,g,x,y,z):
        for s in (-1,1):
            g.cyl(x+.016,y+s*.057,z-.036,.006,.161,AL,7)
        rounded(g,[x,y,z+.069],[.123,.246,.146],.052,SEAT,4)
        if self.near:
            for s in (-1,1):
                line(g,[[x+dx,y+s*.095,z+u] for dx,u in
                    [(-.05,.031),(-.043,.123),(0,.14),(.038,.126),(.056,.087),(.051,.016)]],
                    .0023,SEAMLIGHT,5,count=12)
