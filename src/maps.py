"""所有 ipyleaflet 地圖。"""

import base64
import copy
import struct
import zlib

import ipyleaflet
import numpy as np
import solara

from . import data
from .config import (ANALYZED, ANALYZED_BY_WALK, BASEMAP_CREDIT, BASEMAP_URL, CONTROL, DONOR_COLOR, GAP_ZONE, MAIN_WALK, MAP_CENTER, MUTED,
                     PRICE_COLORS, PURPLE, PURPLE_MID, REAL, STATION_NAMES, SYNTHETIC, TREAT)


def basemap():
    return ipyleaflet.TileLayer.element(url=BASEMAP_URL, attribution=BASEMAP_CREDIT, max_zoom=18, opacity=0.55)


def city_border():
    return ipyleaflet.GeoJSON.element(data=copy.deepcopy(data.layer("10_市界.geojson")),
                                      style={"color": MUTED, "weight": 1.2, "fillOpacity": 0})


def filtered(name, keep):
    """只留符合條件的圖形。複製一份，避免改到原本的資料。"""
    source = data.layer(name)
    features = [copy.deepcopy(f) for f in source["features"] if keep(f["properties"])]
    return {"type": "FeatureCollection", "features": features}


def station_layers(selected=None, counts=None, usable=ANALYZED):
    """12 個研究車站的圓點和站名。usable 是可分析的站，用紫色，其他用灰色。

    counts 是各站筆數；有給的話，站號旁加中文站名，圓的面積依筆數放大。
    回傳 [(車站, 圖層), ...]，點擊時才知道是哪一站。
    """
    layers = []
    for feature in data.layer("10_車站.geojson")["features"]:
        name = feature["properties"]["車站"]
        if feature["properties"]["角色"] != "研究車站":
            continue
        lon, lat = feature["geometry"]["coordinates"]
        color = PURPLE if name in usable else "#8a8996"
        radius = 8 if name == selected else 5
        label, width, left = name, 36, False
        if counts is not None:
            radius = round(4 + 0.3 * counts[name] ** 0.5)
            label = f"{name} {STATION_NAMES[name]}"
            width = 34 + 12 * len(STATION_NAMES[name])
            left = name == "A13"                              # 離 A12 太近，站名放左邊才不會重疊
        layers.append((name, ipyleaflet.CircleMarker.element(
            location=(lat, lon), radius=radius, color="white", weight=2, fill_color=color, fill_opacity=0.85 if counts else 1)))
        text = (f"<div style='font:600 12px sans-serif;color:{PURPLE if name in usable else MUTED};white-space:nowrap;text-align:{'right' if left else 'left'};"
                f"text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 3px #fff'>{label}</div>")
        layers.append((name, ipyleaflet.Marker.element(
            location=(lat, lon), draggable=False,
            icon=ipyleaflet.DivIcon.element(html=text, icon_size=[width, 16],
                                            icon_anchor=[width + 3 + radius if left else -3 - radius, 8]))))
    return layers


def use_station_click(pairs, on_station):
    """點圓點或站名時，呼叫 on_station(車站)。"""
    def listen():
        handlers = []
        for name, element in pairs:
            def handler(name=name, **event):
                on_station(name)
            widget = solara.get_widget(element)
            widget.on_click(handler)
            handlers.append((widget, handler))

        def cleanup():
            for widget, handler in handlers:
                widget.on_click(handler, remove=True)
        return cleanup

    solara.use_effect(listen, [])


def only_layers(pairs):
    return [layer for _, layer in pairs]


def show_map(layers, height, center=MAP_CENTER, zoom=11, min_zoom=None, wheel=True):
    # min_zoom：最小縮放。設成和 zoom 一樣，就只能放大和平移，不能再縮小
    # wheel=False：滑鼠滾輪不縮放地圖，留給頁面捲動；+／− 按鈕照常可用
    # keyboard=False：避免點地圖時搶走焦點、讓頁面跳動，害車站點不到
    ipyleaflet.Map.element(center=center, zoom=zoom, min_zoom=min_zoom, layers=layers, scroll_wheel_zoom=wheel, keyboard=False,
                           layout={"height": height, "width": "100%"})


@solara.component
def DonorMap(walk_limit, station, pool, on_station):
    """合成控制法頁：捐贈池網格，用到的格子依權重上色。滑鼠移到格子看內容，點車站就切換。"""
    sites = station_layers(station, usable=ANALYZED_BY_WALK[walk_limit])
    weights = data.pick("合成權重.csv", walk_limit, station, pool).set_index("範圍編號")["權重_%"].to_dict()
    pool_ids = set(data.pick("安慰劑差距.csv", walk_limit, station, pool)["範圍編號"])

    def style(feature):
        cell = feature["properties"]["範圍編號"]
        # className 讓 cell_tips.vue 知道滑鼠停在哪一格
        outline = {"color": "white", "weight": 0.8, "className": f"donor-cell cell-{cell}"}
        if cell in weights:
            return {**outline, "fillColor": SYNTHETIC, "fillOpacity": 0.45 + 0.5 * min(weights[cell], 50) / 50}
        return {**outline, "fillColor": "#a9a7ba", "fillOpacity": 0.38}

    def make_grid():
        cells = filtered(data.walk_file("網格.geojson", walk_limit), lambda p: p["範圍編號"] in pool_ids)
        return ipyleaflet.GeoJSON.element(data=cells, style_callback=style, hover_style={"weight": 2, "color": PURPLE_MID})

    grid = make_grid().key(f"{walk_limit}-{station}-{pool}")

    walk = ipyleaflet.GeoJSON.element(data=filtered(data.walk_file("步行範圍.geojson", walk_limit), lambda p: p["車站"] == station),
                                      style={"color": PURPLE, "weight": 1.5, "fillColor": PURPLE_MID, "fillOpacity": 0.35})
    show_map([basemap(), city_border(), grid, walk.key(f"walk-{walk_limit}-{station}"), *only_layers(sites)], "530px",
             center=(24.9634, 121.2497), zoom=11, wheel=False)
    use_station_click(sites, on_station)


