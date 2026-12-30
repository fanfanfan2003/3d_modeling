#!/usr/bin/env python3
"""Clip a cloud-free Sentinel-2 L2A true-colour COG to the study box.

The STAC item was obtained from the public Element 84 Earth Search catalog.
The output keeps UTM zone 51N (EPSG:32651), 10 m pixels, and is NOT a
sub-metre orthophoto.  The TCI product is a display-rendered true-colour
image, not a quantitative surface-reflectance product.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image, ImageDraw, ImageFont
from rasterio.crs import CRS
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject, transform_bounds
from rasterio.windows import Window, from_bounds as window_from_bounds

ROOT = Path(__file__).resolve().parents[1]
ITEM = ROOT / "raw" / "sentinel2_20261130_51STR_stac_item.json"
OUT = ROOT / "sentinel2_20261130_truecolor_10m_utm51n.tif"
PREVIEW = ROOT / "sentinel2_20261130_truecolor_preview.png"
WEST, SOUTH, EAST, NORTH = 120.260, 31.904, 120.276, 31.915


def main():
    item = json.loads(ITEM.read_text(encoding="utf-8"))
    crs = CRS.from_epsg(32651)
    xmin, ymin, xmax, ymax = transform_bounds("EPSG:4326", crs, WEST, SOUTH, EAST, NORTH)
    width = int(round((xmax - xmin) / 10))
    height = int(round((ymax - ymin) / 10))
    dst_transform = from_bounds(xmin, ymin, xmax, ymax, width, height)

    env = rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_USE_HEAD="NO")
    with env:
        with rasterio.open(item["assets"]["visual"]["href"]) as src:
            w = window_from_bounds(xmin, ymin, xmax, ymax, transform=src.transform)
            w = Window(w.col_off - 2, w.row_off - 2, w.width + 4, w.height + 4).round_offsets().round_lengths()
            w = w.intersection(Window(0, 0, src.width, src.height))
            src_arr = src.read(window=w)
            src_transform = src.window_transform(w)
            dst_arr = np.zeros((3, height, width), dtype=np.uint8)
            for i in range(3):
                reproject(
                    source=src_arr[i], destination=dst_arr[i],
                    src_transform=src_transform, src_crs=src.crs,
                    dst_transform=dst_transform, dst_crs=crs,
                    resampling=Resampling.bilinear, src_nodata=0, dst_nodata=0,
                )
        with rasterio.open(item["assets"]["scl"]["href"]) as scl_src:
            sw = window_from_bounds(*transform_bounds("EPSG:4326", scl_src.crs, WEST, SOUTH, EAST, NORTH),
                                    transform=scl_src.transform).round_offsets().round_lengths()
            scl = scl_src.read(1, window=sw)
            vals, counts = np.unique(scl, return_counts=True)
            scl_counts = {int(v): int(c) for v, c in zip(vals, counts)}
            cloud_px = sum(c for v, c in scl_counts.items() if v in (3, 8, 9, 10))
            cloud_fraction = cloud_px / int(scl.size)

    descriptions = ["True colour (display): Red B04", "True colour (display): Green B03", "True colour (display): Blue B02"]
    with rasterio.open(
        OUT, "w", driver="GTiff", width=width, height=height, count=3, dtype="uint8",
        crs=crs, transform=dst_transform, photometric="RGB", tiled=True, compress="deflate",
        interleave="pixel",
    ) as dst:
        dst.write(dst_arr)
        dst.descriptions = tuple(descriptions)
        dst.update_tags(
            TITLE="Sentinel-2 L2A true-colour clip — Jiangyin old-city centre study box",
            STAC_ID=item["id"], PLATFORM=item["properties"].get("platform", ""),
            ACQUISITION=item["properties"]["datetime"],
            TILE=item["properties"].get("grid:code", "MGRS-51STR"),
            STUDY_BBOX_WGS84="120.260,31.904,120.276,31.915",
            CRS="EPSG:32651 (WGS84 / UTM zone 51N)",
            GSD="10 m (native TCI); clipped and bilinearly resampled to study box",
            PRODUCT="Sentinel-2 L2A TCI (display-rendered true colour, NOT surface reflectance)",
            CLOUD_SCL_FRACTION=f"{cloud_fraction:.6f}",
            SCL_COUNTS=json.dumps(scl_counts, sort_keys=True),
            SOURCE_URL=item["assets"]["visual"]["href"],
            STAC_ITEM_URL="https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/" + item["id"],
            LICENSE="Copernicus Sentinel data — free, full and open; attribution required (contains modified Copernicus Sentinel data 2026)",
            CREDIT="European Union / ESA / Copernicus; processed by Sinergis/element84 COG archive",
            LIMITATIONS="10 m pixel size; no building facades, floor counts, doors, signs; use only for overview/land-cover, not 3D façade texture.",
        )

    # Enlarged preview for reading in a markdown viewer (image itself is raw 10 m product).
    rgb = Image.fromarray(np.moveaxis(dst_arr, 0, -1))
    scale = 4
    prev = rgb.resize((width * scale, height * scale), Image.Resampling.NEAREST)
    canvas = Image.new("RGB", (prev.width + 80, prev.height + 300), "white")
    canvas.paste(prev, (40, 132))
    d = ImageDraw.Draw(canvas)
    f1 = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 29, index=2)
    f2 = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 20, index=0)
    d.text((40, 20), "Sentinel-2A L2A · 2026-11-30", font=f1, fill="#222222")
    d.text((40, 66), "10 m 真彩色显示产品 · UTM 51N · 1.85 平方公里", font=f2, fill="#444444")
    fy = 132 + prev.height + 14
    d.text((40, fy), f"STAC: {item['id']}", font=f2, fill="#555555")
    d.text((40, fy + 30), "120.260–120.276°E · 31.904–31.915°N · 4× 最近邻放大", font=f2, fill="#555555")
    d.text((40, fy + 62), "Contains modified Copernicus Sentinel data 2026", font=f2, fill="#555555")
    d.text((40, fy + 92), "TCI display product · not for quantitative reflectance use", font=f2, fill="#555555")
    canvas.save(PREVIEW)
    print("wrote", OUT, (height, width), "crs", crs, "cloud fraction", cloud_fraction)
    print("wrote", PREVIEW)


if __name__ == "__main__":
    main()
