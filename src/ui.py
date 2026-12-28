"""Solara 介面：六個分頁。數字都從 data/ 讀取或即時計算，不寫死在這裡。"""

import base64
import html
from pathlib import Path

import solara
import solara.lab

from . import charts, data, did, maps
from .editorial import cover_photo, study_area_map
from .config import (ANALYZED, ANALYZED_BY_WALK, BACKGROUND, CHECK_WALK, CONCLUSION, CONCLUSION_NOTE, CONTROL, EDA_STATIONS, FULL_NAMES, FULL_TITLE,
                     GAP_ZONE, INK, MAIN_WALK, MEMBERS, MUTED, POLICY, POOLS, PURPLE, PURPLE_LIGHT, QUESTION, QUESTION_NOTE,
                     PURPLE_MID, SITE_NAME, SITE_TOPIC, STATION_NAMES, STATIONS, SUBTITLE, TITLE, TREAT, WALK_LIMITS, WORK)

TAB_NAMES = ["研究總覽", "資料探索", "DiD 檢查", "車站分析", "結果與解讀", "限制與結論"]
EDA_TAB, DID_TAB, STATION_TAB, RESULT_TAB, LIMIT_TAB = 1, 2, 3, 4, 5

# 使用者的選擇。這些值一改，用到它們的畫面就會更新。
tab = solara.reactive(0)
station = solara.reactive("A21")
eda_station = solara.reactive("A17")
eda_mix = solara.reactive("屋齡")               # 組成圖要看「屋齡」或「建物型態」
WALK_OPTIONS = list(range(500, 1501, 100))      # 熱度圖拉桿，和 data/15_ 的距離相同
eda_walk = solara.reactive(MAIN_WALK)
pool = solara.reactive("全桃園")
cell = solara.reactive(None)
walk_limit = solara.reactive(MAIN_WALK)
DID_DEFAULT = (MAIN_WALK, 1300, 2500)           # DiD 預設距離：處理組上限、對照組起點、對照組上限
treat_max = solara.reactive(DID_DEFAULT[0])
control_min = solara.reactive(DID_DEFAULT[1])
control_max = solara.reactive(DID_DEFAULT[2])
map_year = solara.reactive(2019)

CSS = f"""
.topbar {{ width: 100%; background: white; border-bottom: 1px solid #e3e1ec; }}
.topbar-inner {{ max-width: 1320px; margin: 0 auto; padding: 6px 20px; box-sizing: border-box; display: flex; align-items: center; justify-content: space-between; gap: 8px 24px; }}
.brand {{ display: flex; align-items: center; gap: 11px; white-space: nowrap; color: {INK}; }}
.brand img {{ width: 54px; height: auto; flex: none; }}
.brand .name {{ font-size: 21px; font-weight: 700; line-height: 1.2; }}
.brand .name span {{ color: {PURPLE_MID}; }}
.brand .topic {{ font-size: 12px; line-height: 1.3; color: {MUTED}; }}
.topbar .menu {{ min-width: 0; }}
.topbar .v-tab {{ font-size: 15px; min-width: 0; padding: 0 16px; }}
.page {{ max-width: 1320px; margin: 0 auto !important; align-self: center; padding: 18px 20px 40px; box-sizing: border-box; width: 100%; color: {INK}; }}
.hero {{ background: {PURPLE}; color: white; border-radius: 5px; padding: 22px 26px; }}
.hero h1 {{ font-size: 26px; line-height: 1.35; margin: 0 0 4px; }}
.hero .sub {{ opacity: .85; font-size: 14px; }}
.hero .answer {{ font-size: 19px; font-weight: 600; line-height: 1.6; margin-top: 14px; }}
.hero .note {{ font-size: 14px; line-height: 1.7; opacity: .92; }}
.section {{ border: 1px solid #dddbe8; border-radius: 5px; background: white; padding: 14px 16px; box-sizing: border-box; min-width: 0; }}      /* 每一段都用同一種外框 */
.page h2 {{ font-size: 18px; margin: 0 0 4px; line-height: 1.4; }}
.hint {{ color: {MUTED}; font-size: 13px; line-height: 1.65; margin: 0; }}
.body {{ font-size: 15px; line-height: 1.8; margin: 0; }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; }}
.card {{ border: 1px solid #dddbe8; border-radius: 5px; padding: 12px 16px; background: white; }}
.card .label {{ color: {MUTED}; font-size: 13px; }}
.card .value {{ font-size: 26px; font-weight: 700; line-height: 1.35; }}
.price .label {{ color: {MUTED}; font-size: 13px; }}
.price .value {{ font-size: 24px; font-weight: 700; line-height: 1.35; }}
.half {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
.warn {{ border: 1px solid #d9b46a; background: #fffaf0; padding: 8px 12px; border-radius: 5px; font-size: 14px; line-height: 1.7; }}
.verdict {{ font-size: 15px; line-height: 1.75; }}
.two-line {{ height: 46px !important; min-width: 56px !important; padding: 0 10px !important; }}
.two-line .v-btn__content {{ display: block; line-height: 1.25; }}
.two-line small {{ display: block; font-size: 11px; font-weight: 400; color: {MUTED}; }}
.route-layout {{ display: grid; grid-template-columns: 94px minmax(0, 1fr); gap: 8px; }}
.route {{ position: relative; display: flex; flex-direction: column; gap: 4px; align-self: start; }}      /* 站距固定，選哪一站路線都一樣長 */
.route::before {{ content: ""; position: absolute; left: 8px; top: 19px; bottom: 19px; width: 4px; background: {PURPLE_MID}; opacity: .4; }}
.route .stop {{ position: relative; justify-content: flex-start !important; min-width: 0 !important; width: 100%; height: 38px !important; padding: 0 0 0 24px !important; font-size: 13px; color: {MUTED} !important; }}
.route .stop .v-btn__content {{ display: block; text-align: left; line-height: 1.25; }}
.route .stop small {{ display: block; font-size: 11px; font-weight: 400; }}
.route .stop::after {{ content: ""; position: absolute; left: 5px; top: 14px; width: 10px; height: 10px; border-radius: 50%; background: #b9b7c6; border: none !important; box-shadow: 0 0 0 2px white; opacity: 1; }}
.route .usable {{ color: {PURPLE} !important; font-weight: 700; }}
.route .usable::after {{ background: {PURPLE_MID}; }}
.route .current {{ background: {PURPLE_LIGHT}; font-weight: 700; }}
.route .current::after {{ left: 2px; top: 11px; width: 16px; height: 16px; }}
.route .current.usable::after {{ background: {PURPLE}; }}
.route-side, .options {{ min-width: 0; }}
.options .v-btn {{ width: 100%; justify-content: flex-start !important; padding: 0 10px !important; }}
.numbers {{ font-size: 13px; line-height: 1.5; border-top: 1px solid #c9c6d6; padding: 8px 0 0; margin-top: 6px; }}
.numbers strong {{ display: block; font-size: 18px; line-height: 1.3; }}
.numbers div {{ margin-top: 4px; }}
.next-check {{ border-top: 1px solid #eceaf3; padding-top: 12px; margin-top: 6px; }}
.matrix {{ display: grid; grid-template-columns: 56px repeat(3, minmax(0, 1fr)); gap: 6px; align-items: stretch; }}
.matrix .head {{ font-size: 13px; color: {MUTED}; text-align: center; align-self: center; }}
.matrix .v-btn {{ height: auto !important; padding: 8px 4px !important; text-transform: none; letter-spacing: 0; white-space: normal; }}
.matrix .v-btn__content {{ white-space: pre-line; line-height: 1.5; font-size: 13px; flex: 1 1 auto; }}
table.plain {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
table.plain th {{ text-align: left; background: {PURPLE_LIGHT}; padding: 7px 10px; }}
table.plain td {{ border-bottom: 1px solid #eceaf3; padding: 7px 10px; }}
table.plain .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.swatch {{ display: inline-block; width: 13px; height: 13px; border-radius: 3px; margin: 0 5px 0 14px; vertical-align: -2px; }}
.wide {{ overflow-x: auto; }}
.wide > * {{ min-width: 820px; }}
.slider-label {{ font-size: 14px; margin-bottom: -10px; }}
.side-layout {{ display: grid; grid-template-columns: 250px minmax(0, 1fr); gap: 14px; align-items: start; }}
.side {{ position: sticky; top: 12px; max-height: calc(100vh - 24px); overflow-y: auto; }}
.steps, .steps > *, .steps .half > * {{ min-width: 0; }}
.count-slider {{ max-width: 460px; margin-top: 8px; }}
.price-age {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.9fr); gap: 28px; }}
.pair {{ display: grid; gap: 12px; }}
.wide.stats > * {{ min-width: 560px; }}
.wide.sites > * {{ min-width: 0; }}
.sites table.plain th, .sites table.plain td {{ padding: 7px 8px; word-break: keep-all; }}
.sites table.plain td {{ white-space: nowrap; }}
.modebar {{ display: none !important; }}
.leaflet-div-icon {{ background: transparent !important; border: none !important; }}
.v-tab, .page .v-btn {{ text-transform: none !important; letter-spacing: 0 !important; }}
.page ol, .page ul {{ padding-left: 24px !important; }}
@media (max-width: 860px) {{
  .topbar-inner {{ flex-direction: column; align-items: stretch; padding: 10px 14px 0; }}
  .topbar .v-tab {{ padding: 0 12px; }}
  .half, .side-layout, .price-age {{ grid-template-columns: minmax(0, 1fr); }}
  .side {{ position: static; max-height: none; }}
  .route-layout {{ grid-template-columns: minmax(0, 1fr); }}
  .route {{ flex-direction: row; flex-wrap: wrap; justify-content: flex-start; gap: 4px; }}
  .route::before {{ display: none; }}
  .route .stop {{ width: 96px; }}
}}
"""


