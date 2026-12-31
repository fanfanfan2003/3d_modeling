"""Inspection cameras for the west approach. Metres relative to the well cross.

Only the first view shares the photographic fit. Keep the observer on the
outer paving, passing the pole on its north side, clear of the bronze child.
"""
import json

ORIGIN = (191.,-14.)
TRACK = (
    ((-7.45,0,1.60),(0,0,1.60),24),
    ((-6.35,.26,1.61),(-.36,.045,1.55),24),
    ((-5.33,.76,1.62),(-.92,.186,1.304),24),
    ((-4.36,1.37,1.623),(-.86,.277,1.151),24),
    ((-3.41,1.945,1.625),(-.46,.29,1.067),24),
    ((-2.56,2.34,1.625),(-.3,.19,.921),24),
    ((-1.628,2.493,1.625),(-.11,.1,.706),24),
    ((-.73,2.398,1.626),(-.036,.11,.588),24),
    ((-.14,2.268,1.626),(.052,.178,.412),24),
    ((.48,2.191,1.626),(.13,.256,.39),24),
)
DETAIL = {
    'fudi_spring_lamp':((-3.86,.932,2.327),(-1.235,1.009,3.36),68,1.50),
    'fudi_spring_eaves':((1.43,-.35,1.882),(5.38,.025,3.376),36,1.6),
    'fudi_spring_apron':((-4.62,-2.447,1.324),(-2.72,-.274,.499),34,1.5),
    'fudi_spring_mouth':((-.542,1.877,1.708),(-.02,.86,.18),42,1.5),
}


def station(p):
    return p[0]+ORIGIN[0],p[1]+ORIGIN[1],p[2]


def install(s):
    from look import camera
    paths = json.loads(s.get('paths','{}'))
    paths['fudi_spring_walk'] = [(station(p),station(q),f) for p,q,f in TRACK]
    s['paths'] = json.dumps(paths,ensure_ascii=False)
    for name,(p,q,f,r) in DETAIL.items():
        if name in s.objects:
            raise ValueError('Duplicate camera '+name)
        camera(s.collection,name,station(p),station(q),f,r)
