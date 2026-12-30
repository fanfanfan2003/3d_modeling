"""Build only fully dressed pedestrians. Input paths via JIANGYIN_PEOPLE."""
import sys
import numpy as np
from .cast import lookup
from .body import Adult
from .pose import walk
from .pieces import Pieces
from .tailor import dress
from .shoes import footwear
from .face import face
from .hair import hair
from .accessories import wear


def make(key):
    conf = lookup(key)
    a = walk(Adult(conf))
    model = Pieces(a)
    visible = dress(model)
    footwear(model)
    face(model, visible)
    hair(model)
    wear(model)
    eye = (a.joint('eye.L')+a.joint('eye.R'))/2
    hand = a.joint('finger3-1.R')
    ankle = a.joint('foot.L')
    model.cameras = {
        'portrait': (eye+(.292,.052,.77),eye+[0,-.012,0],62,1.22,True,6.3),
        'profile': (eye+(-.58,.083,.54),eye+[0,-.015,0],55,1.27,True,7.1),
        'hand': (hand+(-.366,-.016,.196),hand+[0,.007,0],51,.974,True,9.),
        'shoe': (ankle+(.41,.11,.368),ankle+[0,-.007,.068],46,1.465,True,10.),
        'walk': ([-1.55,1.23,3.12],[0,conf['height']*.50,0],48,.693,True,6.3),
        'back': ([1.56,1.22,-3.174],[0,conf['height']*.50,0],47,.693),
    }
    model.save('work/v3/people/'+key+'.npz')


if __name__=='__main__':
    for name in sys.argv[1:]:
        make(name)
