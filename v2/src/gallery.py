"""Package the two rendered vintages and credited, unmodified photographs for offline use."""
from pathlib import Path
import json,base64,csv,sys,mimetypes
ROOT=Path('v2')
refs=Path('references/江阴老城中心')
views=[
 ('plaza','学院广场','从虹桥路上方朝东南看。西口献血亭和白色菱格矮栏来自 2017 年 12 月实拍。2025 年加入地铁 2 号口，香樟周边的座椅按相邻年份文字推定。'),
 ('station','中山公园站','从 2 号口前朝北看。S1 于 2024 年 1 月开通。台阶宽度、棚檐、玻璃接缝与柱联按照片校正，模型中的站口落点和背景楼面仍有偏差。'),
 ('west','华联钟楼','虹桥路口朝东南。旧版根据 2017 年实拍放入钟表橱窗、黄银色出租车和街灯竖幅。2025 年版换为调改后的零售门面，钟楼轮廓沿用早期照片。'),
 ('yimen','学政署仪门','旧版依据 2017 年 12 月的侧面照片，东铺是易居房产。新版依据书房启用记录和 2024 年门洞实拍。相机朝北，屋面开间参照更早的完整立面照片。'),
 ('retail','人民中路 100 号','京东奥莱在 2025 年 8 月底开业。旧版没有可核实的招牌，留作无字铺面。两期的上层窗格、楼层和开间属于估算。'),
 ('spring','广济古泉','2017 年井院借用 2016 年实拍中的临街招牌、灯笼和盆栽。2025 年保留井栏、廊架和汲水群像。新版省略缺少续存证据的陈设，实际拆换日期未知。'),
 ('street','人民路步行街','从中段向高巷口看。近年资料可见弧形棚架、花箱和树池围凳。旧版只保留可推断的树列和石铺步行空间。行人与车辆是尺度参照。'),
 ('overview','全区鸟瞰','东西 671 米，南北 603 米。街道、地块与外围建筑共用一套平面参照。区域没有两期独立测绘。细部的证据集中在步行街、福地和公园。')]
singles=[('park','中山公园'),('gate','天开文运'),('fudi','澄江福地'),('well','四眼井栏'),('east','高巷口'),('exit3','地铁 3 号口')]
standalone='--embed' in sys.argv
def src(path):
    assert path.exists(),path
    if not standalone:
        import os
        return os.path.relpath(path,ROOT)
    return 'data:'+mimetypes.guess_type(path)[0]+';base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
def reference(area,prefix):
    with (refs/area/'index.csv').open(encoding='utf-8-sig') as f:
        row=next(r for r in csv.reader(f) if r[0]==prefix)
    if area=='street':file=refs/area/row[1]
    else:file=refs/area/'images'/row[1]
    attr='CC BY 4.0' if prefix=='IMG-2025-02' else 'CC BY-SA 4.0'
    return [src(file),row[4],row[5],attr]
photos={
 'west':[2017,'2017.12.16','正面偏左拍摄，钟楼和橱窗可直接比较，路口远景有简化。',*reference('street','IMG-2017-01')],
 'station':[2025,'2025.08.10','按照片比例拟合机位。观察玻璃棚檐、出入口净宽和台阶。',*reference('street','IMG-2025-02')],
 'spring':[2017,'2016.10.06','参照图比目标时间早一年，局部店名与陈设的续存时间未知。',*reference('street','IMG-2016-01')],
 'yimen':[2017,'2017.12.16','实拍与模型角度不同。对照东侧房产店、山墙与檐下陈设。',*reference('park','P06')]}
items=[dict(id=i,title=t,note=n,a=src(ROOT/f'renders/2017/{i}.jpg'),b=src(ROOT/f'renders/2025/{i}.jpg'),photo=photos.get(i)) for i,t,n in views]
more=[(src(ROOT/f'renders/2025/{i}.jpg'),t) for i,t in singles]
html=(ROOT/'src/gallery.html').read_text()
content=json.dumps([items,more],ensure_ascii=False,separators=(',',':'))
html=html.replace('/*DATA*/',content.replace('</','<\\/'))
out=Path('../jiangyin-compare.html' if standalone else 'v2/compare.html')
out.write_text(html,encoding='utf8')
print(out,out.stat().st_size)
