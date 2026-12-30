"""Solara 介面：六個分頁。數字都從 data/ 讀取或即時計算，不寫死在這裡。"""

import base64
import html
from collections import Counter
from pathlib import Path

import solara
import solara.lab

from . import charts, data, did, maps
from .charts import signed
from .editorial import cover_photo, study_area_map
from .config import (ANALYZED, ANALYZED_BY_WALK, BACKGROUND, CHECK_WALK, CONCLUSION, CONCLUSION_NOTE, CONTROL, DONOR_COLOR, FULL_NAMES, FULL_TITLE,
                     GAP_ZONE, INK, MAIN_WALK, MEMBERS, METHOD, MUTED, POLICY, POOLS, PRICE_COLORS, PURPLE, PURPLE_LIGHT, QUESTION,
                     PURPLE_MID, REAL, SITE_NAME, SITE_TOPIC, STATION_NAMES, STATIONS, TREAT, WALK_LIMITS, WORK)

TAB_NAMES = ["研究介紹", "資料概況", "DiD 檢查", "合成控制法", "結果與解讀", "限制與結論"]
EDA_TAB, DID_TAB, STATION_TAB, RESULT_TAB, LIMIT_TAB = 1, 2, 3, 4, 5

# 使用者的選擇。這些值一改，用到它們的畫面就會更新。
tab = solara.reactive(0)
station = solara.reactive("A21")
eda_mix = solara.reactive("屋齡")               # 組成圖要看「屋齡」或「建物型態」
WALK_OPTIONS = list(range(500, 1501, 100))      # 熱度圖拉桿，和 data/15_ 的距離相同
eda_walk = solara.reactive(MAIN_WALK)
pool = solara.reactive("全桃園")
walk_limit = solara.reactive(MAIN_WALK)
DID_DEFAULT = (CHECK_WALK, 1300, 2500)          # DiD 預設距離：處理組上限、對照組起點、對照組上限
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
.half {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
.warn {{ border: 1px solid #d9b46a; background: #fffaf0; padding: 8px 12px; border-radius: 5px; font-size: 14px; line-height: 1.7; }}
.verdict {{ font-size: 15px; line-height: 1.75; }}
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
.wide.stats > * {{ min-width: 760px; }}
.wide.violins > * {{ min-width: 860px; }}
.modebar {{ display: none !important; }}
.leaflet-div-icon {{ background: transparent !important; border: none !important; }}
.v-tab, .page .v-btn {{ text-transform: none !important; letter-spacing: 0 !important; }}
.page ol, .page ul {{ padding-left: 24px !important; }}
@media (max-width: 860px) {{
  .topbar-inner {{ flex-direction: column; align-items: stretch; padding: 10px 14px 0; }}
  .topbar .v-tab {{ padding: 0 12px; }}
  .half, .side-layout {{ grid-template-columns: minmax(0, 1fr); }}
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


def page_intro(index, label, title, description=""):
    """每一頁最上面的大標題。description 是本專案寫好的 HTML 說明。"""
    show_html(f"<div class='page-index'><span>{index}</span> / {label}</div>"
              f"<h1>{html.escape(title)}</h1>" + (f"<p class='body'>{description}</p>" if description else ""), ["page-intro"])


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
    show_html("<div class='findings-heading'><h2>使用的資料</h2></div>"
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


def choose(new_station=None, new_pool=None, new_walk=None):
    """換車站、捐贈池或步行距離。"""
    if new_walk:
        walk_limit.set(new_walk)
    if new_station:
        station.set(new_station)
    if new_pool:
        pool.set(new_pool)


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


SOURCES = [
    ("桃園市實價登錄", "2014Q3–2019Q3",
     ["通車前：2014Q3–2016Q4（10 季）", "過渡期：2017Q1，不分析", "通車後：2017Q2–2019Q3（10 季）", "下載 103S3–108S4 登記季別的買賣資料"],
     "<a href='https://plvr.land.moi.gov.tw/DownloadOpenData' target='_blank'>內政部不動產成交案件實際資訊資料供應系統</a>"),
    ("桃園市步行路網", "2014–2019 年，每年年底",
     ["DiD：用交易當年年底的路網", "SCM：固定用 2016 年底的路網", "用 Python 套件 OSMnx 2.2.0 取得（Boeing, 2025）"],
     "<a href='https://www.openstreetmap.org/copyright' target='_blank'>© OpenStreetMap contributors</a>"),
    ("桃園市 POI 資料", "A10–A21 共 12 站、13 個行政區",
     ["行政區界", "捷運站點"],
     "<a href='https://www.openstreetmap.org/copyright' target='_blank'>© OpenStreetMap contributors</a>、"
     "<a href='https://data.gov.tw/dataset/7441' target='_blank'>內政部國土測繪中心</a>"),
]


@solara.component
def OverviewPage():
    events = data.table("19_事件時間軸.csv")
    show_html(f"<figure class='hero-art'>{cover_photo()}</figure>"
              f"<div class='hero-copy'><div class='hero-tag'>115-1 計量方法選論 / 第四組期末報告</div>"
              f"<h1>{FULL_TITLE[0]}<br>{FULL_TITLE[1]}<br><span class='title-area'>{FULL_TITLE[2]}</span></h1>"
              f"<ul class='members'>{member_lines()}</ul></div>"
              f"<span class='photo-credit'>AI 生成情境示意，非實地攝影</span>", ["hero"])
    with solara.Column(classes=["home-body"], gap="20px"):
        with solara.Div(classes=["half", "background-grid"]):
            with solara.Column(classes=["section"], gap="12px"):
                heading("研究背景與問題")
                show_html("<ul class='body'>" + "".join(f"<li>{line}</li>" for line in BACKGROUND) + "</ul>")
                show_html(f"<div class='question-label'>研究問題</div><p>{QUESTION}</p>", ["question"])
                heading("研究方法")
                show_html("<ol class='body'>"
                          f"<li><b>DiD 平行趨勢檢查</b>：比較步行 {CHECK_WALK:,} 公尺內與外圍對照區在通車前的住宅單價走勢。</li>"
                          f"<li><b>合成控制法（SCM）逐站分析</b>：以固定的 2016 年底步行路網界定各站步行 {MAIN_WALK:,} 公尺範圍，將全桃園捐贈池的網格加權，使合成單價盡量貼近各站通車前的走勢。</li>"
                          "<li><b>結果解讀</b>：比較通車後的實際與合成單價，並搭配通車前擬合與安慰劑檢定判讀。</li>"
                          f"<li><b>範圍比較</b>：保留步行 {CHECK_WALK:,} 公尺的 SCM 結果，觀察範圍改變後的交易筆數、擬合程度及通車後價差。</li></ol>")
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
            with solara.Row():
                solara.Button("看資料概況", color="primary", on_click=lambda: tab.set(EDA_TAB))

        with solara.Column(classes=["section"], gap="12px"):
            heading("小組分工")
            plain_table(["部分", "負責", "協助"], [(part, lead, helper or "—") for part, lead, helper in WORK])


# ---------- 第 2 頁：資料概況 ----------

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


def price_texts():
    """全市單價地圖每一格的提示內容：編號、行政區、兩期單價和筆數。"""
    texts = {}
    for feature in data.layer("20_單價網格.geojson")["features"]:
        info = feature["properties"]
        texts[info["範圍編號"]] = [f"{info['範圍編號']}｜{info['行政區']}"] + [
            f"{period} {info[period + '_萬元坪']:.1f} 萬元／坪（{info[period + '_筆數']:,} 筆）" for period in ("通車前", "通車後")]
    return texts


@solara.component
def PriceMaps():
    """通車前、通車後的全市住宅單價，兩張地圖並排。"""
    classes = data.table("20_單價分級.csv")
    total = len(data.layer("20_單價網格.geojson")["features"])
    with solara.Column(classes=["section"], gap="8px"):
        heading("全市住宅單價：通車前後", f"每格 1 公里，顏色是單價中位數（萬元／坪，名目價格）。只畫兩期都有 5 筆以上交易的 {total} 格，不含 2017Q1。")
        with solara.Div(classes=["map-pair"]):
            for period, quarters in (("通車前", "2014Q3–2016Q4"), ("通車後", "2017Q2–2019Q3")):
                with solara.Column(gap="6px"):
                    show_html(f"<b>{period}</b>　{quarters}", ["slider-label", "map-title"])
                    maps.PriceMap(period)
        CellTips(texts=solara.use_memo(price_texts, []))
        ranges = zip(PRICE_COLORS, classes["下界_萬元坪"], classes["上界_萬元坪"])
        show_html("".join(swatch(color, f"{low:.1f}–{high:.1f}", i == 0) for i, (color, low, high) in enumerate(ranges))
                  + "<span style='margin-left:12px'>萬元／坪</span>", ["hint"])
        show_html("<p class='hint'>兩張圖共用同一組分級，每級格數一樣多。顏色變了不代表價格差很多，滑鼠移到格子上看實際單價。<br>"
                  "單價沒有扣除房屋差異，<b>前後不同不能直接當成捷運的影響</b>。</p>")


@solara.component
def PriceViolins():
    """4 站和捐贈池，通車前後的單價分布。"""
    curves, points, summary = data.table("21_單價分布曲線.csv"), data.table("21_單價交易點.csv"), data.table("21_單價分布摘要.csv")
    top = charts.VIOLIN_TOP
    beyond = summary.set_index("比較組")[f"超過{top}萬元坪_筆數"]
    with solara.Column(classes=["section"], gap="8px"):
        heading("通車前後的單價分布", f"車站周邊是步行 {MAIN_WALK:,} 公尺內。單價是名目價格，通車前 2014Q3–2016Q4，通車後 2017Q2–2019Q3，不含 2017Q1。")
        with solara.Div(classes=["wide", "violins"]):
            solara.FigurePlotly(charts.price_violin(curves, points, summary), dependencies=[])
        show_html(f"<p class='hint'>點是每筆交易（捐贈池太多，不畫點）；粗線是中位數，細線是 Q1 和 Q3。寬度<b>不能用來比筆數</b>。超過 {top} 萬元／坪的 {beyond.sum()} 筆沒有畫出，但有列入計算。<br>"
                  f"<b>捐贈池</b>：不碰到車站步行範圍、交易夠多的 1 公里網格，共 {data.donor_count()} 格。單價沒有扣除房屋差異，<b>前後不同不能直接當成捷運的影響</b>。</p>")


@solara.component
def EdaPage():
    page_intro("01", "資料概況 / DATA", "交易資料概況")
    PriceMaps()
    counts = data.walk_counts(eda_walk.value)
    enough = data.enough_stations(counts)
    with solara.Column(classes=["section"], gap="6px"):
        heading("各站每季交易筆數")
        WalkSlider()
        with solara.Div(classes=["wide"]):
            solara.FigurePlotly(charts.count_heatmap(counts, enough),
                                dependencies=[eda_walk.value])
        show_html("".join(f"<span class='swatch' style='background:{color};border:1px solid #d0cfda;box-sizing:border-box;"
                          f"{'margin-left:0' if low == 0 else ''}'></span>{name}" for low, name, color in charts.COUNT_LEVELS)
                  + f"<span class='swatch' style='background:{charts.TRANSITION_COLOR}'></span>過渡期，不分析", ["hint"])
        show_html(count_note(counts, enough), ["verdict"])

    PriceViolins()

    groups = ANALYZED + ["捐贈池"]
    stats = data.table("14_敘述統計.csv").set_index(["比較組", "時期"])
    shares = data.table("14_屋齡型態組成.csv")
    young = shares.set_index(["比較組", "時期"])["未滿3年"]
    kind = eda_mix.value
    with solara.Column(classes=["section"], gap="8px"):
        heading("通車前後賣的房子一樣嗎？")
        with solara.ToggleButtonsSingle(value=kind, on_value=eda_mix.set, classes=["choices"]):
            for option in charts.MIX_COLORS:
                solara.Button(option, value=option, text=True, classes=["choice"])
        solara.FigurePlotly(charts.mix_chart(shares, groups, kind), dependencies=[kind])
        if kind == "建物型態":
            show_html("<p class='hint'>分類依實價登錄：住宅大樓 11 層以上、華廈 10 層以下，都有電梯；公寓 5 樓以下，沒有電梯；套房是 1 房 1 廳 1 衛。</p>")
        show_html("<b>其他特徵</b>", ["hint", "next-check"])
        with solara.Div(classes=["wide", "stats"]):
            plain_table([""] + [label for label, _, _ in STATS_ROWS],
                        [[f"{group} {period}"] + [style.format(stats.at[(group, period), field]) for _, field, style in STATS_ROWS]
                         for group in groups for period in ("通車前", "通車後")],
                        number_columns=range(1, len(STATS_ROWS) + 1))
        show_html(f"<p class='hint'>車站周邊固定用步行 {MAIN_WALK:,} 公尺內的交易，不會隨上面的拉桿改變。通車前 2014Q3–2016Q4，通車後 2017Q2–2019Q3，不含 2017Q1。"
                  "單價還沒有扣除屋況差異。屋齡用年份相減，是約略值。</p>")

    with solara.Column(classes=["section", "closing"], gap="10px"):
        heading("比較前要先扣除房屋差異")
        show_html(f"<p class='body'>通車前後賣的房子可能很不一樣，例如 A17 未滿 3 年的交易從 {young[('A17', '通車前')]:.0f}% 變成 {young[('A17', '通車後')]:.0f}%。"
                  "直接比單價，會把房子的差異也算進去。後面的 DiD 和 SCM，都先扣除屋齡、面積、車位和建物型態等差異。</p>")
        with solara.Row():
            solara.Button("看 DiD 檢查", color="primary", on_click=lambda: tab.set(DID_TAB))


# ---------- 第 4 頁：合成控制法 ----------

def pool_texts():
    """捐贈池範圍圖每一格的提示內容：編號、行政區和筆數。"""
    texts = {}
    for info in pool_cells():
        texts["pool-" + info["範圍編號"]] = [f"{info['範圍編號']}｜{info['行政區']}", f"2014Q3–2019Q3 共 {info['總筆數']:,.0f} 筆住宅交易"]
    return texts


def pool_cells():
    """捐贈池每一格的屬性。"""
    features = data.layer(data.walk_file("網格.geojson", MAIN_WALK))["features"]
    return [f["properties"] for f in features if f["properties"]["類型"] == "捐贈池"]


@solara.component
def PoolSection():
    """捐贈池在哪裡、怎麼選出來的。"""
    towns = Counter(info["行政區"] for info in pool_cells()).most_common(4)
    with solara.Column(classes=["section"], gap="8px"):
        heading("捐贈池在哪裡？", f"固定顯示主分析的設定（步行 {MAIN_WALK:,} 公尺、全桃園），不會隨下面的選項改變。")
        with solara.Div(classes=["pool-layout"]):
            with solara.Column(gap="8px"):
                maps.PoolMap()
                CellTips(texts=solara.use_memo(pool_texts, []))
                show_html(swatch(DONOR_COLOR, f"捐贈池 {data.donor_count()} 格", True) + swatch(REAL, f"可分析 {len(ANALYZED)} 站的步行 {MAIN_WALK:,} 公尺範圍")
                          + swatch("#aaa8b0", "靠近車站，排除"), ["hint"])
            with solara.Column(gap="8px"):
                show_html("<b>怎麼選出來的</b><ol class='body'>"
                          "<li>把全桃園切成 1 公里網格。</li>"
                          f"<li>排除碰到 A10–A21 步行 {MAIN_WALK:,} 公尺範圍，或太靠近 A7–A9 的網格。</li>"
                          f"<li>只留每一季都有 {data.info()['每季最少筆數']} 筆以上住宅交易的網格（不看 2017Q1），共 <b>{data.donor_count()} 格</b>。</li></ol>")
                show_html("最多的是" + "、".join(f"{town} {number} 格" for town, number in towns) + "。", ["verdict"])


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
        lines.append(f"3 種捐贈池的 p 值是 {min(p_values):.2f}–{max(p_values):.2f}，<b>均未達 0.05 顯著水準</b>，所以沒有找到通車明顯影響單價的證據。")
    else:
        lines.append(f"3 種捐贈池的 p 值是 {min(p_values):.2f}–{max(p_values):.2f}，結論會隨捐贈池改變。")
    if warned:
        where = "3 種捐贈池" if len(warned) == len(POOLS) else "、".join(warned)
        kinds = "或".join(f"「{kind}」" for kind in dict.fromkeys(r["提醒"] for r in others if r["提醒"] != "無"))
        lines.append(f"{where}都有{kinds}的提醒，要保守解讀。" if len(warned) > 1 else f"{where}有{kinds}的提醒，要保守解讀。")
    lines.append("沒有找到證據，<b>不等於證明沒有影響</b>。")
    return "<ul class='body'>" + "".join(f"<li>{line}</li>" for line in lines) + "</ul>"


@solara.component_vue("cell_tips.vue")
def CellTips(texts):
    """滑鼠移到網格時的提示框，在瀏覽器裡直接顯示。texts 是 {範圍編號: 內容}。"""


def cell_texts(walk, site, pool_name):
    """每一格的提示內容：編號、行政區、權重、筆數和距離。"""
    weights = data.pick("合成權重.csv", walk, site, pool_name).set_index("範圍編號")["權重_%"]
    pool_ids = set(data.pick("安慰劑差距.csv", walk, site, pool_name)["範圍編號"])
    texts = {}
    for feature in data.layer(data.walk_file("網格.geojson", walk))["features"]:
        info = feature["properties"]
        number = info["範圍編號"]
        if number not in pool_ids:                 # 不在捐贈池的格子沒有畫在地圖上
            continue
        used = f"占合成單價 {weights[number]:.1f}%" if number in weights.index else "合成單價沒有用到"
        texts[number] = [f"{number}｜{info['行政區']}", used, f"2014Q3–2019Q3 共 {info['總筆數']:,.0f} 筆（含 2017Q1）",
                         f"距 {site} {info['到' + site + '_km']:.1f} 公里"]
    return texts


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
    """同一種捐贈池下，兩種步行距離的結果並排。標題分兩層：上層是步行距離，下層是欄位。"""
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
    names = ["筆數", "通車前誤差", "通車後差距", "p 值"]
    uses = {MAIN_WALK: "主分析", CHECK_WALK: "範圍比較"}
    gap = "<td class='gap'></td>"                                          # 兩組之間留白，不畫直線
    widths = "<col style='width:52px'>" + "<col class='gap'>".join(["<col style='width:9%'><col><col><col style='width:8%'>"] * 2)
    top = gap.join(f"<th class='group' colspan='{len(names)}'>步行 {walk:,} 公尺（{uses[walk]}）</th>" for walk in WALK_LIMITS)
    second = gap.join("".join(f"<th>{name}</th>" for name in names) for _ in WALK_LIMITS)
    cells = lambda values: "".join(f"<td>{html.escape(value)}</td>" for value in values)
    body = "".join(f"<tr><td class='site'>{line[0]}</td>{cells(line[1:5])}{gap}{cells(line[5:])}</tr>" for line in rows)
    show_html(f"<table class='plain walks'><colgroup>{widths}</colgroup><tr><th class='site' rowspan='2'>車站</th>{top}</tr><tr>{second}</tr>{body}</table>")


@solara.component
def StationPage():
    walk = walk_limit.value
    usable = ANALYZED_BY_WALK[walk]
    can_use = station.value in usable
    page_intro("03", "合成控制法 / SYNTHETIC CONTROL", "各站的單價，通車後變了嗎？", "用沒有捷運的 1 公里網格，混合出一個<b>「沒有通車的車站周邊」</b>，再和實際單價比較。")
    PoolSection()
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
    """可分析車站的合成來源、單價、換條件後的結果、安慰劑檢定和結論。"""
    walk = walk_limit.value
    row = data.result(walk, station.value, pool.value)
    series = data.pick("逐季單價.csv", walk, station.value, pool.value)
    placebo = data.pick("安慰劑差距.csv", walk, station.value, pool.value)
    keys = [walk, station.value, pool.value]
    with solara.Column(gap="14px"):
        with solara.Div(classes=["half"]):
            with solara.Column(classes=["section"], gap="8px"):
                heading(f"{FULL_NAMES[station.value]}的合成來源", f"{pool.value}共 {row['捐贈池格數']} 格可選，用到 {row['用到幾格']} 格。")
                maps.DonorMap(walk, station.value, pool.value, lambda name: choose(new_station=name))
                CellTips(texts=solara.use_memo(lambda: cell_texts(walk, station.value, pool.value), keys))
                show_html("<p class='hint'>綠色越深，代表在合成單價裡占的比例越高。滑鼠移到格子上看詳細資料，點車站就切換。</p>")
            with solara.Column(classes=["section"], gap="8px"):
                heading("實際單價與合成單價", "通車前兩條線越貼近，通車後的比較才越可信。灰帶是 2017Q1 過渡季，不分析。")
                solara.FigurePlotly(solara.use_memo(lambda: charts.price_chart(series), keys), dependencies=keys)
                show_html(fit_note(row), ["warn" if row["提醒"] != "無" else "verdict"])
                show_html("<p class='hint'>合成單價採用「平移」做法：允許兩條線有固定的高低差，只比走勢。</p>")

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
            show_html(f"<b>換步行距離</b>（捐贈池：{pool.value}）<br>筆數不含 2017Q1；「—」是交易不足，不能分析。", ["hint", "next-check"])
            with solara.Div(classes=["wide", "walks-wide"]):
                compare_walks()
            show_html("<p class='hint'>1,200 公尺是依筆數選的：在試過的距離裡，它是 A18 每季都滿 5 筆的最短距離。"
                      "本組原本以 1,000 公尺為主，<b>看過兩種距離的結果後，才決定改以 1,200 公尺為主</b>。"
                      "1,200 公尺也包含 1,000 公尺的交易，所以兩次結果<b>不是互相獨立的證據</b>。</p>")

        with solara.Column(classes=["section"], gap="8px"):
            heading("安慰劑檢定", "把捐贈池的每個網格也假裝成有捷運，做一次一樣的分析（灰線）。橘線混在灰線裡，就表示差距不特別。")
            solara.FigurePlotly(solara.use_memo(lambda: charts.placebo_chart(series, placebo, station.value), keys), dependencies=keys)
            show_html(rank_note(row), ["verdict"])
            show_html("<p class='hint'>虛線是捐贈池網格的第 5 和第 95 百分位，<b>不是信賴區間</b>。"
                      "超出圖框的捐贈池網格差距較大，沒有完整顯示。</p>")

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
    with solara.Row(gap="8px", style={"align-items": "center", "flex-wrap": "wrap"}):
        show_html("步行範圍年份：", ["hint"])
        with solara.ToggleButtonsSingle(value=map_year.value, on_value=map_year.set, classes=["choices"]):
            for year in range(2014, 2020):
                solara.Button(f"{year}", value=year, text=True, small=True, classes=["choice"])
    maps.WalkMap(map_year.value, *limits)
    items = [(TREAT, f"處理組 ≤ {treat:,} 公尺"), (CONTROL, f"對照組 {begin:,}–{end:,} 公尺")]
    if treat < begin:
        items.insert(1, (GAP_ZONE, f"緩衝區 {treat:,}–{begin:,} 公尺"))
    show_html("".join(f"<div>{swatch(color, text, True)}</div>" for color, text in items), ["hint"])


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
    with solara.Div(classes=["side-layout", "did-layout"]):
        with solara.Column(classes=["side", "side-stack"], gap="12px"):
            with solara.Column(classes=["section"], gap="6px"):
                heading("調整距離")
                LimitSliders()
                solara.Button("回到預設距離", outlined=True, color="primary", on_click=lambda: set_limits(*DID_DEFAULT))
            with solara.Column(classes=["section"], gap="6px"):
                heading("處理組和對照組的範圍")
                WalkRange(limits)

        with solara.Column(classes=["steps"], gap="14px"):
            with solara.Column(classes=["section"], gap="6px"):
                heading("兩組的房價走勢")
                with solara.Div(classes=["half"]):
                    with solara.Column(gap="0px"):
                        show_html("<b>每季單價中位數</b><br>兩條線的起伏越像越好", ["hint"])
                        solara.FigurePlotly(charts.did_price_chart(prices), dependencies=keys)
                    with solara.Column(gap="0px"):
                        show_html("<b>兩組的價差</b>（處理組減對照組）<br>通車前越水平，越接近平行", ["hint"])
                        solara.FigurePlotly(charts.did_gap_chart(prices), dependencies=keys)

            with solara.Column(classes=["section"], gap="6px"):
                heading("平行趨勢檢定",
                        "平行趨勢成立時，通車前的紫色點應該都接近 0。")
                if event["ok"]:
                    solara.FigurePlotly(charts.event_chart(event), dependencies=keys)
                show_html(did_verdict(event), ["verdict" if event["ok"] and event["p"] is not None else "warn"])
                show_html("<p class='hint'>檢定是把通車前 9 季合起來看，所以就算每一季的區間都包含 0，仍可能拒絕。"
                          "通車後的係數<b>不能直接當成捷運效果</b>，因為前提不穩定。</p>")

            with solara.Column(classes=["section"], gap="6px"):
                heading("換距離後的檢定結果", f"{len(grid)} 種距離組合裡，有 {rejected} 種（{100 * rejected / len(grid):.0f}%）拒絕平行趨勢。")
                solara.FigurePlotly(charts.all_limits_chart(grid, *limits), dependencies=keys)
                show_html(f"對照組同樣是 {DID_DEFAULT[1]:,}–{DID_DEFAULT[2]:,} 公尺，處理組用 " + "；用 ".join(
                    f"{walk:,} 公尺時 {p_text(did_p(walk))}，<b>{'拒絕' if did_p(walk) < 0.05 else '沒有拒絕'}</b>平行趨勢"
                    for walk in WALK_LIMITS) + f"。只差 {MAIN_WALK - CHECK_WALK} 公尺，結論就相反，所以這個前提不穩定。", ["verdict"])
                show_html("<p class='hint'>每個點是一種組合；虛線是 p = 0.05，在線下就是拒絕。</p>")

            with solara.Column(classes=["section", "closing"], gap="10px"):
                heading("改用合成控制法（SCM）")
                show_html("<p class='body'><b>平行趨勢檢定的結果不穩定。</b>"
                          f"只是把處理組從 {MAIN_WALK:,} 公尺改成 {CHECK_WALK:,} 公尺，檢定就從「沒有拒絕」變成「拒絕」平行趨勢。"
                          "如果只挑沒有被拒絕的距離來分析，結果會不客觀。</p>"
                          "<p class='body' style='margin-top:10px'>因此改用合成控制法，從全桃園沒有捷運的網格中，依比例組合出通車前走勢最接近車站的對照。"
                          "不過合成控制法也有前提，通車前必須貼得夠近，結果才可信，所以下一頁會列出可分析的 4 站的通車前誤差。</p>")
                with solara.Row():
                    solara.Button("看各站結果", color="primary", on_click=lambda: tab.set(STATION_TAB))


# ---------- 第 5 頁：結果與解讀 ----------

def all_settings():
    """2 種步行距離、3 種捐贈池的結果：(步行距離, 車站, 捐贈池, 差距, p值)。交易不足的站沒有結果。"""
    found = []
    for walk in WALK_LIMITS:
        for site in ANALYZED_BY_WALK[walk]:
            for name in POOLS:
                row = data.result(walk, site, name)
                found.append((walk, site, name, row["通車後差距_%"], row["p值"]))
    return found


def effect_table():
    """主分析各站通車後的實際單價、反事實（合成單價）、差距和 p 值；傳回 4 站的結果列。"""
    rows, found = [], []
    for site in ANALYZED:
        row = data.result(MAIN_WALK, site, POOLS[0])
        prices = data.pick("逐季單價.csv", MAIN_WALK, site, POOLS[0])
        after = prices[prices["時期"] == "通車後"]
        rows.append([FULL_NAMES[site], f"{after['真實單價_萬元坪'].mean():.1f}", f"{after['合成單價_萬元坪'].mean():.1f}",
                     signed(row["通車後差距_%"]), f"{row['p值']:.2f}", "貼近" if row["提醒"] == "無" else row["提醒"]])
        found.append(row)
    plain_table(["車站", "實際單價（萬元／坪）", "反事實：合成單價（萬元／坪）", "差距", "p 值", "通車前貼合"], rows, number_columns=(1, 2, 3, 4))
    return found


def check_table(name):
    """13 號筆記本的檢驗結果，只取主分析的步行距離和平移做法。"""
    table = data.table(name)
    return table[(table["步行距離_公尺"] == MAIN_WALK) & (table["做法"] == METHOD)]


def result_checks():
    """把原有的三項檢驗整理成逐站資料，缺少的組合留空。"""
    info = data.info()
    before, after = info["通車前季度"], info["通車後季度"]
    counts = data.site_counts(CHECK_WALK)
    drop = check_table("13_表1_拿掉最大網格.csv").set_index("車站")
    fake = check_table("13_表3_回溯安慰劑.csv")
    quarters = []
    for name, group in fake.groupby("假通車", sort=True):
        first = group.iloc[0]
        fit, test = int(first["配對季數"]), int(first["檢查季數"])
        quarters.append(dict(name=name, fit=f"{before[0]}–{before[fit - 1]}", nFit=fit,
                             test=f"{name}–{before[-1]}", nTest=test))

    settings = {(site, pool_name, walk): dict(gap=float(gap), p=float(p))
                for walk, site, pool_name, gap, p in all_settings()}
    p_values = [v["p"] for v in settings.values()]
    sites = []
    for site in ANALYZED:
        pairs = [[settings.get((site, name, walk)) for walk in WALK_LIMITS] for name in POOLS]
        least = int(counts.at[site, "最少一季"])
        row = drop.loc[site]
        removal = dict(grid=row["最大網格"], weight=float(row["最大比例_%"]),
                       gap=float(row["拿掉後差距_%"]), p=float(row["拿掉後p值"]),
                       low=float(row["輪流拿掉_最低_%"]), high=float(row["輪流拿掉_最高_%"]))
        gaps = fake.loc[fake["車站"] == site].set_index("假通車")["假通車後差距_%"].to_dict()
        sites.append(dict(id=site, name=STATION_NAMES[site], pairs=pairs, least=least,
                          main=settings[site, POOLS[0], MAIN_WALK], drop=removal, fake=gaps))

    n_sig = sum(p < 0.05 for p in p_values)
    negative = sum(s["drop"]["high"] < 0 for s in sites)
    return dict(
        sites=sites, walks=[f"{walk:,} 公尺" for walk in WALK_LIMITS], pools=POOLS, nBefore=len(before),
        period=f"{before[0]}–{after[-1]}（排除 {info['過渡季度_不分析']}）", after=f"{after[0]}–{after[-1]}",
        quarters=quarters, preEnd=before[-1], donors=data.donor_count(), minimum=info["每季最少筆數"],
        settingSummary=f"{len(settings)} 種組合皆未達顯著" if not n_sig else f"{n_sig} 種組合達顯著水準",
        dropSummary=f"{negative} 站的差距始終為負",
    )


@solara.component_vue("result_checks.vue")
def ResultChecks(checks):
    """切換設定比較、逐格移除和假裝提早通車，並列每個車站的圖與數值。"""


@solara.component
def Parameters():
    """研究用了哪些設定、怎麼選的。"""
    grid = data.table("11_DiD全部組合.csv")
    grid = grid[(grid["路網"] == did.NETWORK) & grid["p值"].notna()]
    rejected, need = (grid["p值"] < 0.05).sum(), data.info()["每季最少筆數"]
    main, check = [len(ANALYZED_BY_WALK[walk]) for walk in (MAIN_WALK, CHECK_WALK)]
    treat, start, end = DID_DEFAULT
    rows = [
        ("研究期間", "2014 Q3–2019 Q3", "通車前後各取 10 季，期間等長，只能觀察開通後兩年半。"),
        ("事件界線", "排除 2017 Q1", "3 月通車，同一季包含通車前與通車後的交易。"),
        ("筆數門檻", f"每季至少 {need} 筆", "本組設定，減少單筆交易左右季度單價的情形。門檻越高，能納入的車站和網格越少。"),
        ("步行範圍", f"主分析 {MAIN_WALK:,} 公尺<br>範圍比較 {CHECK_WALK:,} 公尺", f"本組原本以 {CHECK_WALK:,} 公尺為主，看過兩種距離的結果後，才決定改以 {MAIN_WALK:,} 公尺為主。"
         f"{MAIN_WALK:,} 公尺涵蓋 {main} 站，{CHECK_WALK:,} 公尺涵蓋 {check} 站。"),
        ("步行路網", "合成控制法固定 2016 年底", "通車前後沿用相同的範圍。DiD 另用交易當年年底的路網檢查趨勢。"),
        ("捐贈池網格", "1 × 1 公里", "在空間細緻度與每季筆數之間取捨。排除與站區相交或太靠近 A7–A9 的網格。"),
        ("捐贈池", "、".join(POOLS), "全市提供較多候選格。另以車站到網格中心的直線距離縮小範圍，檢查結果對附近網格的依賴程度。"),
        ("DiD 距離", f"處理組 {treat:,} 公尺內<br>對照組 {start:,}–{end:,} 公尺",
         f"本組設定。{len(grid)} 種距離組合有 {rejected} 種（{100 * rejected / len(grid):.0f}%）拒絕平行趨勢，所以不用 DiD 下結論。"),
    ]
    body = "".join(f"<tr><td><b>{name}</b></td><td class='setting'>{setting}</td><td>{why}</td></tr>" for name, setting, why in rows)
    with solara.Column(classes=["section"], gap="8px"):
        heading("研究參數與選擇依據")
        show_html(f"<table class='plain parameters'><tr><th>參數</th><th>採用設定</th><th>選擇考量與限制</th></tr>{body}</table>")


@solara.component
def ResultPage():
    info = data.info()
    page_intro("04", "結果與解讀 / RESULTS", "通車有沒有影響單價？", "先看用了哪些資料，再看效果多大，最後看結論穩不穩定、合成單價可不可靠。")
    cards([
        ("住宅交易", f"{info['住宅交易筆數']:,} 筆", "桃園市，2014 年 7 月至 2019 年 9 月"),
        ("可分析車站", f"{len(ANALYZED)} / {len(STATIONS)} 站", f"步行 {MAIN_WALK:,} 公尺內，每一季都有 {info['每季最少筆數']} 筆以上"),
        ("捐贈池", f"{data.donor_count()} 格", "沒有捷運、每季交易夠多的 1 公里網格"),
        ("比較期間", "10 + 10 季", "通車前 2014Q3–2016Q4，通車後 2017Q2–2019Q3"),
    ])
    with solara.Column(classes=["section"], gap="10px"):
        heading("效果多大？")
        show_html("<p class='body'><b>反事實</b>：如果沒有通車，車站周邊的單價會是多少。這個單價看不到，所以用沒有捷運的網格，依比例混合出「合成單價」來估計。"
                  "<b>差距就是實際單價比合成單價高或低多少</b>。</p>")
        with solara.Div(classes=["wide", "stats"]):
            found = effect_table()
        gaps, p_main = [row["通車後差距_%"] for row in found], [row["p值"] for row in found]
        largest = min(found, key=lambda row: row["通車後差距_%"])
        show_html("<ul class='body'>"
                  f"<li>4 站的實際單價都比合成單價低（{abs(max(gaps)):.1f}%–{abs(min(gaps)):.1f}%），但 p 值是 {min(p_main):.2f}–{max(p_main):.2f}，"
                  "均未達 0.05 顯著水準，<b>不能說通車讓單價下跌</b>。</li>"
                  f"<li>{largest['車站']} 的差距最大，但通車前就平均差 {largest['通車前誤差_%']:.1f}%，合成單價沒貼好，<b>不能把 {signed(largest['通車後差距_%'])} 當成效果</b>。</li></ul>",
                  ["verdict"])
        show_html(f"<p class='hint'>步行 {MAIN_WALK:,} 公尺、全桃園捐贈池。單價已扣除房屋差異，是通車後 10 季（2017Q2–2019Q3）的平均；差距是每季差距的平均，和用表中單價直接算會略有不同。"
                  "「沒貼好」是通車前誤差超過捐贈池一般誤差的 2 倍；「可能湊中」是誤差不到 1%，可能是湊出來的。</p>")
    ResultChecks(checks=result_checks())
    Parameters()
    with solara.Row():
        solara.Button("看限制與結論", color="primary", on_click=lambda: tab.set(LIMIT_TAB))


# ---------- 第 6 頁：限制與結論 ----------

@solara.component
def LimitPage():
    page_intro("05", "限制與結論 / CONCLUSION", "這個結果能說到哪裡？", "先看結論，再看研究限制。")
    with solara.Column(classes=["section", "closing"], gap="6px"):
        heading("結論")
        show_html(f"<p class='answer'>{CONCLUSION}</p><p class='body'>{CONCLUSION_NOTE}</p>")
    with solara.Column(classes=["section"], gap="8px"):
        heading("研究限制")
        show_html("<ul class='body'>"
                  "<li><b>其他因素</b>：高鐵、重劃區與機場周邊開發可能同時影響房價，難以和機捷的影響分開。</li>"
                  "<li><b>預期效果</b>：只比較通車前後，沒有分析宣布與施工階段。房價若提早反應，可能低估影響。</li>"
                  "<li><b>車站範圍</b>：只代表 A17、A18、A19、A21，其他 8 站交易不足，不能套用這個結論。</li>"
                  "<li><b>資料期間</b>：只到 2019 年 9 月，不代表之後或現在的房價。</li>"
                  "<li><b>歷史路網</b>：步行範圍是用 OpenStreetMap 各年的路網算出來的。路網逐年增加，可能是真的開了新路，也可能是後來才補畫，目前無法區分，所以步行範圍可能有誤差。</li></ul>")
    with solara.Column(classes=["section"], gap="8px"):
        heading("參考資料")
        show_html("<ul class='body'>"
                  "<li>住商不動產（2026 年 9 月 5 日）。捷運住宅是什麼？分構宅v.s共構宅的差異＆優缺點一次全解析！ "
                  "<a href='https://www.hbhousing.com.tw/news/detail.aspx?num=5865' target='_blank'>www.hbhousing.com.tw/news/detail.aspx?num=5865</a></li>"
                  "<li>Boeing, G. (2025). Modeling and analyzing urban networks and amenities with OSMnx. <i>Geographical Analysis, 57</i>(4), 567–577. "
                  "<a href='https://doi.org/10.1111/gean.70009' target='_blank'>doi.org/10.1111/gean.70009</a></li>"
                  "<li>Ferman, B., & Pinto, C. (2021). Synthetic controls with imperfect pretreatment fit. <i>Quantitative Economics, 12</i>(4), 1197–1221. "
                  "<a href='https://doi.org/10.3982/QE1596' target='_blank'>doi.org/10.3982/QE1596</a></li>"
                  "<li>Roth, J. (2022). Pretest with caution: Event-study estimates after testing for parallel trends. "
                  "<i>American Economic Review: Insights, 4</i>(3), 305–322. <a href='https://doi.org/10.1257/aeri.20210236' target='_blank'>doi.org/10.1257/aeri.20210236</a></li></ul>")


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