@solara.component
def PriceMap(period):
    """資料概況頁：全市每格的單價中位數。period 是「通車前」或「通車後」，兩張圖共用同一組分級。"""
    def style(feature):
        info = feature["properties"]
        # className 讓 cell_tips.vue 知道滑鼠停在哪一格
        return {"color": "white", "weight": 0.5, "className": f"donor-cell cell-{info['範圍編號']}",
                "fillColor": PRICE_COLORS[info[f"{period}_級別"]], "fillOpacity": 0.8}

    cells = ipyleaflet.GeoJSON.element(data=filtered("20_單價網格.geojson", lambda p: True), style_callback=style,
                                       hover_style={"weight": 2, "color": PURPLE_MID})
    towns = ipyleaflet.GeoJSON.element(data=copy.deepcopy(data.layer("20_行政區界.geojson")),
                                       style={"color": MUTED, "weight": 1, "fillOpacity": 0, "interactive": False})
    show_map([basemap(), cells, towns, *only_layers(station_layers())], "500px", center=(24.965, 121.215), zoom=11, min_zoom=10, wheel=False)


@solara.component
def PoolMap():
    """合成控制法頁：捐贈池的 1 公里網格、可分析車站的步行範圍，以及靠近車站而排除的網格。"""
    def style(feature):
        info = feature["properties"]
        if info["類型"] != "捐贈池":
            return {"color": "white", "weight": 0.5, "fillColor": "#77747f", "fillOpacity": 0.4, "interactive": False}
        # 編號前面加 pool-，才不會和同一頁合成來源地圖的提示框混在一起
        return {"color": "white", "weight": 0.8, "className": f"donor-cell cell-pool-{info['範圍編號']}", "fillColor": DONOR_COLOR, "fillOpacity": 0.6}

    cells = ipyleaflet.GeoJSON.element(data=filtered(data.walk_file("網格.geojson", MAIN_WALK), lambda p: True), style_callback=style,
                                       hover_style={"weight": 2})
    towns = ipyleaflet.GeoJSON.element(data=copy.deepcopy(data.layer("20_行政區界.geojson")),
                                       style={"color": MUTED, "weight": 1, "fillOpacity": 0, "interactive": False})
    walk = ipyleaflet.GeoJSON.element(data=filtered(data.walk_file("步行範圍.geojson", MAIN_WALK), lambda p: p["車站"] in ANALYZED),
                                      style={"color": REAL, "weight": 1.5, "fillColor": REAL, "fillOpacity": 0.55, "interactive": False})
    show_map([basemap(), cells, towns, walk, *only_layers(station_layers())], "500px", center=(24.965, 121.215), zoom=11, min_zoom=10, wheel=False)


# ---------- DiD 步行範圍 ----------

def palette_png(classes, colors):
    """把分類格網（0、1、2、3）存成索引色 PNG。0 是透明。"""
    height, width = classes.shape

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    palette = b"\x00\x00\x00" + b"".join(bytes.fromhex(c[1:]) for c in colors)
    rows = np.zeros((height, width + 1), dtype=np.uint8)      # 每列最前面的 0 是 PNG 的濾波代號
    rows[:, 1:] = classes
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0))
            + chunk(b"PLTE", palette) + chunk(b"tRNS", b"\x00") + chunk(b"IDAT", zlib.compress(rows.tobytes(), 6))
            + chunk(b"IEND", b""))


@solara.component
def WalkMap(year, treat, start, end):
    """DiD 頁：依目前距離把每一格分成處理組、緩衝區、對照組。"""
    def make_url():
        meters = data.distance_grid()[str(year)]
        classes = np.select([meters <= treat, meters <= start, meters <= end], [1, 2, 3], 0).astype(np.uint8)
        image = palette_png(classes, [TREAT, GAP_ZONE, CONTROL])
        return "data:image/png;base64," + base64.b64encode(image).decode()

    url = solara.use_memo(make_url, [year, treat, start, end])
    bounds = data.distance_grid()["bounds"].tolist()
    overlay = ipyleaflet.ImageOverlay.element(url=url, bounds=bounds, opacity=0.8).key(f"{year}-{treat}-{start}-{end}")
    show_map([basemap(), city_border(), overlay, *only_layers(station_layers())], "325px", center=(25.012, 121.225), zoom=11, min_zoom=11, wheel=False)