# ---------- 小元件 ----------

def show_html(text, classes=()):
    solara.HTML(tag="div", unsafe_innerHTML=text, classes=list(classes))


def page_intro(index, label, title, description):
    """每一頁最上面的大標題。description 是本專案寫好的 HTML 說明。"""
    show_html(f"<div class='page-index'><span>{index}</span> / {label}</div>"
              f"<h1>{html.escape(title)}</h1><p class='body'>{description}</p>", ["page-intro"])


def heading(title, hint=""):
    show_html(f"<h2>{html.escape(title)}</h2>" + (f"<p class='hint'>{hint}</p>" if hint else ""))


def cards(items):
    """結果頁研究數字卡：現有數值與說明，不額外計算。"""
    paths = [
        '<path d="M3 11 12 3l9 8v10h-6v-7H9v7H3z"/>',
        '<rect x="5" y="3" width="14" height="14" rx="3"/><path d="M5 10h14M8 21l3-4m5 4-3-4"/><circle cx="8.5" cy="14" r=".7"/><circle cx="15.5" cy="14" r=".7"/>',
        '<path d="m12 3 10 5-10 5L2 8zM2 13l10 5 10-5M2 18l10 5 10-5"/>',
        '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18M7 14h1m4 0h1m4 0h1M7 18h1m4 0h1m4 0h1"/>',
    ]
    entries = []
    for (label, value, hint), path in zip(items, paths):
        icon = f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{path}</svg>'
        entries.append(f"<div class='card'><div class='stat-icon'>{icon}</div><div class='card-copy'><div class='value'>{value}</div><div class='label'>{label}</div><div class='hint'>{hint}</div></div></div>")
    show_html("<div class='findings-heading'><h2>研究主要發現</h2>"
              f"<div><div class='answer'>{CONCLUSION}</div><div class='note'>{CONCLUSION_NOTE}</div></div></div>"
              f"<div class='cards'>{''.join(entries)}</div>", ["findings-band"])


def plain_table(headers, rows, number_columns=()):
    """簡單的 HTML 表格。number_columns 是要靠右對齊的欄位位置。"""
    css = lambda i: " class='num'" if i in number_columns else ""
    head = "".join(f"<th{css(i)}>{html.escape(str(h))}</th>" for i, h in enumerate(headers))
    body = "".join("<tr>" + "".join(f"<td{css(i)}>{html.escape(str(v))}</td>" for i, v in enumerate(row)) + "</tr>"
                   for row in rows)
    show_html(f"<table class='plain'><tr>{head}</tr>{body}</table>")


def error_text(value):
    """通車前誤差；很小時不寫成 0.0%，免得以為完全相同。"""
    return "< 0.1%" if value < 0.05 else f"{value:.1f}%"


def signed(value):
    """加上正負號；四捨五入後是 0 就不加。"""
    return "0.0%" if abs(value) < 0.05 else f"{value:+.1f}%".replace("-", "−")


def choose(new_station=None, new_pool=None, new_walk=None):
    """換車站、捐贈池或步行距離時，清掉之前點選的格子。"""
    cell.set(None)
    if new_walk:
        walk_limit.set(new_walk)
    if new_station:
        station.set(new_station)
    if new_pool:
        pool.set(new_pool)


def open_station(name):
    """從別的分頁切到車站分析，並選好那一站。"""
    choose(new_station=name)
    tab.set(STATION_TAB)


# ---------- 第 1 頁：研究總覽 ----------

def member_lines():
    """封面的組員名單。有填分工才顯示分工。"""
    return "".join(f"<li><b>{html.escape(name)}</b><span>{number}</span>" + (f"<i>{html.escape(work)}</i>" if work else "") + "</li>"
                   for number, name, work in MEMBERS)


def timeline_list(events):
    """手機看的時間軸：由上到下的清單。"""
    return "".join(f"<li class='{'policy' if row['類別'] == '房市制度' else 'metro'}'><b>{row['日期文字']}</b> {html.escape(row['短標題'])}</li>"
                   for _, row in events.iterrows())


def swatch(color, name, first=False):
    """圖例的一格。"""
    return f"<span class='swatch' style='background:{color};{'margin-left:0' if first else ''}'></span>{name}"


def design_rows():
    """因果問題的四個定義：處理、結果、對照組和假設。"""
    return [
        ("處理", f"2017 年 3 月 2 日 A1–A21 正式通車。處理組是車站步行 {MAIN_WALK:,} 公尺內的住宅交易。"),
        ("結果", "每季住宅單價（萬元／坪），先扣除屋齡、面積、車位、建物型態等差異。"),
        ("對照組", f"DiD 用步行 {DID_DEFAULT[1]:,}–{DID_DEFAULT[2]:,} 公尺的交易；SCM 用沒有捷運的 1 公里網格（捐贈池）。"),
        ("依賴的假設", "DiD：沒有通車時，兩組走勢會平行。SCM：通車前貼近，沒有通車時也會繼續貼近。"),
    ]


SOURCES = [
    ("桃園市實價登錄", "2014Q3–2019Q3",
     ["通車前：2014Q3–2016Q4（10 季）", "過渡期：2017Q1，不分析", "通車後：2017Q2–2019Q3（10 季）", "下載 103S3–108S4 登記季別的買賣資料"],
     "<a href='https://plvr.land.moi.gov.tw/DownloadOpenData' target='_blank'>內政部不動產成交案件實際資訊資料供應系統</a>"),
    ("桃園市步行路網", "2014–2019 年，每年年底",
     ["DiD：用交易當年年底的路網", "SCM：固定用 2016 年底的路網", "用 Python 套件 OSMnx 2.2.0 取得（Boeing, 2025）"],
     "<a href='https://www.openstreetmap.org/copyright' target='_blank'>© OpenStreetMap contributors</a>"),
    ("車站與行政區圖資", "A10–A21 共 12 站、13 個行政區",
     ["機場捷運線位與站點：OpenStreetMap", "臺鐵與高鐵線位：交通部 GIS-T", "行政區界：鄉鎮市區界線（1140318 版）", "高程：2025 年版 20 公尺網格數值地形模型"],
     "<a href='https://www.openstreetmap.org/copyright' target='_blank'>© OpenStreetMap contributors</a>、交通部、"
     "<a href='https://data.gov.tw/dataset/7441' target='_blank'>內政部國土測繪中心</a>、內政部地政司"),
]


