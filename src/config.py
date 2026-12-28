"""集中放設定：路徑、文字、顏色。要改網頁文字或配色，先看這裡。"""

from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

SITE_NAME = ("機捷房價", "實驗室")             # 網站名稱；第二段用紫色
SITE_TOPIC = "桃園機場捷運 A10–A21 站｜學生作業，非官方網站"
TITLE = "機場捷運通車，有影響周邊房價嗎？"
SUBTITLE = "桃園機場捷運 A10–A21 站｜115-1 計量方法選論 第四組"

# 首頁的一句結論。請組員改成自己的話。
CONCLUSION = "在可分析的 4 站（A17、A18、A19、A21），沒有找到通車明顯影響周邊住宅單價的證據。"
CONCLUSION_NOTE = ("這不等於證明沒有影響。A17、A18、A19 的合成單價，在通車前大多貼得不夠準，看不出來的影響仍可能存在。"
                   "步行範圍縮到 1,000 公尺時，A21 的 p 值最小是 0.08，也沒有達到 0.05。")

STATIONS = ["A10", "A11", "A12", "A13", "A14a", "A15", "A16", "A17", "A18", "A19", "A20", "A21"]
# 中文站名，依桃園捷運系統路線圖
STATION_NAMES = {"A10": "山鼻", "A11": "坑口", "A12": "機場第一航廈", "A13": "機場第二航廈", "A14a": "機場旅館", "A15": "大園",
                 "A16": "橫山", "A17": "領航", "A18": "高鐵桃園站", "A19": "桃園體育園區", "A20": "興南", "A21": "環北"}
FULL_NAMES = {code: f"{code} {name}" for code, name in STATION_NAMES.items()}      # 例如「A17 領航」
MAIN_WALK = 1200                             # 主分析的步行距離（公尺）
CHECK_WALK = 1000                            # 範圍比較用的步行距離（公尺）
WALK_LIMITS = [MAIN_WALK, CHECK_WALK]        # 車站分析頁可以切換的步行距離
ANALYZED = ["A17", "A18", "A19", "A21"]      # 主要距離下，每季交易都足夠的站
ANALYZED_BY_WALK = {MAIN_WALK: ANALYZED, CHECK_WALK: ["A17", "A19", "A21"]}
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

REAL = "#e07020"               # 實際單價：橘
SYNTHETIC = "#0f7a5c"          # 合成單價（平移）：綠，另加虛線區分
TREAT = "#bd4135"              # DiD 處理組：紅
GAP_ZONE = "#daba74"           # DiD 間隔區：沙黃
CONTROL = "#217d95"            # DiD 對照組：藍綠

MAP_CENTER = (25.03, 121.22)
# 國土測繪中心的灰階電子地圖，不需要金鑰。OpenStreetMap 的圖磚在 Codespace 會被擋（403）
BASEMAP_URL = "https://wmts.nlsc.gov.tw/wmts/EMAP01/default/GoogleMapsCompatible/{z}/{y}/{x}"
BASEMAP_CREDIT = "底圖：內政部國土測繪中心｜車站：© OpenStreetMap contributors"
