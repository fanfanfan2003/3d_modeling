"""Generate three editable vector design sheets from the ENU and part dimensions."""
from pathlib import Path
import sys
from math import pi,sin,cos,hypot
from html import escape
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
for p in ('src','v2/src','v3/src'):sys.path.insert(0,str(ROOT/p))
from clock_detail import BOW,TOWER,MALL,PATHS,local,CAMERAS
from clock_bow import PLAN,HALF
from clock_people import axis

BG='#faf9f5'
PAPER='#ffffff'
INK='#243842'
SAGE='#405e63'
TEAL='#167d76'
SOFT='#d9edeb'
RUST='#ae5436'
CLAY='#f8e7df'
GOLD='#b18b45'
MIST='#d9e0e3'
WINDOW='#597580'
PALE='#edf0f2'
WARM='#e1dacb'

class Page:
    def __init__(self,number,title,subtitle):
        self.o=[f'''<svg xmlns="http://www.w3.org/2000/svg" width="1680" height="1188" viewBox="0 0 1680 1188">
<title>{escape(title)}</title>
<rect width="1680" height="1188" fill="{BG}"/>
<g font-family="Noto Sans CJK SC, sans-serif" fill="{INK}" stroke-linejoin="round" stroke-linecap="round">''']
        self.rect(0,0,1680,11,TEAL,None)
        self.t(51,58,'江阴   /   人民中路西口     +     商业建筑研究',19,TEAL)
        self.t(1620,56,'建模推算图     ·     C – '+str(number).zfill(2),19,SAGE,'end')
        self.t(51,113,title,39,INK,bold=True)
        self.t(1620,108,subtitle,20,SAGE,'end')
        self.line(52,140,1626,140,SAGE,1)
        self.line(52,1114,1626,1114,SAGE,1)
        self.t(52,1151,'尺寸为模型设定，原片无测量标尺。不可用于施工、权属或通行安全判断。',18,SAGE)
        self.t(1625,1151,'参照图、来源与误差详见同目录 README.md',17,SAGE,'end')
    def t(self,x,y,s,size=18,c=INK,a='start',bold=False,rotation=0):
        self.o.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{c}" font-size="{size}" text-anchor="{a}" font-weight="{700 if bold else 400}" transform="rotate({rotation} {x:.2f} {y:.2f})">{escape(str(s))}</text>')
    def line(self,x,y,u,v,c=INK,w=1,d=''):
        self.o.append(f'<path d="M{x:.2f} {y:.2f} L{u:.2f} {v:.2f}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d or "none"}"/>')
    def poly(self,pts,bg='none',c=INK,w=1,closed=True):
        s=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)
        tag='polygon' if closed else 'polyline'
        self.o.append(f'<{tag} points="{s}" fill="{bg}" stroke="{c}" stroke-width="{w}"/>')
    def rect(self,x,y,w,h,bg,c=INK,t=1):
        self.o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{bg}" stroke="{c or "none"}" stroke-width="{t}"/>')
    def circle(self,x,y,r,bg,c=INK,w=1):
        self.o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{bg}" stroke="{c}" stroke-width="{w}"/>')
    def dim(self,x,y,u,v,label):
        self.line(x,y,u,v,TEAL,1)
        for i,j in [(x,y),(u,v)]:self.line(i-4,j+4,i+4,j-4,TEAL,1.5)
        self.t((x+u)/2-(8 if x==u else 0),(y+v)/2-(0 if x==u else 8),label,16,TEAL,'middle',False,-90 if x==u else 0)
    def info(self,x,y,title,body):
        self.t(x,y,title,20,RUST,bold=True)
        for j,s in enumerate(body):self.t(x,y+32+j*29,s,17)
    def done(self,name):
        self.o.append('</g></svg>')
        (HERE/name).write_text('\n'.join(self.o))