@solara.component
def OverviewPage():
    events = data.table("19_事件時間軸.csv")
    show_html(f"<figure class='hero-art'>{cover_photo()}</figure>"
              f"<div class='hero-copy'><div class='hero-tag'>115-1 計量方法選論 / 第四組期末報告</div>"
              f"<h1>機場捷運通車，<br>有影響周邊房價嗎？</h1>"
              f"<div class='sub'>{FULL_TITLE}</div><ul class='members'>{member_lines()}</ul></div>"
              f"<span class='photo-credit'>AI 生成情境示意，非實地攝影</span>", ["hero"])
    with solara.Column(classes=["home-body"], gap="20px"):
        with solara.Div(classes=["half", "background-grid"]):
            with solara.Column(classes=["section"], gap="12px"):
                heading("研究背景與問題")
                show_html("<ul class='body'>" + "".join(f"<li>{line}</li>" for line in BACKGROUND) + "</ul>")
                show_html(f"<div class='question-label'>研究問題</div><p>{QUESTION}</p><div class='question-note'>{QUESTION_NOTE}</div>", ["question"])
                show_html("<table class='plain design'>" + "".join(f"<tr><th>{name}</th><td>{text}</td></tr>" for name, text in design_rows()) + "</table>")
            with solara.Column(classes=["section"], gap="8px"):
                heading("研究區：桃園市與 A10–A21 站")
                show_html(study_area_map())
                show_html("<p class='hint'>資料來源｜高程：內政部地政司 2025 年版全臺灣 20 公尺網格數值地形模型。行政界線：內政部國土測繪中心鄉鎮市區界線。"
                          "臺鐵與高鐵線位：交通部 GIS-T。桃園機場捷運線位及站點：© OpenStreetMap contributors（ODbL，"
                          "<a href='https://www.openstreetmap.org/copyright' target='_blank'>www.openstreetmap.org/copyright</a>）。本研究整理繪製。</p>")

        with solara.Column(classes=["section"], gap="8px"):
            heading("機場捷運與房市制度時間軸", "1995–2023 年。上方是機場捷運，下方是房市制度；滑鼠移到圓點上，可以看完整事件和來源。")
            with solara.Div(classes=["timeline-wide"]):
                solara.FigurePlotly(charts.timeline_chart(events), dependencies=[])
            show_html(f"<ol>{timeline_list(events)}</ol>", ["timeline-list"])
            show_html(swatch(PURPLE_MID, "機場捷運", True) + swatch(POLICY, "房市制度")
                      + "".join(swatch(color, f"{name}{'（不分析）' if name == '過渡期' else ''}") for name, _, _, color in charts.PERIODS), ["hint"])
            show_html("<p class='hint'>研究期間也有房貸管制和房地合一稅的變動。這些制度會影響整個市場，所以要和沒有捷運的地方比較，不能只看車站周邊的前後變化。</p>")

        with solara.Column(classes=["section"], gap="12px"):
            heading("資料來源")
            show_html("".join(f"<div class='source'><h3>{title}</h3><div class='when'>{when}</div><ul>{''.join(f'<li>{line}</li>' for line in lines)}</ul>"
                              f"<div class='hint'>來源：{link}</div></div>" for title, when, lines, link in SOURCES), ["sources"])

        with solara.Column(classes=["section"], gap="12px"):
            steps = data.table("10_資料處理筆數.csv")
            first, last = steps["剩餘筆數"].iloc[0], steps["剩餘筆數"].iloc[-1]
            heading("清理前後筆數變化", f"從 {first:,} 筆原始資料，留下 {last:,} 筆住宅交易（{100 * last / first:.1f}%）。")
            with solara.Div(classes=["half", "cleaning-grid"]):
                plain_table(["步驟", "排除（筆）", "剩餘（筆）"],
                            [(r["步驟"], f"{r['排除筆數']:,}" if r["排除筆數"] else "—", f"{r['剩餘筆數']:,}") for _, r in steps.iterrows()],
                            number_columns=(1, 2))
                with solara.Column(gap="4px"):
                    show_html("<b>每月交易筆數</b>（2013 年 1 月至 2019 年 10 月）", ["hint"])
                    solara.FigurePlotly(charts.monthly_chart(data.table("19_每月交易筆數.csv")), dependencies=[])
                    show_html("<p class='hint'>這是「排除日期缺值」後的筆數，還沒有排除預售屋、定位失敗和非住宅用途。2013 年以前的 968 筆沒有畫出來。</p>")

        with solara.Column(classes=["section"], gap="12px"):
            heading("研究方法")
            with solara.Column(classes=["workflow"], gap="6px"):
                solara.Button("01　資料探索", outlined=True, color="primary", on_click=lambda: tab.set(EDA_TAB))
                solara.Button("02　DiD 檢查", outlined=True, color="primary", on_click=lambda: tab.set(DID_TAB))
                solara.Button("03　合成控制法", outlined=True, color="primary", on_click=lambda: tab.set(STATION_TAB))
            show_html("<ol class='body'>"
                      f"<li><b>DiD 平行趨勢檢查</b>：比較步行 {MAIN_WALK:,} 公尺內與外圍對照區在通車前的住宅單價走勢。</li>"
                      f"<li><b>合成控制法（SCM）逐站分析</b>：以固定的 2016 年底步行路網界定各站步行 {MAIN_WALK:,} 公尺範圍，將全桃園捐贈池的網格加權，使合成單價盡量貼近各站通車前的走勢。</li>"
                      "<li><b>結果解讀</b>：比較通車後的實際與合成單價，並搭配通車前擬合與安慰劑檢定判讀。</li>"
                      f"<li><b>範圍比較</b>：保留步行 {CHECK_WALK:,} 公尺的 SCM 結果，觀察範圍改變後的交易筆數、擬合程度及通車後價差。</li></ol>")

        with solara.Column(classes=["section"], gap="12px"):
            heading("小組分工")
            plain_table(["部分", "負責", "協助"], [(part, lead, helper or "—") for part, lead, helper in WORK])


# ---------- 第 2 頁：資料探索 ----------

STATS_ROWS = [("筆數", "筆數", "{:,.0f}"), ("單價中位數（萬元／坪）", "單價中位數_萬元坪", "{:.1f}"),
              ("單價標準差（萬元／坪）", "單價標準差_萬元坪", "{:.1f}"), ("面積中位數（坪）", "面積中位數_坪", "{:.1f}"),
              ("屋齡中位數（年）", "屋齡中位數_年", "{:.0f}"), ("含車位（%）", "含車位_%", "{:.0f}")]


@solara.component
def WalkSlider():
    """熱度圖的步行距離。"""
    with solara.Column(gap="6px", classes=["count-slider"]):
        show_html(f"<b>車站周邊：步行 {eda_walk.value:,} 公尺內</b>", ["slider-label"])
        solara.SliderInt("", value=eda_walk.value, min=WALK_OPTIONS[0], max=WALK_OPTIONS[-1], step=100,
                         on_value=eda_walk.set, thumb_label=False)


def count_note(counts, enough):
    """熱度圖下面的一段答案。過渡期 2017Q1 不算。"""
    need = data.info()["每季最少筆數"]
    quarters = did.EVENT_QUARTERS
    text = f"<b>步行 {eda_walk.value:,} 公尺內，" + (f"{'、'.join(enough)} 每季都有 {need} 筆以上，筆數足夠。" if enough else "沒有車站每季都夠。") + "</b>"
    short = counts[quarters] < need
    almost = [f"{name} 只有 {short.columns[short.loc[name]][0]}（{counts.at[name, short.columns[short.loc[name]][0]]} 筆）不夠"
              for name in counts.index if short.loc[name].sum() == 1]
    if almost:
        text += "；".join(almost) + "。"
    role = {MAIN_WALK: "這是主分析用的距離。", CHECK_WALK: "這是範圍比較用的距離，不是主分析。"}
    return text + "<br>" + role.get(eda_walk.value, f"這個距離只供探索，沒有拿來分析。主分析用 {MAIN_WALK:,} 公尺，範圍比較用 {CHECK_WALK:,} 公尺。")


