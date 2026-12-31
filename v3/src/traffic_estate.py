"""Rear-quarter profile and roof trim on the E17 foreground white car.

The near side is observed. The interior, far side and privacy tint are
estimates. Preserve the fleet transform and the road-contact patch.
"""
from math import pi
import numpy as np
from traffic_cabin import Cabin
from traffic_forms import (Y,Z,DARK,TRIM,CHROME,AL,SHADOW,
                           sheet,line,bead)


class RearQuarter(Cabin):
    def __init__(self,c):
        super().__init__(c)
        assert c.style=='estate' and c.design==3
        self.near=True
        self.n=24
        # Swept sill and a raked rear light. Unscaled vehicle x, in metres.
        c.upper[:9]=[1.039,1.054,1.137,1.166,1.03,.961,.803,.795,.869]
        self.edges=np.array([[-2.161,-1.576],[-1.681,-1.456],[-1.36,-1.226],
                             [-1.308,-1.173],[-.438,-.592],[-.321,-.467],
                             [.692,.104],[.967,.204]])

    def upper(self,x):
        return self.c.roof-.053-.051*(x+.695)**2-.084*np.maximum(0.,x+.071)

    def width(self,x,t):
        b=self.c.half(x,self.c.top(x))-.032
        w=.743-.022*(x+.53)**2
        return (1-t)*b+t*w+.013*np.sin(pi*t)

    def doorframes(self,g,s):
        c=self.c
        grid=np.linspace(self.edges[0,0],self.edges[-1,0],52)
        grid=np.unique(np.r_[grid,c.breaks[(c.breaks>grid[0])&(c.breaks<grid[-1])]])
        body=c.side(s,grid,c.top(grid))
        sill=self.flank(grid,0.,s)
        sheet(g,[body,sill],c.paint,reverse=s>0)
        line(g,sill,.009,CHROME,8)
        ts=np.array([0.,.021,.035,.068,.106,.141,.19,.241,.295,.354,.416,.465,.54,
                     .61,.67,.717,.769,.813,.85,.881,.902,.922,.936,.952,1.])
        u=np.linspace(0.,1.,12)
        pos=self.edges[:,0,None]*(1-ts)+self.edges[:,1,None]*ts
        # A continuous D-pillar radius. The rear glass has its widest
        # extension at about one third of the opening height.
        pos[1]=np.interp(ts,[0,.021,.068,.141,.241,.354,.465,.61,.77,.85,.92,.952,1],
                            [-1.512,-1.521,-1.576,-1.63,-1.674,-1.691,-1.686,
                             -1.653,-1.581,-1.527,-1.425,-1.373,-1.31])
        pos[5]+=.036*np.power(ts,2.)
        pos[6]-=.113*np.maximum(0.,ts-.625)**2
        for j,(left,right) in enumerate(zip(pos,pos[1:])):
            if j%2==0:
                pts=self.flank(left[:,None]+(right-left)[:,None]*u,ts[:,None],s)
                sheet(g,pts,DARK if j in (2,4) else c.paint,reverse=s>0)
                if j in (2,4):
                    line(g,pts[:,6]+s*.001*Y,.0031,TRIM,6)
                    line(g,pts[:,0]+s*.002*Y,.005,SHADOW,6)
                if j==6:
                    line(g,pts[:,2]+s*.003*Y,.0091,TRIM,7)
                continue
            gap=np.interp(ts,[0,.021,.035,.068,.106,.85,.922,.936,.952,1.],
                          [.028,.022,.012,.005,.003,.003,.006,.013,.024,.036])
            a=left+(gap if j!=1 else gap*.223)
            b=right-gap
            coords=a[:,None]+(b-a)[:,None]*u
            pts=self.flank(coords,ts[:,None],s)
            pane='estate_glass:#32332a' if j in (1,3) else 'estate_glass:#44453f'
            sheet(g,pts[1:-1],pane,reverse=s>0)
            # Return the edge strips into the painted shell without a
            # second pane hidden under the opaque surrounds.
            for side in [pts[:2],pts[-2:]]:sheet(g,side,c.paint,reverse=s>0)
            sheet(g,np.stack((self.flank(left,ts,s),pts[:,0]),axis=1),DARK,reverse=s>0)
            sheet(g,np.stack((pts[:,-1],self.flank(right,ts,s)),axis=1),DARK,reverse=s>0)
            gasket=np.vstack((pts[1],pts[2:-2,-1],pts[-2,::-1],pts[-3:1:-1,0]))
            line(g,gasket,.012,TRIM,8,loop=True)
            line(g,gasket+s*.009*Y,.0047,CHROME,7,loop=True)
            if j==3:
                t=ts[1:-1]
                q=a[1:-1]+(.379-.217*t)*(b-a)[1:-1]
                line(g,self.flank(q,t,s,.0024),.014,TRIM,8)
        g.beam((.581,s*.782,.898),(.538,s*.934,1.013),.046,SHADOW,12)
        bead(g,[.542,s*.964,1.061],(.089,.108,.107),c.paint,20)
        bead(g,[.498,s*.969,1.071],(.064,.093,.086),TRIM,18)
        bead(g,[.485,s*.97,1.072],(.061,.087,.078),CHROME,18)

    def roof(self,g):
        c=self.c
        u=np.linspace(-1,1,47)
        x=np.linspace(self.edges[0,1],self.edges[-1,1],49)[:,None]
        w=self.width(x,1.)
        camber=.042+.033*np.sin(pi*(x-x[0])/(x[-1]-x[0]))
        p=np.stack([x+u*0,w*u,self.upper(x)+camber*(1-u*u)],axis=-1)
        sheet(g,p,c.paint,reverse=True)
        sheet(g,p-.022*Z,'fabric:#58534c')
        pane=p[12:40,8:39]+.007*Z
        sheet(g,pane,'auto:#2b3034',reverse=True)
        outline=np.vstack((pane[0],pane[1:,-1],pane[-1,-2::-1],pane[-2:0:-1,0]))
        line(g,outline,.006,TRIM,7,loop=True)
        # Tapered spoiler bonded to the hatch at the upper edge.
        blade=[]
        for i in range(4):
            q=p[0].copy()
            q[:,0]-=(.231+.026*(1-u*u))*i/3
            q[:,2]+=.044*np.sin(i*.918)+.015*i
            blade.append(q)
        sheet(g,blade,c.paint,reverse=False)
        sheet(g,[a-.021*Z for a in blade],SHADOW,reverse=True)
        sheet(g,[blade[-1],blade[-1]-.021*Z],c.paint)
        for s in (1,-1):
            i=0 if s==-1 else -1
            cap=np.stack([a[i] for a in blade])
            sheet(g,[cap,cap-.021*Z],c.paint,reverse=s>0)
            line(g,p[:,i],.014,c.paint,8)
            rail=p[3:-4,5 if s==-1 else -6]
            q=rail.copy()
            q[:,2]+=.025+.061*np.sin(np.linspace(0.,pi,len(q)))**.48
            line(g,q,.027,AL,10)
            for j in (0,-1):
                g.beam(rail[j]-.004*Z,q[j],.032,SHADOW,10)
            line(g,q+.009*Z+s*.022*Y,.0048,CHROME,6)
