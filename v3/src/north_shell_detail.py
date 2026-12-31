"""Rebuild just the three Fudi shells from the same source as a full rebuild."""
from fudi import COURTS, EDGE
from fudi_retail import shell


def build(g,year):
    for r,kind in ((COURTS[3],'court'),(EDGE[0],'outlet'),(EDGE[1],'gold')):
        x,y,w,d,a,*_=r
        with g.at(x,y,0,a):
            with g.at(0,-d/2):
                shell(g,w,d,kind)