def price_change(label, before, after):
    """通車前後的單價中位數，用大字顯示。"""
    return (f"<div class='price'><div class='label'>{label}</div><div class='value'>{before:.1f} → {after:.1f}</div>"
            f"<div class='hint'>通車後 {signed(100 * (after / before - 1))}</div></div>")


def mix_note(shares, name, kind):
    """組成圖上方的一句重點，和下方的說明。"""
    table = shares.set_index(["比較組", "時期"])
    if kind == "屋齡":
        young = table["未滿3年"]
        return (f"{name} 屋齡未滿 3 年的交易，從 {young[(name, '通車前')]:.0f}% 變成 {young[(name, '通車後')]:.0f}%。",
                "新屋通常比較貴。「未滿 3 年」包含交易時還沒完工的房子；比例的分母包含屋齡不明的交易。")
    types = table[list(charts.TYPE_COLORS)].astype(float)
    most = lambda group: f"{types.loc[(group, '通車前')].idxmax()}（{types.loc[(group, '通車前')].max():.0f}%）"
    return (f"通車前賣最多的型態：{name} 是{most(name)}，捐贈池是{most('捐贈池')}。",
            "分類依實價登錄：住宅大樓 11 層以上、華廈 10 層以下，都有電梯；公寓 5 樓以下，沒有電梯；套房是 1 房 1 廳 1 衛。")


@solara.component
def EdaPage():
    page_intro("01", "資料探索 / DATA", "交易資料概況", "這一頁只描述資料，說明哪些站可以分析、為什麼要先調整單價。<b>通車前後的不同，不能直接當成捷運的影響。</b>")
    counts = data.walk_counts(eda_walk.value)
    enough = data.enough_stations(counts)
    with solara.Column(classes=["section"], gap="6px"):
        heading("各站每季交易筆數", "每格是那一季的住宅交易筆數，每筆交易只算給最近的車站。除了過渡期，每一季都有 5 筆以上的站用粗體。拉動距離，筆數會重新計算。")
        WalkSlider()
        with solara.Div(classes=["wide"]):
            solara.FigurePlotly(charts.count_heatmap(counts, enough),
                                dependencies=[eda_walk.value])
        show_html("".join(f"<span class='swatch' style='background:{color};border:1px solid #d0cfda;box-sizing:border-box;"
                          f"{'margin-left:0' if low == 0 else ''}'></span>{name}" for low, name, color in charts.COUNT_LEVELS)
                  + f"<span class='swatch' style='background:{charts.TRANSITION_COLOR}'></span>過渡期，不分析", ["hint"])
        show_html(count_note(counts, enough), ["verdict"])
        show_html("<p class='hint'>距離用 2016 年底路網計算，和車站分析頁相同。</p>")

    with solara.Column(classes=["section"], gap="8px"):
        heading("各站步行範圍內的住宅交易", "單位：筆，不含 2017Q1。每一季都要有 5 筆以上才分析。")
        sites, check = data.site_counts(), data.site_counts(CHECK_WALK)
        with solara.Div(classes=["wide", "sites"]):
            plain_table(["車站", "行政區", f"{MAIN_WALK:,} 公尺", "最少一季", "可分析", f"{CHECK_WALK:,} 公尺", "最少一季", "可分析"],
                        [(FULL_NAMES[name], r["行政區"], f"{r['合計_不含2017Q1']:,}", r["最少一季"], r["可分析"],
                          f"{check.at[name, '合計_不含2017Q1']:,}", check.at[name, "最少一季"], check.at[name, "可分析"])
                         for name, r in sites.iterrows()], number_columns=(2, 3, 5, 6))

    name = eda_station.value
    stats = data.table("14_敘述統計.csv").set_index(["比較組", "時期"])
    shares = data.table("14_屋齡型態組成.csv")
    young = shares.set_index(["比較組", "時期"])["未滿3年"]
    price = stats["單價中位數_萬元坪"]
    columns = [(name, "通車前"), (name, "通車後"), ("捐贈池", "通車前"), ("捐贈池", "通車後")]
    with solara.Column(classes=["section"], gap="14px"):
        with solara.Row(gap="12px", style={"align-items": "center", "flex-wrap": "wrap"}):
            show_html("<h2>選一站，比較通車前後</h2>")
            with solara.ToggleButtonsSingle(value=name, on_value=eda_station.set, classes=["choices"]):
                for option in EDA_STATIONS:
                    with solara.Button(value=option, text=True, classes=["choice", "two-line"]):
                        solara.HTML(tag="div", unsafe_innerHTML=f"{option}<small>{STATION_NAMES[option]}</small>")
        show_html(f"<p class='hint'>固定用步行 {MAIN_WALK:,} 公尺內的交易，不會隨上面的拉桿改變。通車前 2014Q3–2016Q4，通車後 2017Q2–2019Q3，不含 2017Q1。</p>")
        with solara.Div(classes=["price-age"]):
            with solara.Column(gap="8px"):
                heading("單價中位數", "萬元／坪，名目價格。")
                show_html(price_change(f"{name} 周邊", price[(name, "通車前")], price[(name, "通車後")])
                          + price_change("捐贈池", price[("捐贈池", "通車前")], price[("捐贈池", "通車後")]), ["pair"])
                show_html(f"<p class='hint'><b>捐贈池</b>是桃園市內不碰到車站步行範圍、交易夠多的 1 公里網格，共 {data.donor_count()} 格。</p>")
            with solara.Column(gap="8px"):
                kind = eda_mix.value
                finding, note = mix_note(shares, name, kind)
                heading("通車前後賣的房子一樣嗎？", finding)
                with solara.ToggleButtonsSingle(value=kind, on_value=eda_mix.set, classes=["choices"]):
                    for option in charts.MIX_COLORS:
                        solara.Button(option, value=option, text=True, classes=["choice"])
                solara.FigurePlotly(charts.mix_chart(shares, name, kind), dependencies=[name, kind])
                show_html(f"<p class='hint'>{note}</p>")
        show_html("<b>其他特徵</b>", ["hint", "next-check"])
        with solara.Div(classes=["wide", "stats"]):
            plain_table(["", f"{name} 通車前", f"{name} 通車後", "捐贈池 通車前", "捐贈池 通車後"],
                        [[label] + [style.format(stats.at[key, field]) for key in columns] for label, field, style in STATS_ROWS],
                        number_columns=(1, 2, 3, 4))
        show_html("<p class='hint'>單價還沒有扣除屋況差異。屋齡用年份相減，是約略值。</p>")

    with solara.Column(classes=["section", "closing"], gap="10px"):
        heading("比較前要先扣除房屋差異")
        show_html(f"<p class='body'>通車前後賣的房子可能很不一樣，例如 A17 未滿 3 年的交易從 {young[('A17', '通車前')]:.0f}% 變成 {young[('A17', '通車後')]:.0f}%。"
                  "直接比單價，會把房子的差異也算進去。後面的 DiD 和 SCM，都先扣除屋齡、面積、車位和建物型態等差異。</p>")
        with solara.Row():
            solara.Button("看 DiD 檢查", color="primary", on_click=lambda: tab.set(DID_TAB))


# ---------- 第 4 頁：車站分析 ----------

@solara.component
def StationLine():
    """直式路線圖：由北到南 12 站，點站名就切換。灰色是交易不足的站。"""
    with solara.Div(classes=["route"]):
        for name in STATIONS:
            look = ["stop"]
            if name in ANALYZED_BY_WALK[walk_limit.value]:
                look.append("usable")
            if name == station.value:
                look.append("current")
            with solara.Button(on_click=lambda name=name: choose(new_station=name), text=True, small=True, classes=look):
                solara.HTML(tag="div", unsafe_innerHTML=f"{name}<small>{STATION_NAMES[name]}</small>")


@solara.component
def OptionList(title, options, value, on_pick):
    """左欄的直排選項。options 是 (值, 顯示文字) 的清單。"""
    show_html(title, ["hint"])
    with solara.Column(gap="4px", classes=["options"]):
        for option, label in options:
            solara.Button(label, on_click=lambda option=option: on_pick(option), small=True, text=True,
                          classes=["choice", "picked"] if option == value else ["choice"])


