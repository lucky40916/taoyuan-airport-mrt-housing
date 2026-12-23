"""集中放設定：路徑、文字、顏色。要改網頁文字或配色，先看這裡。"""

from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

TITLE = "機場捷運通車，有影響周邊房價嗎？"
SUBTITLE = "桃園機場捷運 A10–A21 站｜115-1 計量方法選論 第四組"

# 首頁的一句結論。請組員改成自己的話。
CONCLUSION = "在可分析的 3 站，沒有找到通車明顯影響周邊住宅單價的證據。"
CONCLUSION_NOTE = "這不等於證明「沒有影響」：通車前的合成單價大多貼得不夠準，看不出來的影響仍可能存在。"

STATIONS = ["A10", "A11", "A12", "A13", "A14a", "A15", "A16", "A17", "A18", "A19", "A20", "A21"]
ANALYZED = ["A17", "A19", "A21"]             # 步行 1,000 公尺（主要結果）
WALK_LIMITS = [1000, 1200]                   # 車站分析頁可以切換的步行距離
ANALYZED_BY_WALK = {1000: ANALYZED, 1200: ["A17", "A18", "A19", "A21"]}
EDA_STATIONS = ["A17", "A18", "A19", "A21"]   # 資料探索頁可以選的站；其他站交易太少
POOLS = ["全桃園", "10 公里內", "8 公里內"]
METHOD = "平移"                # 網頁只畫平移版；原本版寫在表格下方的註解

# 介面用紫色；資料的顏色和介面分開
PURPLE = "#3C3489"
PURPLE_MID = "#534AB7"
PURPLE_LIGHT = "#EEEDFE"
INK = "#26243a"
MUTED = "#5f5e6e"
GRID = "#e8e7ee"

REAL = "#e07020"               # 真實單價：橘
SYNTHETIC = "#0f7a5c"          # 合成單價（平移）：綠，另加虛線區分
TREAT = "#bd4135"              # DiD 處理組：紅
GAP_ZONE = "#daba74"           # DiD 間隔區：沙黃
CONTROL = "#217d95"            # DiD 對照組：藍綠

MAP_CENTER = (25.03, 121.22)
# 國土測繪中心的灰階電子地圖，不需要金鑰。OpenStreetMap 的圖磚在 Codespace 會被擋（403）
BASEMAP_URL = "https://wmts.nlsc.gov.tw/wmts/EMAP01/default/GoogleMapsCompatible/{z}/{y}/{x}"
BASEMAP_CREDIT = "底圖：內政部國土測繪中心｜車站：© OpenStreetMap contributors"
