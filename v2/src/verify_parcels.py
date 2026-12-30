"""核对商业主体矩形基底间的交叠、道路占用及模型边界。

在项目根目录运行 PYTHONPATH=v2/src:src python v2/src/verify_parcels.py
只更新 v2/data/parcels.json。有冲突时以状态 1 退出。
"""

import json
import sys
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True

from shapely.ops import unary_union

import boulevard
import district
import fudi
import survey
from mesh import Mesh

OUTPUT = Path('v2/data/parcels.json')
AREA_EPSILON = 1e-6


def load_parcels():
    """取正式建模函数登记的基底。无需载入或改写 Blender 和 glTF 成品。"""
    mesh = Mesh()
    footprints = boulevard.build(mesh, 0)
    names = [name.removeprefix('20 · ') for name in mesh.groups if name.startswith('20 · ')]
    main = dict(zip(names, footprints, strict=True))
    courts = {
        f'福地模型 {i:02}': fudi.envelope(r)
        for i, r in enumerate(fudi.COURTS + fudi.EDGE, start=1)
    }
    if not main or not courts or not survey.roads:
        raise ValueError('缺少建筑或道路数据，无法核验。')
    return main, courts


def road_strips():
    """按模型道路中心线和各段全宽生成检测带，包括北向支巷。"""
    for p, line in survey.roads:
        osm_id = p['osm_id']
        # Main pedestrian street ends at the two junctions, with flat end caps.
        strip = district.ped if osm_id == '744523157' else line.buffer(district.width(p)/2)
        yield osm_id, strip


def verify(parcels, roads, frame):
    conflicts = []
    nearest = {'distance_m': float('inf')}

    def record(kind, a, b, area):
        if area > AREA_EPSILON:
            conflicts.append(dict(kind=kind, a=a, b=b, overlap_m2=round(area, 6)))

    for name, p in parcels.items():
        if p.is_empty or not p.is_valid or p.area <= AREA_EPSILON:
            raise ValueError(f'{name} 基底为空、无效或零面积。')
        record('outside_frame', name, 'frame', p.difference(frame).area)
        for osm_id, strip in roads:
            record('road', name, osm_id, p.intersection(strip).area)
    for (a, p), (b, q) in combinations(parcels.items(), 2):
        record('building', a, b, p.intersection(q).area)
        distance = p.distance(q)
        if distance < nearest['distance_m']:
            nearest = dict(a=a, b=b, distance_m=distance)
    nearest['distance_m'] = round(nearest['distance_m'], 4)
    return conflicts, nearest


def fudi_reference(courts):
    """仅作诊断。自动识别的多边形与模型不完全一致，未设通过阈值。"""
    study = fudi.region()
    traces = [p for _, p in survey.footprints if study.contains(p.centroid)]
    if not traces:
        raise ValueError('缺少澄江福地范围内的 Overture 轮廓。')
    reference = unary_union(traces)
    model = unary_union(list(courts.values()))
    shared = model.intersection(reference).area
    return {
        'overture_count_by_centroid': len(traces),
        'reference_union_m2': round(reference.area, 2),
        'model_union_m2': round(model.area, 2),
        'intersection_m2': round(shared, 2),
        'iou': round(shared / model.union(reference).area, 6),
        'distance_to_pedestrian_axis_m': round(model.distance(district.walk), 3),
        'outside_retail_district_m2': round(model.difference(study).area, 4),
        'note': '交并比仅比较模型平面与地块内自动提取的参考轮廓，不能据此推断实景还原率。',
    }


def main():
    street, courts = load_parcels()
    parcels = street | courts
    roads = list(road_strips())
    conflicts, nearest = verify(parcels, roads, survey.frame)
    n = len(parcels)
    report = {
        'scope': '仅检查步行街和澄江福地商业主体的二维矩形基底。未检查外挑构件、连廊、井院、园林、地铁、街具、周边体量或三维网格。',
        'area_tolerance_m2': AREA_EPSILON,
        'boulevard_count': len(street),
        'fudi_count': len(courts),
        'road_count': len(roads),
        'parcel_pairs_checked': n*(n-1)//2,
        'parcel_road_pairs_checked': n*len(roads),
        'inside_frame_checks': n,
        'minimum_parcel_separation': nearest,
        'minimum_frame_clearance_m': round(min(p.distance(survey.frame.boundary)
                                                 for p in parcels.values()), 4),
        'conflict_count': len(conflicts),
        'conflicts': conflicts,
        'fudi_reference': fudi_reference(courts),
    }
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)+'\n')
    print(f'{n} 个主体，{len(roads)} 段道路，{len(conflicts)} 处冲突。见 {OUTPUT}')
    return int(bool(conflicts))


if __name__ == '__main__':
    raise SystemExit(main())