def fit_note(row):
    """合成單價在通車前貼得準不準。"""
    error, usual = row["通車前誤差_%"], row["對照組一般誤差_%"]
    if row["提醒"] == "沒貼好":
        return (f"⚠ <b>沒貼好：</b>通車前平均差 {error:.1f}%，超過捐贈池網格的一般誤差（{usual:.1f}%）的 2 倍。"
                "合成單價沒有貼近實際單價，通車後的差距不可靠。")
    if row["提醒"] == "可能湊中":
        return (f"⚠ <b>可能湊中：</b>通車前誤差不到 1%。只有 10 季，卻有 {row['捐贈池格數']} 格可以挑，"
                "貼得太準可能是湊出來的，不代表比較可靠。")
    return f"通車前平均差 {error:.1f}%，沒有超過捐贈池網格的一般誤差（{usual:.1f}%）的 2 倍。"


def rank_note(row):
    """通車後的差距在所有格子裡排第幾。"""
    rank, total = row["MSPE比值名次"].split("/")
    return (f"把「通車後的差距」除以「通車前的誤差」（MSPE 比值，兩者都先平方再平均），{row['車站']} 排第 <b>{rank}</b> 名，共 {total} 個，第 1 名最特別。"
            f"換算成 <b>p = {row['p值']:.2f}</b>，"
            + ("沒有達到 0.05，不能說通車有明顯影響。" if row["p值"] >= 0.05 else "低於 0.05，差距比多數捐贈池網格特別。"))


def station_summary(row):
    """這一站的結論：依目前選的捐贈池和其他捐贈池的結果組成。"""
    others = [data.result(walk_limit.value, row["車站"], name) for name in POOLS]
    p_values = [r["p值"] for r in others]
    warned = [name for name, r in zip(POOLS, others) if r["提醒"] != "無"]
    lines = [f"通車後的實際單價比合成單價平均{'高' if row['通車後差距_%'] > 0 else '低'} {abs(row['通車後差距_%']):.1f}%。"]
    if min(p_values) >= 0.05:
        lines.append(f"3 種捐贈池的 p 值是 {min(p_values):.2f}–{max(p_values):.2f}，都<b>沒有達到 0.05</b>，所以沒有找到通車明顯影響單價的證據。")
    else:
        lines.append(f"3 種捐贈池的 p 值是 {min(p_values):.2f}–{max(p_values):.2f}，結論會隨捐贈池改變。")
    if warned:
        where = "3 種捐贈池" if len(warned) == len(POOLS) else "、".join(warned)
        kinds = "或".join(f"「{kind}」" for kind in dict.fromkeys(r["提醒"] for r in others if r["提醒"] != "無"))
        lines.append(f"{where}都有{kinds}的提醒，要保守解讀。" if len(warned) > 1 else f"{where}有{kinds}的提醒，要保守解讀。")
    lines.append("沒有找到證據，<b>不等於證明沒有影響</b>。")
    return "<ul class='body'>" + "".join(f"<li>{line}</li>" for line in lines) + "</ul>"


@solara.component
def CellInfo():
    """點選網格後，顯示那一格的資料。"""
    if cell.value is None:
        show_html("<p class='hint'>綠色越深，代表在合成單價裡占的比例越高。點任一格看內容，點車站就切換。</p>")
        return
    features = data.layer(data.walk_file("網格.geojson", walk_limit.value))["features"]
    info = next(f["properties"] for f in features if f["properties"]["範圍編號"] == cell.value)
    weights = data.pick("合成權重.csv", walk_limit.value, station.value, pool.value).set_index("範圍編號")["權重_%"]
    used = f"占 {weights[cell.value]:.1f}%" if cell.value in weights.index else "沒有用到"
    show_html(f"<p class='hint'><b>{info['範圍編號']}</b>｜{info['行政區']}｜2014Q3–2019Q3 共 {info['總筆數']:,.0f} 筆（含 2017Q1）"
              f"｜距 {station.value} {info['到' + station.value + '_km']:.1f} 公里｜<b>{used}</b></p>")


@solara.component
def RobustTable():
    """可分析的站 × 3 種捐贈池，點一格就切換到那個結果。"""
    with solara.Div(classes=["matrix"]):
        show_html("", ["head"])
        for name in POOLS:
            show_html(name, ["head"])
        for site in ANALYZED_BY_WALK[walk_limit.value]:
            show_html(f"<b>{site}</b>", ["head"])
            for name in POOLS:
                row = data.result(walk_limit.value, site, name)
                active = (site, name) == (station.value, pool.value)
                label = f"{signed(row['通車後差距_%'])}，p = {row['p值']:.2f}\n誤差 {error_text(row['通車前誤差_%'])}　⚠ {row['提醒']}"
                solara.Button(label if row["提醒"] != "無" else label.split("　")[0], outlined=not active, color="primary",
                              on_click=lambda site=site, name=name: choose(site, name))


def compare_walks():
    """同一種捐贈池下，兩種步行距離的結果並排。"""
    rows = []
    for site in ANALYZED:
        line = [site]
        for walk in WALK_LIMITS:
            if site in ANALYZED_BY_WALK[walk]:
                row = data.result(walk, site, pool.value)
                line += [f"{data.site_counts(walk).at[site, '合計_不含2017Q1']:,}", error_text(row["通車前誤差_%"]),
                         signed(row["通車後差距_%"]), f"{row['p值']:.2f}"]
            else:
                line += [f"{data.site_counts(walk).at[site, '合計_不含2017Q1']:,}", "—", "—", "—"]
        rows.append(line)
    plain_table(["車站"] + [f"{walk:,} 公尺 {name}" for walk in WALK_LIMITS for name in ["筆數", "通車前誤差", "通車後差距", "p 值"]],
                rows, number_columns=range(1, 9))


@solara.component
def StationPage():
    walk = walk_limit.value
    usable = ANALYZED_BY_WALK[walk]
    can_use = station.value in usable
    page_intro("03", "車站分析 / SYNTHETIC CONTROL", "各站的單價，通車後變了嗎？", "用沒有捷運的 1 公里網格，混合出一個<b>「沒有通車的車站周邊」</b>，再和實際單價比較。")
    with solara.Div(classes=["side-layout"]):
        with solara.Column(classes=["section", "side"], gap="6px"):
            heading("選一站", "灰色的站交易不足")
            with solara.Div(classes=["route-layout"]):
                StationLine()
                with solara.Column(gap="6px", classes=["route-side"]):
                    OptionList("車站周邊（步行）", [(w, f"{w:,} 公尺") for w in WALK_LIMITS], walk, lambda w: choose(new_walk=w))
                    OptionList("捐贈池", [(name, name) for name in POOLS], pool.value, lambda name: choose(new_pool=name))
                    if can_use:
                        row = data.result(walk, station.value, pool.value)
                        show_html(f"<b>{station.value} 目前結果</b>"
                                  f"<div>通車前誤差<strong>{error_text(row['通車前誤差_%'])}</strong></div>"
                                  f"<div>通車後差距<strong>{signed(row['通車後差距_%'])}</strong></div>"
                                  f"<div>p 值<strong>{row['p值']:.2f}</strong></div>"
                                  + (f"<div>⚠ {row['提醒']}</div>" if row["提醒"] != "無" else ""), ["numbers"])
                    else:
                        show_html(f"<b>{station.value}</b><div>交易不足，<br>不能分析</div>", ["numbers"])

        with solara.Column(classes=["steps"], gap="14px"):
            if can_use:
                StationResult()
            else:
                row = data.site_counts(walk).loc[station.value]
                need = data.info()["每季最少筆數"]
                show_html(f"<b>{FULL_NAMES[station.value]}不能分析。</b>步行 {walk:,} 公尺內共有 {row['合計_不含2017Q1']:,} 筆住宅交易（不含 2017Q1），"
                          f"最少的一季只有 {row['最少一季']} 筆，不到每季 {need} 筆的標準。請改選 {'、'.join(usable)}。", ["warn"])
                if station.value in ANALYZED and walk != MAIN_WALK:
                    with solara.Row():
                        solara.Button(f"改用 {MAIN_WALK:,} 公尺看 {station.value}", color="primary", on_click=lambda: choose(new_walk=MAIN_WALK))


