"""Lower body, liners, lamps, step trims, stamped door seams and road wear.
The nominal saloon proportions come from E17. Other bodies are approximations.
"""
from traffic_forms import *
from traffic_wheels import AXLE

class Coach:
    def __init__(self,style,paint,level,design=0):
        self.style=style
        self.cab=style=='cab'
        self.wagon=style in ('suv','estate')
        self.suv=style=='suv'
        self.paint=paint
        self.level=level
        self.design=design
        self.arch=.382 if self.wagon else .337
        self.hub=.321 if self.wagon else .279
        self.span=.863 if self.wagon else .847
        self.lift=.119 if self.suv else (.053 if self.wagon else 0)
        self.back=-2.214
        self.nose=2.118
        self.breaks=np.array([self.back,-2.161,-2.017,-1.627,-1.195,-.86,-.07,.594,.892,
                              1.184,1.39,1.706,1.968,2.083,self.nose])
        self.taper=np.array([.713,.772,.812,.838,.844,.846,.849,.848,.845,.841,.836,
                             .815,.769,.719,.668])+(self.span-.847)
        self.offset=np.array([-.113,-.034,-.011,.001,.005,.002,-.001,-.006,-.016])
        self.upper=np.array([.961,.972,.987,1.011,.897,.874,.859,.842,.871,.856,.832,.789,.753,.711,.681])+self.lift
        if self.cab:
            # Lower edge of the quarterlight sits level with the door glass,
            # below the sweeping back edge of the C pillar.
            self.upper[3:8]=[.978,.868,.859,.845,.836]
            self.upper[11:]=[.755,.694,.643,.627]
        if self.wagon:self.upper[:6]=np.array([.933,.948,.954,.955,.957,.956])+self.lift
        self.gray=SILVER if self.cab else self.paint
        self.base=.174 if not self.wagon else .208
        self.roof=1.383 if self.cab else (1.613 if self.wagon else 1.436)

    def half(self,x,z):
        h=np.asarray(z)-self.lift
        q=np.interp(h,[0,.175,.218,.313,.552,.64,.697,.831,1.055],self.offset)
        return np.interp(x,self.breaks,self.taper)+q

    def top(self,x):
        return np.interp(x,self.breaks,self.upper)

    def side(self,s,x,z,bias=0):
        return np.stack(np.broadcast_arrays(x,s*(self.half(x,z)+bias),z),axis=-1)

    def seam(self,g,s,coords,r=.0035,col=DARK,bias=.002):
        x,z=np.asarray(coords).T
        line(g,self.side(s,x,z+self.lift,bias),r,col,6)

    def lower(self,x):
        d=abs(abs(x)-AXLE)
        return np.where(d<self.arch,self.hub+np.sqrt(np.maximum(self.arch**2-d*d,0)),self.base)

    def surface(self,g,s):
        n=56 if self.level==2 else (25 if self.level else 12)
        edge=AXLE+self.arch*np.cos(np.linspace(0,pi,n))
        edge=np.r_[edge,AXLE+self.arch+.001,AXLE-self.arch-.001]
        x=np.unique(np.r_[self.breaks,edge,-edge,np.linspace(self.back,self.nose,n)])
        low=self.lower(x)
        split=.536-.018*x+self.lift
        crease=.66-.019*x+self.lift
        top=self.top(x)
        def patch(t,c):
            rings=[]
            for z in t:
                z=np.minimum(top,np.maximum(low,z))
                rings.append(self.side(s,x,z))
            return sheet(g,rings,c,reverse=s>0)
        patch([low,np.full_like(x,self.base+.046),.288+self.lift,.416+self.lift,split],self.gray)
        patch([split,crease-.012,crease,crease+.014,top],self.paint)
        lip=self.side(s,x,low)
        sheet(g,[lip,lip-.117*s*Y],SHADOW,reverse=s<0)
        # Cabin sill, transverse styling groove and lower strip.
        if self.level:
            for dz,col,size in [(-.007,self.paint,.0038),(0,self.paint,.0056),(.007,self.paint,.0031)]:
                pts=self.side(s,x,crease+dz,.0035)
                line(g,pts,size,col,6)
            t=np.linspace(-.927,.89,21)
            for dz,col,r in [(.243,SHADOW,.004),(.248,self.gray,.003),(.305,self.gray,.005)]:
                line(g,self.side(s,t,dz+self.lift,.002),r,col,6)
            self.doors(g,s)
        for direction in (-1,1):
            h=self.arch
            a=np.linspace(0,pi,n)
            xx=direction*AXLE+h*np.cos(a)
            zz=self.hub+h*np.sin(a)
            leg=np.r_[self.base,zz,self.base]
            xx=np.r_[xx[0],xx,xx[-1]]
            p=self.side(s,xx,leg,.002)
            # Dark curved inner wall keeps the tyre separate from the paint.
            sheet(g,[p,p-s*Y*.046,p-s*Y*.313],DARK,reverse=s>0)
            u=self.side(s,direction*AXLE+np.cos(a)*(h+.015),self.hub+np.sin(a)*(h+.015),.0087)
            v=self.side(s,direction*AXLE+np.cos(a)*(h+.033),self.hub+np.sin(a)*(h+.033),.0032)
            if self.cab:
                split=.536-.018*xx[1:-1]
                lower=p[1:-1]
                for step in (u,v):
                    a=np.clip((split-lower[:,2])/np.maximum(.0001,step[:,2]-lower[:,2]),0.,1.)
                    part=lower+(step-lower)*a[:,None]
                    sheet(g,[lower,part],self.gray,reverse=s<0)
                    sheet(g,[part,step],self.paint,reverse=s<0)
                    lower=step
            else:sheet(g,[p[1:-1],u,v],self.paint,reverse=s<0)
            if self.level:
                line(g,p,.0045,TRIM,6)
                # Flexing rubber mud flap aft of each arch.
                q=direction*AXLE-h-.009
                rounded(g,[q,s*.74,.173],[.024,.175,.138],.008,TRIM,3)
        if self.level==2:self.dirt(g,s)

    def doors(self,g,s):
        # The aft door edge curves over the rear arch.
        rear=[(-.891,.248),(-.891,.296),(-.911,.449),(-.94,.524),(-.998,.587),
              (-1.058,.636),(-1.059,.709),(-1.04,.878)]
        middle=[(-.152,.246),(-.151,.306),(-.159,.497),(-.17,.676),(-.163,.882)]
        front=[(.813,.249),(.841,.399),(.844,.539),(.841,.733),(.828,.881)]
        for pts in [rear,middle,front]:
            self.seam(g,s,pts,.0044,DARK,.003)
            self.seam(g,s,[(x+.006,z) for x,z in pts],.002,self.paint,.003)
        # Fuel door, visible on the wheel side in E17.
        if s<0:
            q=loop2((.176,.122),.024,5)+[-1.492,.786]
            q[:,0]+=.171*(q[:,1]-.786)
            self.seam(g,s,np.vstack((q,q[:1])),.0039,SHADOW)
        for x,z in [(-.898,.794),(.005,.769)]:
            z+=self.lift
            center=self.side(s,x,z,.002)
            bead(g,center,(.065,.013,.033),SHADOW,n=16)
            color=DARK if self.cab else (CHROME if self.design%2 else self.paint)
            pts=[]
            for t,bias in [(-.11,.002),(-.101,.021),(-.073,.036),(.059,.038),
                           (.085,.033),(.101,.017),(.105,.001)]:
                pts.append(self.side(s,x+t,z+.012*t,bias))
            line(g,pts,.014,color,9)
            bead(g,self.side(s,x+.081,z,.024),(.034,.016,.015),color,n=12)
            bead(g,self.side(s,x+.082,z,.039),(.006,.002,.005),AL,n=8)
        c=self.side(s,.956,.707+self.lift,.009)
        bead(g,c,(.041,.008,.017),AL,n=12)
        bead(g,c+s*Y*.004,(.034,.009,.014),'auto:#d8c18e',n=12)

    def dirt(self,g,s):
        rng=np.random.default_rng(473+47*s)
        # Layered grit thrown up by tyres, focused on the grey valance.
        for j in range(475 if self.cab else 119):
            x=rng.uniform(-2.18,2.098)
            z=self.base+rng.beta(1.43,5)*.462
            if z<self.lower(x)+.017 or z>self.top(x)-.014:continue
            w=rng.uniform(.001,.008)
            h=rng.uniform(.001,.006)
            c=rng.choice([DUST,'metal:#9b8b75','metal:#6b6256','metal:#a29580'])
            q=[(x-1.5*w,z+h),(x+w,z+.69*h),(x+2*w,z-.53*h),(x-w,z-h)]
            a=np.array(q)
            g.face(self.side(s,a[:,0],a[:,1],.0016),str(c))
        if self.cab:
            for j in range(104):
                t=rng.uniform(.06,pi-.06)
                e=rng.uniform(.004,.027)
                x=-AXLE+cos(t)*(self.arch+e)
                z=self.hub+sin(t)*(self.arch+e)
                a=self.side(s,x,z,.009)
                bead(g,a,(.0038,.0017,.0031),DUST,7)
            for j in range(17):
                x=rng.uniform(-2.211,-1.991)
                z=rng.uniform(.29,.531)
                self.seam(g,s,[(x,z),(x+.021,z-.009),(x+.039,z-.011)],.0017,DUST,.0016)

    def deck(self,g):
        n=21 if self.level else 7
        for front in (False,True):
            x=np.linspace(.833,self.nose,n) if front else np.linspace(self.back,-1.317,n)
            t=np.linspace(-1,1,n)
            h=self.top(x)
            w=self.half(x,h)
            xx=np.broadcast_to(x[:,None],(n,n))
            y=w[:,None]*t
            z=h[:,None]+(.044 if front else .027)*(1-t**2)
            z+=.004*np.cos(np.pi*t*2.3)*(1-t**2)
            if front:
                z+=.011*np.exp(-((abs(t)-.74)/.102)**2)*(1-t**2)
            p=np.stack((xx,y,z),axis=-1)
            sheet(g,p,self.paint,reverse=True)
            if self.level:
                for k in (1,-2):
                    line(g,p[:,k]+.002*Z,.0033,SHADOW,6)
                line(g,p[-2 if front else 1]+.001*Z,.0036,SHADOW,6)
        # Lower belly and rockers do not span the real wheel openings.
        rounded(g,[0,0,.183],[4.175,1.093,.063],.017,SHADOW,3)
        rounded(g,[0,0,.22],[1.828,1.594,.048],.013,TRIM,3)
        for s in (-1,1):
            rounded(g,[1.91*s,0,.228],[.428,1.381,.089],.027,SHADOW,3)

    def end(self,g,front):
        d=1 if front else -1
        x0=self.nose if front else self.back
        n=25 if self.level else 11
        t=np.linspace(-1,1,n)
        top=self.top(x0)
        def row(z,r):
            y=self.half(x0,z)*t
            x=x0+d*r*(1-abs(t)**4)
            h=z+(.044 if front else .027)*(1-t*t)*(z-self.base)/(top-self.base)
            return np.column_stack((x,y,h))
        lower=[row(*v) for v in [(self.base,.04),(.225,.071),(.292,.078),
                                  (.381,.086),(.502+self.lift,.082),(.536-.018*x0+self.lift,.064)]]
        upper=[lower[-1],row(.614+self.lift,.055),row(top-.029,.041),row(top,.024)]
        sheet(g,lower,self.gray,reverse=d<0)
        sheet(g,upper,self.paint,reverse=d<0)
        if self.level:
            line(g,lower[2],.009,TRIM,7)
            line(g,lower[-1],.0047,SHADOW,6)
            line(g,upper[-1],.0036,self.paint,6)
        if front:
            rounded(g,[x0+.062,0,.584+self.lift],[.041,.829,.159],.02,DARK,3)
            rounded(g,[x0+.086,0,.315],[.038,1.033,.103],.011,SHADOW,3)
            for j in range(4 if self.level else 1):
                g.box(x0+.086,0,.539+self.lift+.042*j,.012,.821,.006,AL if j==3 else TRIM)
                g.box(x0+.107,0,.282+.021*j,.007,.936,.005,TRIM)
            if self.level:
                for j in range(13):g.box(x0+.087,(j-6)*.055,.604+self.lift,.009,.006,.156,SHADOW)
                # Small unbranded enamel centre disc.
                g.beam((x0+.09,0,.61+self.lift),(x0+.107,0,.61+self.lift),.06,AL,24)
                g.beam((x0+.108,0,.61+self.lift),(x0+.111,0,.61+self.lift),.047,SHADOW,24)
        else:
            if self.level:
                line(g,upper[-1]+Z*.006,.007,self.paint)
                g.box(x0-.066,0,.701+self.lift,.021,.799,.026,CHROME)
                g.beam((x0-.062,0,.833+self.lift),(x0-.078,0,.833+self.lift),.039,AL,16)
                g.beam((x0-.079,0,.833+self.lift),(x0-.081,0,.833+self.lift),.029,SHADOW,16)
                lathe(g,np.array([x0,-.433,.185]),-X,Y,[(-.081,.036),(.05,.036),(.05,.028),(-.018,.028)],DISC,14)
        if self.level:
            # Only a neutral plate pattern is modelled. Private registrations
            # of passing vehicles are not part of the reconstruction.
            with g.at(x0+d*.104,0,(.422 if front else .587)+self.lift,d*pi/2):
                rounded(g,[0,0,0],[.476,.024,.157],.009,SHADOW,3)
                rounded(g,[0,-.014,0],[.447,.009,.137],.004,BLUE,3)
                for k in range(7):
                    x=(k-3)*.055
                    g.box(x,-.02,.002,.022,.002,.067,'paint:#afb9c1')
                    g.box(x,-.021,.004,.014,.002,.025,BLUE)
                for i in (-.177,.177):bead(g,[i,-.022,.06],.005,AL,7)
        for s in (-1,1):
            self.lamp(g,d,s,x0)

    def lamp(self,g,d,s,x0):
        front=d>0
        z=((.581 if self.cab else .617) if front else .803)+self.lift
        turn=.041 if front else .065
        length=.352 if front else .303
        pos=np.array([x0+d*.018,.573*s,z])
        u=unit(np.array([-.18*d,s,0.]))
        v=unit(np.array([-.148*d,0.,1.]))
        normal=d*X+s*.21*Y
        def border(p,extra=0.):
            q=loop2((length*p,(.156 if front else .161)*p),turn*p,4)
            angle=q[:,0]**2*1.37
            return pos+q[:,0,None]*u+q[:,1,None]*v+(extra-angle[:,None])*normal
        edge=border(1.08,.006)
        low=border(1.04,.009)
        mid=border(1.,.014)
        lens=border(.91,.018)
        sheet(g,[edge,low],DARK,True)
        sheet(g,[low,mid],CHROME if front else RED,True)
        sheet(g,[mid,lens],AL if front else RED,True)
        g.face(lens.tolist(),CLEAR if front and self.level else (AL if front else RED))
        if self.level:
            if front:
                for i in (-.082,.027):
                    pt=pos+u*i
                    bead(g,pt,(.024,.054,.052),CHROME,13)
                    bead(g,pt+X*.023,(.008,.018,.017),'auto:#e5ded2',12)
                q=pos+u*.124
                bead(g,q,(.018,.029,.045),'auto:#e2b262',12)
                if self.cab:
                    # Wrap the lens onto the narrow face of the wing in E17.
                    q=np.array([[1.981,.513],[1.982,.57],[1.995,.615],[2.03,.647],
                                [2.066,.647],[2.101,.621],[2.119,.599],[2.113,.518]])
                    p=self.side(s,q[:,0],q[:,1],.005)
                    a=self.side(s,2.059,.58,.018)
                    for r0,r1,k,col in [(1.,.951,.0,DARK),(.951,.908,.003,AL),
                                        (.908,.201,.004,'auto:#d7d5c9')]:
                        sheet(g,[a+r0*(p-a)+k*s*Y,a+r1*(p-a)+(k+.001)*s*Y],col,True)
                    g.face((a+.201*(p-a)+s*.005*Y).tolist(),AL)
                    for j in range(9):
                        x=2.011+.01*j
                        line(g,self.side(s,x,np.linspace(.531,.601,4),.02),.0012,AL,5)
                q=np.array([x0+.013,s*.598,.303])
                bead(g,q,(.028,.081,.059),DARK)
                bead(g,q+.024*X,(.014,.046,.032),AL)
            else:
                # The wraparound side lens extends into the rear quarter.
                q=self.side(s,-2.104,.805+self.lift,.017)
                ring2=loop2((.193,.189),.027,4)+[-2.09,.805+self.lift]
                ring2[:,0]+=.183*(ring2[:,1]-.805-self.lift)
                pp=self.side(s,ring2[:,0],ring2[:,1],.008)
                sheet(g,[pp,q+(pp-q)*.86+.005*s*Y],RED,True)
                g.face((q+(pp-q)*.86+.005*s*Y).tolist(),'auto:#882022')
                for j in (-.041,.027):
                    line(g,[pos+u*u0+v*j+normal*.019 for u0 in (-.113,.12)],.006,'auto:#ed8271',6)
                bead(g,[x0-.021,.591*s,.312],(.013,.096,.019),RED,11)

    def shell(self,g):
        for s in (-1,1):self.surface(g,s)
        self.deck(g)
        self.end(g,False)
        self.end(g,True)
