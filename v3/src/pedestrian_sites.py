"""Generate a dated, reproducible crowd layout from the street stationing."""
import json
from math import radians,pi,sin,cos
from pathlib import Path
from mall_layout import LEVEL,xy


def district(year):
    modern=year=='2025'
    people=[]
    def add(role,x,y,z,theta,zone):
        people.append(dict(person=role,position=[round(v,5) for v in (x,y,z)],
                           yaw=round(theta,6),location=zone))
    def street(d,t,heading,actor):
        x,y,a=xy(d,t)
        add(actor,x,y,LEVEL,a+pi/2+radians(heading),'人民路')
    if modern:
        for entry in [
            (141.14,6.135,197,'ning'),(142.25,-2.194,3.1,'lin'),
            (158.11,3.984,178,'wu'),(155.81,15.966,88,'yu'),
            (165.755,0.962,6,'fei'),(151.218,-6.721,-29,'qi'),
            (192.833,4.892,159,'lin'),(176.312,10.971,184,'ning'),
            (222.467,2.883,4,'wu'),(199.213,13.054,71,'yu'),
            (218.756,-4.34,171,'qi'),(186.554,-2.745,138,'fei'),
            (299.21,-3.28,185,'lin'),(294.414,2.169,158,'wu'),
            (275.892,4.998,209,'ning'),(312.911,11.62,264,'fei'),
            (358.97,2.235,9,'qi'),(362.24,-5.745,0,'wu'),
            (354.94,12.575,131,'yu'),(96.255,3.809,189,'fei'),
            (67.18,-1.459,11,'ning'),(55.45,2.533,201,'lin'),
            (27.851,2.936,212,'qi'),(51.629,-5.883,21,'wu'),
            (37.872,-3.965,86,'yu')]:
            street(*entry)
    else:
        for entry in [(142.669,7.581,188,'hao'),(146.421,-3.512,24,'li'),
                      (164.591,2.846,13,'jiang'),(173.884,1.168,77,'qin'),
                      (203.44,-5.591,168,'li'),(229.623,3.21,7,'hao'),
                      (247.268,-2.277,117,'qin'),(261.781,8.733,76,'jiang'),
                      (281.167,2.31,190,'li'),(327.784,1.11,179,'hao'),
                      (362.722,6.418,29,'jiang'),(367.479,-3.628,128,'qin'),
                      (90.332,5.39,193,'hao'),(88.271,1.855,167,'li'),
                      (46.613,4.226,7,'jiang'),(28.813,-6.761,170,'hao'),
                      (13.66,1.34,188,'li'),(14.61,-2.991,127,'qin')]:
            street(*entry)
    for j,site in enumerate([(201.7,-12.39,.010,.24),(205.6,-18.68,.010,4.481),
                             (207.2,-17.87,.026,4.90),(209.9,-16.88,.026,1.482),
                             (211.36,-17.43,.026,1.465),(213.87,-17.17,.026,4.114)]):
        cast = ['yu','ning','lin','qi','wu','fei'] if modern else ['li','qin','hao','jiang','li','qin']
        add(cast[j],*site,'广济古泉后街')
    if not modern:
        # Approximate winter queue and passers-by, on different pavement levels.
        for role,x,y,yaw in [('jiang',8.910,4.392,1.048),('hao',10.288,3.532,-1.723),
                             ('qin',11.701,2.783,2.910),('li',10.232,1.602,2.411)]:
            add(role,x,y,.030,yaw,'西口北沿')
        for role,x,y,yaw in [('jiang',3.771,-26.823,3.772),('li',4.624,-28.342,1.751),
                             ('hao',4.116,-29.547,-1.479),('qin',12.453,-24.552,1.771)]:
            add(role,x,y,.0297,yaw,'西口南沿')
    return people


if __name__=='__main__':
    for year in ('2017','2025'):
        dest=Path('v3/data')/('people-'+year+'.json')
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(json.dumps(district(year),ensure_ascii=False,indent=1)+'\n',encoding='utf-8',newline='\n')