@solara.component
def StationResult():
    """可分析車站的合成來源、單價、安慰劑檢定、換條件後的結果和結論。"""
    walk = walk_limit.value
    row = data.result(walk, station.value, pool.value)
    series = data.pick("逐季單價.csv", walk, station.value, pool.value)
    placebo = data.pick("安慰劑差距.csv", walk, station.value, pool.value)
    keys = [walk, station.value, pool.value]
    with solara.Column(gap="14px"):
        with solara.Div(classes=["half"]):
            with solara.Column(classes=["section"], gap="8px"):
                heading(f"{FULL_NAMES[station.value]}的合成來源", f"{pool.value}共 {row['捐贈池格數']} 格可選，用到 {row['用到幾格']} 格。")
                maps.DonorMap(walk, station.value, pool.value, cell, lambda name: choose(new_station=name))
                CellInfo()
            with solara.Column(classes=["section"], gap="8px"):
                heading("實際單價與合成單價", "通車前兩條線越貼近，通車後的比較才越可信。灰帶是 2017Q1 過渡季，不分析。")
                solara.FigurePlotly(solara.use_memo(lambda: charts.price_chart(series), keys), dependencies=keys)
                show_html(fit_note(row), ["warn" if row["提醒"] != "無" else "verdict"])
                show_html("<p class='hint'>單價已扣除面積、車位、屋齡、建物型態的差異，是名目價格，沒有做物價平減。"
                          "合成單價採用「平移」做法：允許兩條線有固定的高低差，只比走勢。</p>")

        with solara.Column(classes=["section"], gap="8px"):
            heading("安慰劑檢定", "把捐贈池的每個網格也假裝成有捷運，做一次一樣的分析（灰線）。橘線混在灰線裡，就表示差距不特別。")
            solara.FigurePlotly(solara.use_memo(lambda: charts.placebo_chart(series, placebo, station.value), keys), dependencies=keys)
            show_html(rank_note(row), ["verdict"])
            show_html("<p class='hint'>虛線是捐贈池網格的第 5 和第 95 百分位，<b>不是信賴區間</b>。"
                      "超出圖框的捐贈池網格差距較大，沒有完整顯示。</p>")

        with solara.Column(classes=["section"], gap="8px"):
            heading("換條件後的結果")
            show_html(f"<b>換捐贈池</b>（步行 {walk:,} 公尺）<br>每格是通車後差距、p 值和通車前誤差。點一格就切換。", ["hint"])
            RobustTable()
            original = data.table(data.walk_file("結果總表.csv", walk)).query("做法 == '原本'")
            low, high = original["p值"].min(), original["p值"].max()
            shown = "、".join(signed(data.result(walk, "A21", name, "原本")["通車後差距_%"]) for name in POOLS[:2])
            show_html(f"<p class='hint'>沒有平移的 {len(original)} 種組合，p 值是 {low:.2f}–{high:.2f}，結論相同；"
                      f"其中 A21 的差距在全桃園、10 公里內分別是 {shown}。"
                      "「沒貼好」指誤差超過捐贈池網格一般誤差的 2 倍，這個門檻是本組自訂的。</p>")
            show_html(f"<b>換步行距離</b>（捐贈池：{pool.value}）<br>{MAIN_WALK:,} 公尺是主分析，{CHECK_WALK:,} 公尺是範圍比較。筆數不含 2017Q1；「—」是交易不足，不能分析。", ["hint", "next-check"])
            with solara.Div(classes=["wide"]):
                compare_walks()
            show_html("<p class='hint'>1,200 公尺是依筆數選的：在試過的距離裡，它是 A18 每季都滿 5 筆的最短距離。"
                      "本組原本以 1,000 公尺為主，<b>看過兩種距離的結果後，才決定改以 1,200 公尺為主</b>。"
                      "1,200 公尺也包含 1,000 公尺的交易，所以兩次結果<b>不是互相獨立的證據</b>。</p>")

        with solara.Column(classes=["section", "closing"], gap="6px"):
            heading(f"{FULL_NAMES[station.value]}的結論", f"步行 {walk:,} 公尺，捐贈池：{pool.value}")
            show_html(station_summary(row))
            with solara.Row():
                solara.Button("看整體結果", color="primary", on_click=lambda: tab.set(RESULT_TAB))


# ---------- 第 3 頁：DiD ----------

def set_limits(treat=None, start=None, end=None):
    """改一個拉桿時，順便讓三個距離保持合理的順序。"""
    treat = treat if treat is not None else treat_max.value
    start = max(start if start is not None else control_min.value, treat)
    end = end if end is not None else control_max.value
    shortest = next(e for e in did.END_OPTIONS if e >= start + did.MIN_WIDTH)
    treat_max.set(treat)
    control_min.set(start)
    control_max.set(max(end, shortest))


@solara.component
def LimitSliders():
    rows = [
        (f"處理組：步行 {treat_max.value:,} 公尺內", treat_max.value, did.TREAT_OPTIONS, lambda v: set_limits(treat=v)),
        (f"對照組起點：超過 {control_min.value:,} 公尺", control_min.value, did.START_OPTIONS, lambda v: set_limits(start=v)),
        (f"對照組上限：{control_max.value:,} 公尺內", control_max.value, did.END_OPTIONS, lambda v: set_limits(end=v)),
    ]
    for label, value, options, change in rows:
        show_html(f"<b>{label}</b>", ["slider-label"])
        solara.SliderInt("", value=value, min=options[0], max=options[-1], step=options[1] - options[0],
                         on_value=change, thumb_label=False)


def p_text(p):
    text = "p < 0.001" if p < 0.001 else f"p = {p:.3f}"
    return text.replace(" ", "\u00a0")      # 不斷行空白，避免「p =」和數字被拆成兩行


def did_p(treat):
    """對照組固定用預設範圍，只換處理組距離時的聯合檢定 p 值（事先算好的表）。"""
    grid = data.table("11_DiD全部組合.csv")
    row = grid[(grid["路網"] == did.NETWORK) & (grid["處理組上限_m"] == treat)
               & (grid["對照組起點_m"] == DID_DEFAULT[1]) & (grid["對照組上限_m"] == DID_DEFAULT[2])]
    return row["p值"].iloc[0]


def did_status(event):
    """拉桿下方的簡短結果。"""
    if not event["ok"]:
        return "<b>⚠ 算不出來</b><br>請換一組距離"
    if event["p"] is None:
        return "<b>⚠ 不能做聯合檢定</b><br>網格數太少"
    return f"<b>{'拒絕' if event['p'] < 0.05 else '沒有拒絕'}平行趨勢</b><br>通車前 9 季聯合檢定 {p_text(event['p'])}"


def did_verdict(event):
    """事件研究圖下方的完整判讀。"""
    if not event["ok"]:
        return f"⚠ <b>這組距離算不出來。</b>{event['reason']}"
    if event["p"] is None:
        return "⚠ <b>這組距離不能做聯合檢定。</b>網格數太少，無法同時檢定九個季度。"
    size = (f"<br>迴歸用 {event['n']:,} 筆交易、{event['clusters']} 個網格、{len(event['stations'])} 個車站；"
            f"處理組最少的一季有 {event['min_treat']} 筆。")
    if event["p"] < 0.05:
        return f"{p_text(event['p'])}，<b>拒絕平行趨勢</b>。通車前兩組走勢已經不同，這組距離不適合用 DiD。" + size
    return f"{p_text(event['p'])}，<b>沒有拒絕平行趨勢</b>。這只代表證據不足，<b>不代表平行趨勢成立</b>。" + size


