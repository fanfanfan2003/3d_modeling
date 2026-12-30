"""Fictional adult residents in two distinct wardrobe sets. Colours in sRGB."""
CAST = {
    'lin': dict(label='林 · 铺前慢行', seed=7101, sex='male', height=1.768, age=.265,
                muscle=.24, weight=.053, skin='#b87f60', iris='#49301f',
                hair='part', hairtone='#241d18', brow=1.18, beard=.72,
                shape={'head/head-rectangular':.225, 'expression/units/asian/eye-left-opened-up':.391,
                       'expression/units/asian/eye-right-opened-up':.36,
                       'eyes/*-eye-height2-incr':(.157,.163), 'mouth/mouth-lowerlip-volume-decr':.317,
                       'mouth/mouth-scale-vert-decr':.105, 'mouth/mouth-laugh-lines-in':.18,
                       'expression/units/asian/mouth-compression':.32,
                       'chin/chin-prominent-incr':.159, 'nose/nose-curve-convex':.074, 'chin/chin-bones-incr':.164,
                       'chin/chin-width-incr':.11, 'nose/nose-scale-depth-incr':.284, 'nose/nose-hump-incr':.096,
                       'nose/nose-nostrils-width-decr':.086, 'mouth/mouth-angles-up':.224,
                       'mouth/mouth-scale-horiz-incr':.084, 'forehead/forehead-temple-decr':.048,
                       'cheek/*-cheek-bones-incr':(.093,.148), 'eyes/*-eye-scale-incr':(.023,.045),
                       'eyes/*-eye-eyefold-up':(.111,.094), 'eyebrows/eyebrows-angle-down':.131,
                       'ears/*-ear-lobe-incr':(.026,.082)},
                look=(4, .35, -2.26), stride=16, bend=5.7, curl=.38, style='crew',
                top='#32545a', bottom='#444b56', shoe='#eee7d7', accent='#ac5827'),
    'ning': dict(label='宁 · 逛书房', seed=9923, sex='female', height=1.625, age=.084,
                 muscle=.043, weight=-.106, skin='#cf9271', iris='#3d251b',
                 hair='tail', hairtone='#291c17', brow=.69, beard=0,
                 shape={'head/head-oval':.177, 'expression/units/asian/mouth-compression':.204,
                        'expression/units/asian/eye-left-opened-up':.247,
                        'expression/units/asian/eye-right-opened-up':.264, 'nose/nose-curve-convex':.07,
                        'mouth/mouth-scale-vert-decr':.127, 'chin/chin-width-decr':.16,
                        'mouth/mouth-cupidsbow-incr':.132, 'mouth/mouth-angles-up':.226,
                        'nose/nose-nostrils-width-decr':.108, 'nose/nose-scale-depth-incr':.121,
                        'eyes/*-eye-scale-incr':(.081,.11), 'eyes/*-eye-height2-incr':(.082,.074),
                        'eyebrows/eyebrows-angle-up':.127, 'cheek/*-cheek-volume-incr':(.128,.164)},
                 look=(11, -1.6, 2.4), stride=-13.9, bend=7.5, curl=.39, style='stripe',
                 top='#e7dcc4', bottom='#526482', shoe='#e5dfd2', accent='#6f3520'),
}


def adult(label,seed,sex,height,age,muscle,weight,skin,eyes,hair,color,brow,beard,look,stride,bend,curl,
          outfit,top,bottom,shoe,accent,shape,**kw):
    return dict(label=label,seed=seed,sex=sex,height=height,age=age,muscle=muscle,weight=weight,
                skin=skin,iris=eyes,hair=hair,hairtone=color,brow=brow,beard=beard,look=look,
                stride=stride,bend=bend,curl=curl,style=outfit,top=top,bottom=bottom,shoe=shoe,
                accent=accent,shape=shape,**kw)


