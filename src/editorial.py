"""首頁的滿版照片。只是裝飾，和研究資料無關。"""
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