@solara.component
def WalkRange(limits):
    """處理組和對照組在哪裡。"""
    treat, begin, end = limits
    middle = (f"<span class='swatch' style='background:{GAP_ZONE}'></span>不使用 {treat:,}–{begin:,} 公尺" if treat < begin else "")
    show_html(f"<span class='swatch' style='background:{TREAT};margin-left:0'></span>處理組 ≤ {treat:,} 公尺{middle}"
              f"<span class='swatch' style='background:{CONTROL}'></span>對照組 {begin:,}–{end:,} 公尺", ["hint"])
    maps.WalkMap(map_year.value, *limits)
    with solara.Row(gap="8px", style={"align-items": "center", "flex-wrap": "wrap"}):
        show_html("看哪一年的步行範圍：", ["hint"])
        with solara.ToggleButtonsSingle(value=map_year.value, on_value=map_year.set, classes=["choices"]):
            for year in range(2014, 2020):
                solara.Button(f"{year}", value=year, text=True, small=True, classes=["choice"])
    show_html("<p class='hint'>檢定使用交易當年年底的路網；通車前的年份，是到未來車站位置的步行距離。地圖每格約 20 公尺，只用於畫圖。</p>")


@solara.component
def DidPage():
    limits = (treat_max.value, control_min.value, control_max.value)
    keys = list(limits)
    result = solara.use_memo(lambda: data.did_result(*limits), keys)
    event, prices = result["event"], result["prices"]
    grid = data.table("11_DiD全部組合.csv")
    grid = grid[(grid["路網"] == did.NETWORK) & grid["p值"].notna()]
    rejected = int((grid["p值"] < 0.05).sum())

    page_intro("02", "平行趨勢 / DIFFERENCE-IN-DIFFERENCES", "DiD 的前提成立嗎？", "DiD 比較車站附近（處理組）和稍遠處（對照組）的房價變化，前提是<b>通車前兩組走勢平行</b>。調整距離，看看這個前提穩不穩定。")
    with solara.Div(classes=["side-layout"]):
        with solara.Column(classes=["section", "side"], gap="6px"):
            heading("調整距離", "到最近研究車站出口的步行距離。圖和檢定會重新計算。")
            LimitSliders()
            show_html(did_status(event), ["numbers"])
            solara.Button("回到預設距離", outlined=True, color="primary", on_click=lambda: set_limits(*DID_DEFAULT))

        with solara.Column(classes=["steps"], gap="14px"):
            with solara.Column(classes=["section"], gap="6px"):
                heading("處理組和對照組的範圍")
                WalkRange(limits)

            with solara.Column(classes=["section"], gap="6px"):
                heading("兩組的房價走勢", "先看原始單價：名目價格，沒有扣除住宅特徵差異，含 2017Q1。")
                with solara.Div(classes=["half"]):
                    with solara.Column(gap="0px"):
                        show_html("<b>每季單價中位數</b><br>兩條線的起伏越像越好", ["hint"])
                        solara.FigurePlotly(charts.did_price_chart(prices), dependencies=keys)
                    with solara.Column(gap="0px"):
                        show_html("<b>兩組的價差</b>（處理組減對照組）<br>通車前越水平，越接近平行", ["hint"])
                        solara.FigurePlotly(charts.did_gap_chart(prices), dependencies=keys)

            with solara.Column(classes=["section"], gap="6px"):
                heading("平行趨勢檢定",
                        "事件研究：各季價差和 2016Q4 比。平行趨勢成立時，通車前的紫色點應該都接近 0。直線是 95% 信賴區間。")
                if event["ok"]:
                    solara.FigurePlotly(charts.event_chart(event), dependencies=keys)
                show_html(did_verdict(event), ["verdict" if event["ok"] and event["p"] is not None else "warn"])
                show_html("<p class='hint'>已控制面積、車位、用途登記、建物型態、屋齡、樓層和車站；標準誤以 1 公里網格群聚。"
                          "檢定是把通車前 9 季合起來看，所以就算每一季的區間都包含 0，仍可能拒絕。"
                          "通車後的係數<b>不能直接當成捷運效果</b>，因為前提不穩定。</p>")

            with solara.Column(classes=["section"], gap="6px"):
                heading("換距離後的檢定結果", f"{len(grid)} 種距離組合裡，有 {rejected} 種（{100 * rejected / len(grid):.0f}%）拒絕平行趨勢。")
                solara.FigurePlotly(charts.all_limits_chart(grid, *limits), dependencies=keys)
                show_html(f"對照組同樣是 {DID_DEFAULT[1]:,}–{DID_DEFAULT[2]:,} 公尺，處理組用 " + "；用 ".join(
                    f"{walk:,} 公尺時 {p_text(did_p(walk))}，<b>{'拒絕' if did_p(walk) < 0.05 else '沒有拒絕'}</b>平行趨勢"
                    for walk in WALK_LIMITS) + f"。只差 {MAIN_WALK - CHECK_WALK} 公尺，結論就相反，所以這個前提不穩定。", ["verdict"])
                show_html("<p class='hint'>每個點是一種組合；虛線是 p = 0.05，在線下就是拒絕。這些組合用的交易大量重疊，不是互相獨立的檢定。</p>")

            with solara.Column(classes=["section", "closing"], gap="10px"):
                heading("改用合成控制法（SCM）")
                show_html("<p class='body'>前提會不會被拒絕，要看距離怎麼選。只因為預設的這一組沒有被拒絕就採用 DiD，等於先看答案再選方法。"
                          "SCM 不靠單一的對照區間，而是混合多個沒有捷運的網格，讓通車前的走勢盡量接近車站周邊。"
                          "不過它也要<b>通車前貼得夠準</b>，結果才可信。</p>")
                with solara.Row():
                    solara.Button("看各站結果", color="primary", on_click=lambda: tab.set(STATION_TAB))


# ---------- 第 5 頁：結果與解讀 ----------

def compare_settings():
    """4 站 × 兩種步行距離：全桃園捐贈池的差距與 p 值，以及 3 種捐贈池的 p 值範圍。"""
    rows, p_values = [], []
    for site in ANALYZED:
        line = [FULL_NAMES[site]]
        for walk in WALK_LIMITS:
            if site not in ANALYZED_BY_WALK[walk]:
                line += ["—", "—", "—"]
                continue
            found = [data.result(walk, site, name) for name in POOLS]
            p_site = [row["p值"] for row in found]
            p_values += p_site
            line += [signed(found[0]["通車後差距_%"]), f"{found[0]['p值']:.2f}", f"{min(p_site):.2f}–{max(p_site):.2f}"]
        rows.append(line)
    plain_table(["車站"] + [f"{walk:,} 公尺 {name}" for walk in WALK_LIMITS for name in ["通車後差距", "p 值", "3 種捐贈池的 p 值"]],
                rows, number_columns=range(1, 7))
    return p_values


