"""Preserve V2 circulation, handrails and planters without imported low-poly people.

Run the same drawing functions in a private namespace so that concurrent builders
keep their own year, tree library and life functions. Four old placements adjacent
to Guangji Spring now coincide with documented foreground objects and are omitted.
"""
from contextlib import contextmanager
from types import FunctionType, SimpleNamespace
import fudi
from mesh import Mesh

OMIT={(203,-19),(201,-18),(198,-9),(200,-8)}


class Placement:
    def __init__(self,g):
        self.g=g
        self.excluded=False
        self.scratch=Mesh()

    def __getattr__(self,name):
        fn=getattr(self.scratch if self.excluded else self.g,name)
        idx={'box':6,'face':1,'text':6,'beam':3}.get(name)
        if idx is None:return fn
        def draw(*args,**kwargs):
            # Preserve the original dimensions, using translucent glass on the
            # curved gallery and clear or smoked glass on the elevated bridges.
            if len(args)>idx:
                tint=args[idx]
                new={fudi.GLASS:'smoked:',fudi.TEAL:'glass:','#89afbb':'glass:',
                     fudi.PAPER:'plaster:',fudi.INK:'metal:',fudi.GOLD:'bronze:',
                     fudi.GLOW:'light:',fudi.BLUE:'paint:',fudi.RED:'paint:'}.get(tint)
                if new:args=args[:idx]+(new+tint,)+args[idx+1:]
            return fn(*args,**kwargs)
        return draw

    def cyl(self,x,y,z,r,h,c,*args,**kwargs):
        # The V2 bamboo planters are written in world coordinates without an at()
        # scope. Their base cylinder also begins the next foliage placement.
        if c=='#736457' and h==.537 and r==.43:
            self.excluded=(x,y) in OMIT
        (self.scratch if self.excluded else self.g).cyl(x,y,z,r,h,c,*args,**kwargs)

    @contextmanager
    def at(self,x,y,z=0,a=0):
        saved=self.excluded
        self.excluded=saved or (x,y) in OMIT
        try:
            with (self.scratch if self.excluded else self.g).at(x,y,z,a):
                yield
        finally:
            self.excluded=saved


def preserve(g,old):
    def skip(*args,**kwargs):
        return None
    ns={**vars(fudi),'OLD':old,
        'trees':SimpleNamespace(tree=skip,bush=fudi.trees.bush),
        'life':SimpleNamespace(person=skip,lamp=fudi.life.lamp,bike=fudi.life.bike)}
    # Rebind functions that read OLD. Their bytecode is unchanged.
    for key in ('landscape','fittings','bend','mall_entry'):
        src=getattr(fudi,key)
        ns[key]=FunctionType(src.__code__,ns,key,src.__defaults__)
    overlay=Placement(g)
    g.group('F3 · 福地内街 · 原有铺装与树池')
    ns['landscape'](overlay,3)
    g.group('F3 · 福地内街 · 原有连廊和街牌')
    ns['fittings'](overlay,3)
