"""首頁的兩張圖片：滿版照片（只是裝飾，和研究資料無關）和研究區地圖。"""
from base64 import b64encode
from functools import lru_cache
from pathlib import Path

@lru_cache(maxsize=1)
def cover_photo():
    photo = b64encode(Path(__file__).with_name("hero-panorama.jpg").read_bytes()).decode("ascii")
    return (
        f'<img class="cover-photo" src="data:image/jpeg;base64,{photo}" '
        'alt="AI 生成的機捷高架列車、住宅大樓與農田的情境示意圖，非實地攝影" '
        'width="2172" height="724" />'
    )


@lru_cache(maxsize=1)
def study_area_map():
    """本組自己畫的研究區地圖。要換圖時，用同樣的檔名覆蓋 study_area_map.jpg。"""
    image = b64encode(Path(__file__).with_name("study_area_map.jpg").read_bytes()).decode("ascii")
    return (f'<img class="study-area" src="data:image/jpeg;base64,{image}" '
            'alt="桃園市地形、行政區界，以及桃園機場捷運 A10–A21 站、臺鐵和高鐵的位置圖" width="1641" height="1504" />')
