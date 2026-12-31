"""Select complete named groups from the spring build for partial MCP updates."""
from fudi import SPRING
from fudi_spring import arcade,apron,marker
from fudi_backdrop import backdrop


def build(g,year):
    with g.at(*SPRING):
        apron(g)
        marker(g)
        arcade(g)
        backdrop(g,year=='2017')

    if year=='2017':
        # Exact stored name in the released Blender 4.x library (63-byte limit).
        key='F3 · 古泉 · 2016 照片所见绿墙与灯笼 · 延续推演'
        g.groups[key[:-1]]=g.groups.pop(key)