def traits(head,eye,mouth,width,nose,temple,age=0):
    """Use measured changes on both halves separately. No two faces share a preset."""
    return {'head/head-'+head:.271,'expression/units/asian/mouth-compression':.28,
            'expression/units/asian/eye-left-opened-up':eye,
            'expression/units/asian/eye-right-opened-up':eye*.897,
            'head/head-age-incr':age*.168,'eyes/*-eye-height2-incr':(.114,.091),
            'eyes/*-eye-bag-incr':(age*.291,age*.267),
            'eyes/*-eye-corner2-up':(.077,.101),
            'eyes/*-eye-epicanthus-in':(.127,.196),
            'mouth/mouth-laugh-lines-in':.111+.219*age,
            'mouth/mouth-scale-vert-decr':.099,
            'mouth/mouth-angles-up':mouth,
            'nose/nose-nostrils-width-decr':.188,
            'nose/nose-scale-depth-incr':nose,
            'nose/nose-hump-incr':age*.136,
            'chin/chin-width-'+('incr' if width>=0 else 'decr'):abs(width),
            'forehead/forehead-temple-decr':temple,
            'ears/*-ear-lobe-incr':(.06+age*.118,.064+age*.144)}


CAST.update({
    'hao':adult('皓 · 冬日路口',17391,'male',1.738,.552,.263,.079,'#b48165','#3b2a21','crew','#27221d',
                1.13,.791,(5.2,2.4,1.5),14.,7.8,.51,'zip','#303c43','#3e4345','#64473c','#b97841',
                traits('square',.26,.086,.135,.335,.069,.56),winter=True,glasses=True,watch=True),
    'li':adult('梨 · 白色开衫',85053,'female',1.628,.238,-.066,-.21,'#c98766','#4e3428','bun','#32211a',
               .797,0.,(-6.7,1.9,-2.36),-13.6,6.9,.322,'coat','#f0e4d3','#232931','#bb9474','#70402e',
               traits('diamond',.356,.214,-.193,.174,.063,.224),winter=True,scarf=True,earrings=True),
    'jiang':adult('江 · 深灰针织',24860,'male',1.689,.79,.056,.161,'#ab7455','#433329','crew','#534a41',
                  .981,.274,(-16.,1.56,-.423),-9.71,8.72,.54,'ribbed','#5d554a','#32353d','#413431','#b48c54',
                  traits('rectangular',.347,.19,.15,.215,.23,.75),winter=True,scarf=True),
    'qin':adult('芹 · 酒红外套',70388,'female',1.581,.571,.04,.161,'#bf7e60','#402b1b','tail','#2b1a15',
                .711,0.,(18.,-.412,-1.626),10.18,7.32,.51,'zip','#792632','#383639','#302926','#e4bd8e',
                traits('round',.301,.333,-.08,.196,.113,.63),winter=True,glasses=True,earrings=True),
    'wu':adult('梧 · 林荫慢行',6172,'male',1.811,.347,.562,-.041,'#ab6c4e','#34251c','crew','#1b1511',
               1.12,.977,(-11.,-1.97,2.43),17.25,7.4,.31,'polo','#803e2f','#837159','#432e29','#e4c890',
               traits('invertedtriangular',.246,.128,.2,.309,.053,.31),glasses=True,watch=True),
    'yu':adult('予 · 看橱窗',71232,'female',1.691,.159,.09,.021,'#c78565','#412822','bun','#482922',
               .74,0.,(19.,-7.21,-2.91),2.8,3.72,.41,'crew','#e8e0cc','#6c6158','#e0cdad','#8f4d36',
               traits('oval',.412,.249,-.182,.177,.184,.14),earrings=True),
    'fei':adult('霏 · 浅蓝针织',51999,'female',1.573,.636,-.14,.142,'#b77a62','#402312','tail','#281d19',
                .77,0.,(-7.1,4.45,.38),11.39,8.55,.392,'stripe','#7a969b','#323d50','#323235','#1a3e56',
                traits('round',.34,.179,-.121,.124,.08,.722),long=True,earrings=True,glasses=True),
    'qi':adult('其 · 夏日散步',16024,'male',1.726,.117,.284,-.182,'#be8264','#312012','part','#271b13',
               1.02,.31,(22.,2.91,1.11),-15.93,7.61,.44,'crew','#cdc6b6','#49556b','#d1b791','#5e4136',
               traits('diamond',.356,.32,.09,.189,.117,.192),watch=True),
})


def lookup(key):
    return CAST[key]
