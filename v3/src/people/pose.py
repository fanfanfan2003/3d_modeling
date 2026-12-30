"""Metre-scale walking poses, inverse foot roll and independent finger curls."""
import numpy as np
from .body import rot


def walk(a):
    conf = a.config
    stride = conf['stride']
    yaw, pitch, tilt = conf.get('look', (0, 0, 0))
    female = conf['sex']=='female'
    r = {'root': rot('y', -stride*.217),
         'spine03': rot('y', stride*.267)@rot('x',1.7),
         'spine01': rot('y', stride*.246)@rot('z',-stride*.109),
         'neck01': rot('y', yaw*.33)@rot('x', pitch*.4),
         'head': rot('y', yaw*.67)@rot('x',pitch*.6-2.3)@rot('z',tilt),
         'eye.L':rot('y',yaw*.28), 'eye.R':rot('y',yaw*.28)}
    for sign, suffix in [(1,'.L'),(-1,'.R')]:
        forward = sign*stride
        flex = conf.get('bend',6.) + max(-forward,0)*.42
        # Return the slightly abducted legs to the line of travel.
        hip = -forward-flex*.5
        r['upperleg01'+suffix] = rot('x',hip)@rot('z',-sign*(6.33 if female else 5.77))
        r['lowerleg01'+suffix] = rot('x',flex)
        # A lifting heel keeps a load on the toe at the end of the stride.
        roll = max(-forward,0)*.715 - max(forward,0)*.123
        r['foot'+suffix] = rot('z', sign*(6.33 if female else 5.77))@rot('x',roll-hip-flex)@rot('y', sign*3)
        for j in range(1,6):
            r['toe%d-1%s'%(j,suffix)] = rot('x',-max(0,roll)*.35)
        swing = forward*.787
        elbow = 31-max(-forward,0)*.487 + sign*2.4
        lift = conf.get('hand_lift', {}).get(suffix,0)
        r['upperarm01'+suffix] = rot('x',swing-lift*.22)@rot('z',-sign*(35.27 if female else 34.15))
        z = rot('z',-sign*(35.27 if female else 34.15))
        r['lowerarm01'+suffix] = z.T@rot('x',elbow-lift*.78)@z
        # Relax the hand, leaving room for a coat or a bag at the hip.
        forearm = rot('x',elbow-lift*.78)@z
        r['wrist'+suffix] = forearm.T@rot('z',-sign*3.)@rot('x', 14.5)@forearm
        wrist = forearm@r['wrist'+suffix]
        curl = conf.get('curl', .42)
        for digit in range(1,6):
            # The thumb opposes the fingers, the small finger curls most.
            for segment, amount in enumerate((19,32,16),1):
                if digit == 1:
                    turn = rot('y',sign*6.4)@rot('x',curl*8.5)
                else:
                    splay = (digit-3.32)*5.91 if segment==1 else 0.
                    turn = rot('x',-splay)@rot('z', -sign*amount*(curl+.16)*(.59+digit*.131))
                r[f'finger{digit}-{segment}{suffix}'] = wrist.T@turn@wrist
    a.posture(r)
    return a
