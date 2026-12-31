"""Partial clock update. Retain the source tile's distinct shop edition."""
from clock_detail import TOWER
from clock_tower import tower


def build(g,year):
    with g.at(*TOWER[:2],0,TOWER[2]):
        tower(g,year)