@solara.component
def ResultPage():
    info = data.info()
    page_intro("04", "結果與解讀 / RESULTS", "通車有沒有影響單價？", "整理各站的結果，以及換步行距離、換捐贈池後，結論會不會改變。")
    cards([
        ("住宅交易", f"{info['住宅交易筆數']:,} 筆", "桃園市，2014 年 7 月至 2019 年 9 月"),
        ("可分析車站", f"{len(ANALYZED)} / {len(STATIONS)} 站", f"步行 {MAIN_WALK:,} 公尺內，每一季都有 {info['每季最少筆數']} 筆以上"),
        ("捐贈池", f"{data.donor_count()} 格", "沒有捷運、每季交易夠多的 1 公里網格"),
        ("比較期間", "10 + 10 季", "通車前 2014Q3–2016Q4，通車後 2017Q2–2019Q3"),
    ])
    with solara.Div(classes=["half", "overview-grid"]):
        with solara.Column(classes=["section", "map-section"], gap="10px"):
            heading(f"研究車站和步行 {MAIN_WALK:,} 公尺範圍", "紫色是可分析的站，灰色是交易不足的站。<b>點車站看結果。</b>")
            sites = data.site_counts()["合計_不含2017Q1"]
            maps.OverviewMap(sites.to_dict(), open_station)
            show_html(f"<p class='hint'>圓越大，步行範圍內的住宅交易越多（不含 2017Q1）。</p><p class='hint'>{SUBTITLE}</p>")
        with solara.Column(classes=["section"], gap="12px"):
            heading("達到 SCM 交易門檻的車站")
            need, least = info["每季最少筆數"], data.site_counts(CHECK_WALK).at["A18", "最少一季"]
            main, check = ANALYZED_BY_WALK[MAIN_WALK], ANALYZED_BY_WALK[CHECK_WALK]
            show_html("<ul class='body'>"
                      f"<li><b>{MAIN_WALK:,} 公尺（主分析）</b>：{'、'.join(main)} 共 {len(main)} 站，在分析的 20 季中每季皆有至少 {need} 筆住宅交易。</li>"
                      f"<li><b>{CHECK_WALK:,} 公尺（範圍比較）</b>：{'、'.join(check)} 共 {len(check)} 站達到門檻。A18 最少的一季只有 {least} 筆，放寬到 {MAIN_WALK:,} 公尺後才符合條件。</li>"
                      f"<li><b>安慰劑檢定</b>：使用全桃園捐贈池時，{MAIN_WALK:,} 公尺與 {CHECK_WALK:,} 公尺的最低 p 值分別為 {data.lowest_p(MAIN_WALK):.2f} 與 {data.lowest_p(CHECK_WALK):.2f}，皆出現在 A21 環北站。</li></ul>")
            heading("DiD 檢查結果與後續分析")
            show_html("<ul class='body'>"
                      f"<li>{MAIN_WALK:,} 公尺設定下，聯合檢定未拒絕平行趨勢（{p_text(did_p(MAIN_WALK))}）。這組資料對通車前趨勢有差異的證據不足，平行趨勢仍有不確定性。</li>"
                      f"<li>結論對距離設定敏感。用相同對照區間，將處理組縮到 {CHECK_WALK:,} 公尺時，檢定結果為 {p_text(did_p(CHECK_WALK))}。因此保留 DiD 作為診斷，並以 SCM 逐站比較實際與合成單價。</li></ul>")
            with solara.Row(gap="10px", style={"flex-wrap": "wrap"}):
                solara.Button("看各站結果", color="primary", on_click=lambda: tab.set(STATION_TAB))
                solara.Button("自己調整 DiD 距離", outlined=True, color="primary", on_click=lambda: tab.set(DID_TAB))
    with solara.Column(classes=["section"], gap="8px"):
        heading("換一個設定，結論會變嗎？", "差距是實際單價和合成單價的差。合成單價用來估計<b>反事實</b>，也就是「如果沒有通車，單價會是多少」。")
        with solara.Div(classes=["wide"]):
            p_values = compare_settings()
        show_html(f"{len(p_values)} 種組合的 p 值是 {min(p_values):.2f}–{max(p_values):.2f}，"
                  + ("<b>都沒有低於 0.05，結論沒有改變</b>。" if min(p_values) >= 0.05 else "<b>有些低於 0.05，結論會隨設定改變</b>。"), ["verdict"])
        show_html("<p class='hint'>差距和 p 值用全桃園捐贈池；另外兩種是 10 公里內和 8 公里內。「—」是交易不足，不能分析。這些組合用到的交易大量重疊，不是互相獨立的證據。</p>")


# ---------- 第 6 頁：限制與結論 ----------

@solara.component
def LimitPage():
    page_intro("05", "限制與結論 / CONCLUSION", "這個結果能說到哪裡？", "先看結論，再看它不能回答什麼。")
    with solara.Column(classes=["section", "closing"], gap="6px"):
        heading("結論")
        show_html(f"<p class='answer'>{CONCLUSION}</p><p class='body'>{CONCLUSION_NOTE}</p>")
    with solara.Column(classes=["section"], gap="8px"):
        heading("這個結果不能回答什麼")
        show_html("<ul class='body'>"
                  "<li><b>沒找到影響，不等於沒有影響。</b>合成單價大多貼得不夠準，較小的影響看不出來。</li>"
                  "<li><b>只代表 A17、A18、A19、A21。</b>其他 8 站有些季度交易不足，不能套用這個結論。</li>"
                  "<li><b>步行距離改過。</b>本組原本以 1,000 公尺為主，看過兩種距離的結果後，改以 1,200 公尺為主，讓 A18 也能分析。兩種距離都沒有找到明顯影響的證據。</li>"
                  "<li><b>只到 2019 年 9 月。</b>不代表之後或現在的房價。</li>"
                  "<li><b>只看通車，不看宣布和施工。</b>房價若在通車前就先反應，這裡可能低估影響。</li>"
                  "<li><b>不能用來估計單一房屋的價格</b>，也不是投資建議。</li></ul>")
    with solara.Column(classes=["section"], gap="8px"):
        heading("資料來源與方法")
        show_html("<ul class='body'>"
                  "<li>住宅交易：內政部不動產交易實價登錄。</li>"
                  "<li>步行路網：© OpenStreetMap contributors，各年底版本。SCM 用 2016 年底路網，DiD 頁用交易當年年底路網。</li>"
                  "<li>行政界與地圖底圖（臺灣通用電子地圖，灰階）：內政部國土測繪中心。車站：© OpenStreetMap contributors。</li>"
                  "<li>首頁研究區地圖：高程用內政部地政司 2025 年版全臺灣 20 公尺網格數值地形模型，臺鐵與高鐵線位用交通部 GIS-T，本研究整理繪製。</li>"
                  "<li>左上角標誌屬於桃園大眾捷運股份有限公司，只用來表示研究對象。本站是學生課程作業，不是官方網站。</li>"
                  "<li>步行路網工具：Boeing, G. (2025). Modeling and analyzing urban networks and amenities with OSMnx. "
                  "<i>Geographical Analysis, 57</i>(4), 567–577. "
                  "<a href='https://doi.org/10.1111/gean.70009' target='_blank'>doi.org/10.1111/gean.70009</a></li>"
                  "<li>平移做法：Ferman, B., & Pinto, C. (2021). Synthetic controls with imperfect pretreatment fit. "
                  "<i>Quantitative Economics, 12</i>(4), 1197–1221. "
                  "<a href='https://doi.org/10.3982/QE1596' target='_blank'>doi.org/10.3982/QE1596</a></li>"
                  "<li>平行趨勢檢定的限制：Roth, J. (2022). Pretest with caution: Event-study estimates after testing for parallel trends. "
                  "<i>American Economic Review: Insights, 4</i>(3), 305–322. "
                  "<a href='https://doi.org/10.1257/aeri.20210236' target='_blank'>doi.org/10.1257/aeri.20210236</a></li></ul>")


# ---------- 整個網頁 ----------

@solara.component_vue("map_resize.vue")
def KeepMapsCentered():
    """地圖大小改變時重新定位，避免一打開中心就偏掉。"""


@solara.component_vue("scroll_top.vue")
def ScrollToTop(page: int):
    """換分頁時回到最上面。"""


# 圖示：桃園捷運標誌，直接放進網頁，不用另外下載
LOGO = ("<img alt='桃園捷運標誌' src='data:image/png;base64,"
        + base64.b64encode((Path(__file__).parent / "mrt_logo.png").read_bytes()).decode() + "'>")


@solara.component
def TopBar():
    """最上面一列：左邊是網站名稱，右邊是分頁。"""
    with solara.Div(classes=["topbar"]):
        with solara.Div(classes=["topbar-inner"]):
            show_html(f"{LOGO}<div><div class='name'>{SITE_NAME[0]}<span>{SITE_NAME[1]}</span></div>"
                      f"<div class='topic'>{SITE_TOPIC}</div></div>", ["brand"])
            with solara.Div(classes=["menu"]):
                with solara.lab.Tabs(value=tab, color=PURPLE, slider_color=PURPLE_MID):
                    for name in TAB_NAMES:
                        solara.lab.Tab(name)


@solara.component
def Page():
    solara.Title("".join(SITE_NAME) + "｜" + SITE_TOPIC)
    solara.Style(CSS + (Path(__file__).parent / "editorial.css").read_text(encoding="utf-8"))
    KeepMapsCentered()
    ScrollToTop(page=tab.value)
    solara.lab.theme.themes.light.primary = PURPLE
    TopBar()
    with solara.Column(classes=["page", f"page-{tab.value}"], gap="22px"):
        [OverviewPage, EdaPage, DidPage, StationPage, ResultPage, LimitPage][tab.value]()