def dial(p,x,y,r):
    p.circle(x,y,r,PAPER,INK,2)
    p.circle(x,y,.682*r,PALE,SAGE)
    for i in range(60):
        u,v=sin(i*pi/30),-cos(i*pi/30)
        p.line(x+u*.61*r,y+v*.61*r,x+u*.662*r,y+v*.662*r,INK,2 if i%5==0 else .7)
    for i,s in enumerate(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']):
        a=i*pi/6
        p.t(x+.837*r*sin(a),y-.837*r*cos(a)+.045*r,s,r*.135,INK,'middle')
    for l,a,c in [(.6,-1.023,INK),(.84,1.165,RUST)]:
        p.line(x,y,x+r*l*sin(a),y-r*l*cos(a),c,r*.046)
    p.circle(x,y,.062*r,GOLD)

def hualian():
    p=Page(1,'华联商厦  /  钟楼与三拱立面','E17  ·  2017 年 12 月 16 日      X3  ·  2025 年 8 月 10 日')
    p.t(54,183,'01    西钟面',22,INK,bold=True)
    p.t(449,183,'02    入口弧面正投影',22,INK,bold=True)
    p.t(1114,183,'03    构件尺寸',22,INK,bold=True)
    floor,k=1013,11.7
    h=lambda z:floor-z*k
    x=245
    p.line(62,floor,1061,floor,SAGE,2)
    p.rect(x-7.116*k,h(42.536),14.232*k,42.536*k,WARM)
    p.rect(x-7.116*k,h(48.2),14.232*k,5.664*k,WARM)
    for z in (6.02,10.65,14.83,19.51,24.48,29.09,33.23,37.01,40.53):
        p.line(x-7.116*k,h(z),x+7.116*k,h(z),SAGE,.65)
    for z in [12.74,17.17,22,26.79,31.16,35.12,38.77,41.53]:
        for u in (-3.97,-1.1):
            p.rect(x+k*(u-.86),h(z+.437),1.72*k,.875*k,WINDOW)
            p.line(x+k*u,h(z+.44),x+k*u,h(z-.44),WARM)
    for z,d in [(42.54,7.14),(42.87,7.33),(44.13,7.44),(44.61,7.78),(46.91,7.43),(47.71,7.91),(48.10,7.98)]:
        p.rect(x-d*k,h(z),2*d*k,3.5,PAPER)
    p.rect(x-6.13*k,h(57.34),12.26*k,9.14*k,PALE)
    for s in (-1,1):
        for u in (3.85,5.496):
            p.rect(x+(s*u-.464)*k,h(56.13),.928*k,7.39*k,WARM)
            for z in (48.82,55.66,55.98):
                p.rect(x+(s*u-.63)*k,h(z),1.26*k,.206*k,PAPER)
    p.poly([(x-78,h(57.34)),(x-55,h(57.34)),(x,h(59.99)),(x+55,h(57.34)),(x+78,h(57.34)),
            (x+78,h(56.16)),(x-78,h(56.16))],WARM)
    p.poly([(x+2.364*k*cos(i*pi/30),h(54.89+2.364*sin(i*pi/30))) for i in range(31)],PAPER)
    for i in range(1,6):
        t=i*pi/6
        p.line(x,h(54.89),x+2.364*k*cos(t),h(54.89+2.364*sin(t)),SAGE,.8)
    p.rect(x-2.6*k,h(54.88),5.2*k,4.97*k,PAPER)
    dial(p,x,h(52.42),2.344*k)
    p.line(x,h(59.99),x,h(65.091),INK,2)
    for z,w,label in [(65.091,0,'65.091'),(59.99,0,'59.990'),(52.42,7.6,'52.420'),(48.2,8.2,'48.200'),(42.536,7.4,'42.536')]:
        p.line(x+w*k,h(z),394,h(z),TEAL,.9,'3 4')
        p.t(402,h(z)+5,label,15,TEAL,'end')
    p.dim(118,h(59.99),118,floor,'59 990')
    p.dim(x-7.116*k,1055,x+7.116*k,1055,'14 232')
    p.dim(x-6.13*k,h(59.99)-21,x+6.13*k,h(59.99)-21,'12 260')
    p.t(449,237,'石质山花、白色拱心键与金色竖字沿用至两期。',17,SAGE)
    p.t(449,268,'这里展开一个观察面，钟楼和营业厅有约 96° 的平面转角。',17,SAGE)
    p.t(449,299,'地坪取相对零点，标高单位 m，构件尺寸单位 mm。',17,SAGE)
    p.line(442,344,1052,344,MIST)
    u=742
    left=u-19.044*k
    p.rect(left,h(36.316),36.084*k,36.316*k,WARM)
    p.rect(u-8.76*k,h(26.98),17.52*k,16.17*k,WINDOW)
    for j in range(11):
        p.line(u+(j-5)*1.46*k,h(26.91),u+(j-5)*1.46*k,h(10.79),INK,.8)
        p.line(u-8.76*k,h(12.147+j*1.352),u+8.76*k,h(12.147+j*1.352),INK,.8)
    p.rect(u-1.46*k,h(26.98),2.92*k,16.17*k,INK)
    for s,z in zip('華聯商厦',[24.228,20.748,17.412,13.718]):
        p.t(u,h(z)+8,s,24,'#ecc77c','middle',True)
    for j in range(-1,2):
        x=u+j*5.872*k
        p.rect(x-2.47*k,h(31.288),4.94*k,2.771*k,WINDOW)
        p.poly([(x+1.384*k*cos(i*pi/24),h(31.288+1.384*sin(i*pi/24))) for i in range(25)],WINDOW)
        p.circle(x,h(31.288),.607*k,PAPER)
        p.rect(x-.607*k,h(31.288),1.214*k,2.77*k,PAPER,None)
        p.circle(x,h(31.288),.201*k,RUST)
    for j in (-16.33,-11.36,11.36,15.678):
        x=u+j*k
        p.rect(x-15,h(31.687),30,37,WINDOW)
        p.circle(x,h(30.1),10,WARM)
        p.circle(x,h(30.1),7,SAGE)
    for z in [27.18,27.64,28.29,33.34,34.7,35.09,36.13]:
        p.rect(left-3,h(z),36.084*k+6,2.7,PALE)
    p.poly([(u-8.81*k,h(35.117)),(u-8.81*k,h(36.311)),(u,h(39.674)),
            (u+8.81*k,h(36.311)),(u+8.81*k,h(35.117))],WARM)
    p.poly([(u+2.532*k*cos(i*pi/24),h(35.117+2.532*sin(i*pi/24))) for i in range(25)],WINDOW)
    p.rect(left,h(10.743),36.084*k,10.743*k,'#6d5b52')
    for j in range(5):
        xx=left+4+j*82.93
        p.rect(xx,h(6.928),76,30,PALE)
        p.rect(xx,h(3.718),76,41,WINDOW)
        for i in (1,2,3):p.line(xx+19*i,h(3.718),xx+19*i,floor,PAPER)
    p.t(u-6,h(5.572)+5,'IWC',16,INK,'middle')
    p.t(u+77,h(5.572)+5,'Cartier',14,INK,'middle')
    p.dim(u-8.808*k,h(39.674)-28,u+8.808*k,h(39.674)-28,'17 616')
    p.dim(left,1055,left+36.084*k,1055,'36 084')
    for z,label in [(39.674,'39.674'),(36.316,'36.316'),(31.288,'31.288'),(26.98,'26.980'),(10.743,'10.743'),(4.145,'4.145')]:
        p.line(u+(0 if z>38 else 17.14*k),h(z),1016,h(z),TEAL,.9,'3 4')
        p.t(1061,h(z)+5,label,15,TEAL,'end')
    dial(p,1358,367,133)
    p.dim(1225,533,1491,533,'Ø 4 688')
    p.info(1114,600,'E17   /   可见两面钟盘',[
        '罗马数字沿圆周转向，深色短针与红色长针分层。','照片里的两面指针方向不同。模型保留这个差别。'])
    p.info(1114,742,'X3   /   山花而非球顶',[
        '站口屋脊后露出两道三角山花与细天线。','照片没有证实其余两面钟盘或塔顶背面的做法。'])
    p.info(1114,884,'入口弧面   /   模数',[
        '中央三开间，各 5 872，玻璃竖框节距 1 460。','幕墙曲率半径取 26 891。圆拱与侧徽独立建模。','照片两侧局部被香樟遮挡，右端接玻璃梯塔。'])
    p.done('hualian.svg')


def people():
    p=Page(2,'人民商场  /  转角金属幕墙','X1 + X2 + X3  ·  2025 年 8 月 10 日    /    模型尺寸 mm')
    p.t(54,183,'01    东南转角近似展开',22,INK,bold=True)
    p.t(978,183,'02    金色遮阳带局部',22,INK,bold=True)
    k=17.2;y=1035
    h=lambda z:y-z*k
    l=420;r=903
    p.line(52,y,935,y,SAGE,2)
    p.rect(70,h(35.9),l-70,h(0)-h(35.9),PALE)
    p.rect(70,h(30.2),l-70,23.42*k,'#ba6057')
    p.t(238,h(27.56),'沿街广告',24,PAPER,'middle')
    p.rect(70,h(32.84),l-70,2.42*k,'#a4c2c3')
    for j in range(13):
        x=70+j*(l-70)/12
        p.line(x,h(32.84),x,h(30.42),SAGE)
        p.line(x,h(37.04),x,h(35.9),SAGE,1.4)
    p.line(70,h(37.04),l,h(37.04),SAGE,1.5)
    p.rect(70,h(35.45),l-70,1.95*k,WINDOW)
    p.rect(70,h(3.83),l-70,3.83*k,WINDOW)
    for j in range(14):
        p.line(70+j*(l-70)/14,h(3.83),70+j*(l-70)/14,y,PAPER)
    p.rect(l,h(46.03),r-l,46.03*k,MIST)
    for j in range(14):
        z=14.341+(46.03-14.341)*j/14
        p.line(l,h(z),r,h(z),SAGE,.82)
    for j in range(15):
        x=l+j*(r-l)/15
        p.line(x,h(46.03),x,h(14.33),SAGE,.82)
    for x in [l+91,r-89]:
        p.rect(x-37,h(46.22),74,32*k,PALE)
        p.rect(x-37,h(36.34),74,(36.34-14.341)*k,WINDOW)
        p.rect(x-24,h(34.36),48,2.82*k,'#c8ab7d')
        p.rect(x-21,h(33.96),42,1.92*k,INK)
        for i in range(11):
            z=14.341+i*(36.34-14.341)/10
            p.line(x-37,h(z),x+37,h(z),PAPER,1.55)
        for u in (-21,21):
            p.line(x+u,h(46.22),x+u,h(14.34),PAPER,2)
        p.line(x,h(46.22),x,h(48.586),SAGE,1.4)
    c=(l+r)/2
    p.circle(c,h(43.076),32,RUST)
    p.circle(c,h(43.076),26,'none',WARM,3)
    for ch,z in zip('人民商場',[36.48,31.26,24.921,19.682]):
        p.t(c,h(z)+13,ch,43,'#84602c','middle',True)
    p.rect(l,h(14.341),r-l,10.516*k,'#322d2c')
    for i in range(96):
        x=l+i*(r-l)/95
        p.line(x,h(12.541),x,h(5.617),GOLD,1.7)
    for z in [3.825,4.728,12.535,13.438]:
        for i in range(20):
            p.rect(l+i*(r-l)/20,h(z+.903),(r-l)/20,.903*k,'#c3a760',WARM,.8)
    for j,ch in enumerate('服饰大卖场'):
        p.t(532+j*63,h(8.79)+16,ch,42,'#f9ebe1','middle',True)
        p.t(532+j*63,h(8.79)+16,ch,40,'#932338','middle',True)
    p.rect(l,h(3.825),r-l,3.825*k,WINDOW)
    for i in range(12):
        xx=l+i*(r-l)/12
        p.line(xx,h(3.82),xx,y,PAPER,2)
    p.rect(c-107,h(3.45),98,3.23*k,SOFT)
    p.rect(c-107,h(3.45),98,.71*k,GOLD)
    p.dim(l,1069,r,1069,'96 片竖向折边板')
    p.dim(394,h(46.22),394,h(35.92),'10 320')
    p.dim(932,h(14.341),932,h(3.825),'10 516')
    p.info(62,237,'三处视线校对',[
        'X1   圆徽与上半部金字“人民”','X2   “商場”与红字“服饰大卖场”',
        'X3   梯井、遮阳带东侧和广告框'])
    # One framed lattice panel and three vanes.
    p.rect(978,237,344,197,'#857044',GOLD,5)
    p.rect(992,251,316,169,'#695c42','#edc667',6)
    for i in range(18):p.line(1003+17.31*i,258,1003+17.31*i,414,GOLD,3)
    for i in range(9):p.line(998,260+i*18.96,1302,260+i*18.96,'#d3ba69',3)
    p.dim(1346,237,1346,434,'903')
    p.t(1150,468,'上、下各两排方格框',18,SAGE,'middle')
    p.rect(1409,242,202,31,SHADOW)
    for i in range(3):
        x=1430+i*76
        p.rect(x-6,273,12,132,GOLD)
        p.rect(x-9,397,18,14,WARM)
    p.dim(1411,274,1411,410,'526')
    p.t(1514,467,'竖片水平截面',18,SAGE,'middle')
    p.info(980,558,'一组可调尺寸',[
        '外缘按椭圆段布置，两根半轴为 25 400 和 19 180。','竖片深 526，金属折边宽 60，框边宽约 66。','招牌出挑量及钢架截面是可视化设定。'])
    p.info(980,756,'门前证据',[
        'X1 可从棚下看见黄色“卖场入口”和“停业调整”。','入口右侧张贴告示，尚不能确定停业范围或期限。','室内货架、灯具和展示服饰均作为独立假设组。'])
    p.info(980,945,'年代处理',[
        '2017 年无该转角同角度定年照片，保留中性银色条带。','未把 2025 年促销字样或临时窗贴带入旧景。'])
    p.done('people.svg')

def plans():
    p=Page(3,'从广场进店  /  路线与室内净空','模型平面及门槛剖面    ·    尺寸 mm    ·    两期共用相机')
    p.t(54,183,'01    华联商厦',22,INK,bold=True)
    p.t(869,183,'02    人民商场',22,INK,bold=True)
    for idx,(ref,frame,k,c,y) in enumerate([('clock_walk',BOW,28,400,712),('people_walk',MALL,29,1218,703)]):
        ox,oy,a=frame
        def xy(u,v):return (c+k*u,y-k*v)
        def box(x0,y0,w,d,col=C,edge=SAGE):p.rect(*xy(x0-w*.5,y0+d*.5),w*k,d*k,col,edge,1.1)
        w,d=(20.828,15.99) if not idx else (17.46,14.65)
        x=-.65 if not idx else 0
        p.rect(c-w*k*.5,y-k*d,k*w,k*d,PAPER,SAGE,2)
        p.dim(c-w*k*.5,y-k*d-33,c+w*k*.5,y-k*d-33,str(round(w*1000)))
        p.dim(c-w*k*.5-38,y-k*d,c-w*k*.5-38,y,str(round(d*1000)))
        if not idx:
            box(0,15.83,20.6,.28,INK)
            box(-.727,12.932,4.276,.912,GOLD)
            for xx in (-7.181,6.066):box(xx,7.827,.623,.604,INK)
            for side in (-1,1):
                box(side*10.01,8.811,.54,12.893,WARM)
                for j in range(3):
                    box(x+side*4.119,4.288+2.813*j,2.77,.906,WARM)
                for j in range(2):
                    box(x+side*8.113,6.092+j*4.573,.91,2.65,WARM)
                for j in (4.544,7.373,10.131):
                    box(x+side*4.28,j,3.34,1.152,'none',RUST)
            for xx in (5.318,8.33):box(xx,2.94,2.682,.912,WARM)
            door=6.684
            lo=-5.589
        else:
            box(0,12.307,3.919,1.061,GOLD)
            for side in (-1,1):
                box(side*8.277,8.12,.69,10.03,WARM)
                box(side*4.848,1.552,2.64,.798,WARM)
                for i in range(3):
                    box(side*3.238,4.728+i*2.648,2.111,.614,WARM)
                    box(side*6.273,5.285+i*2.666,.614,2.111,WARM)
            door=5.68
            lo=-5.2
        box(x,0,door,.22,PAPER,PAPER)
        for side in (-1,1):
            box(x+side*.365*door,0,.275*door,.247,WINDOW)
        for i in range(3):p.line(*xy(x-6,-1.61+i*.367),*xy(x+6,-1.61+i*.367),SAGE,1)
        p.dim(*xy(x-door*.5,-2.47),*xy(x+door*.5,-2.47),str(round(door*1000)))
        path=[]
        for j,(pos,goal,lens) in enumerate(PATHS[ref]):
            u=(pos[0]-ox)*cos(a)+(pos[1]-oy)*sin(a)
            v=-(pos[0]-ox)*sin(a)+(pos[1]-oy)*cos(a)
            if v<lo:continue
            xx,yy=xy(u,v)
            path.append((xx,yy));p.circle(xx,yy,4.6,TEAL,TEAL)
            if j in (2,4,6):p.t(xx+12,yy-4,f'{j+1:02}',15,TEAL)
        p.poly(path,'none',TEAL,2.7,False)
        p.t(c,878,'入口   /   '+ref,18,TEAL,'middle',True)
    p.line(53,908,1628,908,MIST)
    p.info(55,952,'地坪与自动门剖面',[
        '华联地坪 +348，台阶按 3 × 104 建模。门楣净高约 2 644。',
        '人民商场地坪 +217。弧形门前平台和开门状态属于推定。'])
    p.info(865,952,'图例与适用范围',[
        '蓝绿为相机轨迹，土黄为柜台，浅棕为陈列架。华联红线示 2025 家电展台。',
        '家具尺寸依据建模设定。每个眼高样本的包络校验详见 paths.csv。'])
    p.done('plans.svg')

C='#dadde1'
SHADOW='#696663'


if __name__=='__main__':
    hualian()
    people()
    plans()
