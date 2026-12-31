"""Isolate the E17 car. Do not regenerate the 2025 traffic from this crop."""
from traffic_flow import E17
from traffic_detail import vehicle


def build(g,year):
    assert year=='2017'
    car=E17['near_wagon']
    g.group('T3 · '+year+' · '+car.label+' · 光顺')
    vehicle(g,car)
