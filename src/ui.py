"""Solara 介面：五個分頁。數字都從 data/ 讀取或即時計算，不寫死在這裡。"""

import html

import solara
import solara.lab

from . import charts, data, did, maps
from .config import (ANALYZED, ANALYZED_BY_WALK, CONCLUSION, CONCLUSION_NOTE, CONTROL, EDA_STATIONS, GAP_ZONE, INK, MUTED, POOLS, PURPLE, PURPLE_LIGHT,
                     PURPLE_MID, STATIONS, SUBTITLE, TITLE, TREAT, WALK_LIMITS)

TAB_NAMES = ["研究總覽", "資料探索", "車站分析", "DiD 檢查", "資料與限制"]
EDA_TAB, STATION_TAB, DID_TAB = 1, 2, 3

# 使用者的選擇。這些值一改，用到它們的畫面就會更新。
tab = solara.reactive(0)
station = solara.reactive("A21")
eda_station = solara.reactive("A17")
pool = solara.reactive("全桃園")
cell = solara.reactive(None)
walk_limit = solara.reactive(1000)
network = solara.reactive("當年路網")
treat_max = solara.reactive(1000)
control_min = solara.reactive(1300)
control_max = solara.reactive(2500)
map_year = solara.reactive(2019)

CSS = f"""
.page {{ max-width: 1320px; margin: 0 auto !important; align-self: center; padding: 18px 20px 40px; box-sizing: border-box; width: 100%; color: {INK}; }}
.hero {{ background: {PURPLE}; color: white; border-radius: 10px; padding: 22px 26px; }}
.hero h1 {{ font-size: 26px; line-height: 1.35; margin: 0 0 4px; }}
.hero .sub {{ opacity: .85; font-size: 14px; }}
.hero .answer {{ font-size: 19px; font-weight: 600; line-height: 1.6; margin-top: 14px; }}
.hero .note {{ font-size: 14px; line-height: 1.7; opacity: .92; }}
.panel {{ border: 1px solid #dddbe8; border-radius: 10px; background: white; padding: 14px 16px; box-sizing: border-box; min-width: 0; }}
.panel h2, .page h2 {{ font-size: 18px; margin: 0 0 4px; line-height: 1.4; }}
.hint {{ color: {MUTED}; font-size: 13px; line-height: 1.65; margin: 0; }}
.body {{ font-size: 15px; line-height: 1.8; margin: 0; }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; }}
.card {{ border: 1px solid #dddbe8; border-radius: 10px; padding: 12px 16px; background: white; }}
.card .label {{ color: {MUTED}; font-size: 13px; }}
.card .value {{ font-size: 26px; font-weight: 700; line-height: 1.35; }}
.half {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
.warn {{ border-left: 5px solid #b7791f; background: #fff8e8; padding: 10px 14px; border-radius: 6px; font-size: 14px; line-height: 1.75; }}
.verdict {{ border-left: 5px solid {PURPLE_MID}; background: {PURPLE_LIGHT}; padding: 12px 16px; border-radius: 6px; font-size: 15px; line-height: 1.8; }}
.line {{ position: relative; display: flex; justify-content: space-between; gap: 4px; padding: 4px 6px; }}
.line::before {{ content: ""; position: absolute; left: 24px; right: 24px; top: 50%; height: 5px; background: {PURPLE_MID}; opacity: .35; border-radius: 3px; }}
.line .v-btn {{ z-index: 1; min-width: 52px !important; padding: 0 6px !important; text-transform: none; letter-spacing: 0; }}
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
.modebar {{ display: none !important; }}
.leaflet-div-icon {{ background: transparent !important; border: none !important; }}
.v-tab, .page .v-btn {{ text-transform: none !important; letter-spacing: 0 !important; }}
.page ol, .page ul {{ padding-left: 24px !important; }}
@media (max-width: 860px) {{
  .half {{ grid-template-columns: minmax(0, 1fr); }}
  .line {{ flex-wrap: wrap; justify-content: flex-start; }}
  .line::before {{ display: none; }}
}}
"""


# ---------- 小元件 ----------

def show_html(text, classes=()):
    solara.HTML(tag="div", unsafe_innerHTML=text, classes=list(classes))


def heading(title, hint=""):
    show_html(f"<h2>{html.escape(title)}</h2>" + (f"<p class='hint'>{hint}</p>" if hint else ""))


def cards(items):
    """一排數字卡。items 是 (名稱, 數字, 補充說明) 的清單。"""
    body = "".join(f"<div class='card'><div class='label'>{a}</div><div class='value'>{b}</div>"
                   f"<div class='hint'>{c}</div></div>" for a, b, c in items)
    show_html(body, ["cards"])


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

@solara.component
def OverviewPage():
    info = data.info()
    show_html(f"<h1>{TITLE}</h1><div class='sub'>{SUBTITLE}</div>"
              f"<div class='answer'>{CONCLUSION}</div><div class='note'>{CONCLUSION_NOTE}</div>", ["hero"])
    cards([
        ("住宅交易", f"{info['住宅交易筆數']:,} 筆", "桃園市，2014 年 7 月至 2019 年 9 月"),
        ("可分析車站", f"{len(ANALYZED)} / {len(STATIONS)} 站", "步行 1,000 公尺內：" + "、".join(ANALYZED) + "。放寬到 1,200 公尺時加入 A18"),
        ("對照格", f"{info['捐贈池格數']} 格", "1 公里網格，不碰到車站步行範圍"),
        ("比較期間", "10 + 10 季", "通車前 2014Q3–2016Q4，通車後 2017Q2–2019Q3"),
    ])
    with solara.Div(classes=["half"]):
        with solara.Column(classes=["panel"], gap="8px"):
            heading("研究車站和步行 1,000 公尺範圍", "紫色是可分析的站，灰色是交易不足的站。<b>點車站看結果。</b>")
            sites = data.site_counts()["合計_不含2017Q1"]
            maps.OverviewMap(sites.to_dict(), open_station)
            show_html(f"<p class='hint'>圓越大，步行範圍內的住宅交易越多（不含 2017Q1）。沒有標數字的站最多 {sites[sites < 100].max()} 筆。</p>")
        with solara.Column(classes=["panel"], gap="12px"):
            heading("我們怎麼比較？")
            show_html("<ol class='body'>"
                      "<li>找出沒有捷運、交易夠多的 1 公里網格。</li>"
                      "<li>把其中幾格依比例混合，讓它在通車前的單價走勢接近車站周邊。這叫<b>合成控制法</b>。</li>"
                      "<li>通車後，拿車站的真實單價和這個「沒有捷運的版本」比，差距就是可能的影響。</li>"
                      "<li>再把每個對照格假裝成有捷運，看車站的差距是不是特別大。</li></ol>")
            heading("為什麼不能分析全部 12 站？")
            summary = data.site_counts().loc["A18"]
            wide = data.table("14_結果總表.csv")
            show_html(f"<p class='body'>每一季至少要有 {info['每季最少筆數']} 筆交易，單價才不會被一兩筆帶著走。"
                      f"例如 A18 全部有 {summary['合計_不含2017Q1']:,} 筆，但最少的一季只有 {summary['最少一季']} 筆，所以不能分析。</p>"
                      f"<p class='body'>我們另外把步行距離放寬到 1,200 公尺，讓 A18 也能分析。4 站的 p 值最小是 {wide['p值'].min():.2f}，都沒有明顯影響。</p>")
            heading("為什麼不用 DiD？")
            show_html("<p class='body'>DiD 要求兩組房價在通車前走勢平行。我們檢查後發現，結果會隨步行距離的選法改變，"
                      "所以改用合成控制法。</p>")
            with solara.Row(gap="10px", style={"flex-wrap": "wrap"}):
                solara.Button("看各站結果", color="primary", on_click=lambda: tab.set(STATION_TAB))
                solara.Button("自己調整 DiD 距離", outlined=True, color="primary", on_click=lambda: tab.set(DID_TAB))


# ---------- 第 2 頁：資料探索 ----------

STATS_ROWS = [("筆數", "筆數", "{:,.0f}"), ("單價中位數（萬元／坪）", "單價中位數_萬元坪", "{:.1f}"),
              ("單價標準差（萬元／坪）", "單價標準差_萬元坪", "{:.1f}"), ("面積中位數（坪）", "面積中位數_坪", "{:.1f}"),
              ("屋齡中位數（年）", "屋齡中位數_年", "{:.0f}"), ("含車位（%）", "含車位_%", "{:.0f}"),
              ("住宅大樓（%）", "住宅大樓_%", "{:.0f}")]


@solara.component
def EdaPage():
    show_html("<h2>資料長什麼樣子？</h2><p class='body'>這一頁只描述資料，說明哪些站可以分析、為什麼要先調整單價。"
              "<b>通車前後的不同，不能直接當成捷運的影響。</b></p>")
    with solara.Column(classes=["panel"], gap="6px"):
        heading("哪些站的交易夠多？", "步行 1,000 公尺內每季的住宅交易筆數。除了過渡期，每一季都有 5 筆以上才分析（粗體的站）。")
        with solara.Div(classes=["wide"]):
            solara.FigurePlotly(charts.count_heatmap(data.table("13_每季筆數.csv")))
        show_html("".join(f"<span class='swatch' style='background:{color};border:1px solid #d0cfda;box-sizing:border-box;"
                          f"{'margin-left:0' if low == 0 else ''}'></span>{name}" for low, name, color in charts.COUNT_LEVELS), ["hint"])

    name = eda_station.value
    with solara.Row(gap="12px", style={"align-items": "center", "flex-wrap": "wrap"}):
        solara.Text("和對照格比較的車站：")
        with solara.ToggleButtonsSingle(value=name, on_value=eda_station.set):
            for option in EDA_STATIONS:
                solara.Button(option, value=option, text=True)

    stats = data.table("13_敘述統計.csv").set_index(["比較組", "時期"])
    shares = data.table("13_屋齡型態組成.csv")
    columns = [(name, "通車前"), (name, "通車後"), ("捐贈池", "通車前"), ("捐贈池", "通車後")]
    with solara.Div(classes=["half"]):
        with solara.Column(classes=["panel"], gap="8px"):
            heading(f"{name} 和對照格的房子像不像？", "步行 1,000 公尺內。通車前 2014Q3–2016Q4，通車後 2017Q2–2019Q3，不含 2017Q1。")
            plain_table(["", f"{name} 通車前", f"{name} 通車後", "對照格 通車前", "對照格 通車後"],
                        [[label] + [style.format(stats.at[key, field]) for key in columns] for label, field, style in STATS_ROWS],
                        number_columns=(1, 2, 3, 4))
            show_html("<p class='hint'>單價是名目價格，還沒有扣除屋況差異。屋齡用年份相減，是約略值。"
                      + ("A18 在 1,000 公尺內有一季只有 2 筆，放寬到 1,200 公尺才能做合成控制法。" if name not in ANALYZED else "") + "</p>")
        with solara.Column(classes=["panel"], gap="8px"):
            before, after = [shares.set_index(["比較組", "時期"]).at[(name, period), "未滿3年"] for period in ["通車前", "通車後"]]
            heading("通車前後賣的房子一樣嗎？", f"{name} 屋齡未滿 3 年的交易，從 {before:.0f}% 變成 {after:.0f}%。")
            solara.FigurePlotly(charts.age_chart(shares, name), dependencies=[name])
            show_html("<p class='hint'>新屋通常比較貴。賣的房子變了，單價也會跟著變，所以比較前要先扣除屋齡、面積、車位和建物型態的差異。"
                      "「未滿 3 年」包含交易時還沒完工的房子；比例的分母包含屋齡不明的交易。</p>")


# ---------- 第 3 頁：車站分析 ----------

@solara.component
def StationLine():
    """像路線圖一樣的選站列。"""
    with solara.Div(classes=["line"]):
        for name in STATIONS:
            can_use = name in ANALYZED_BY_WALK[walk_limit.value]
            solara.Button(name, on_click=lambda name=name: choose(new_station=name), small=not can_use, rounded=True,
                          color=PURPLE if name == station.value else ("#d9d6f5" if can_use else "#ebebef"),
                          dark=name == station.value)


def verdict(row):
    """把數字翻成一段判讀。"""
    parts = []
    error, usual = row["通車前誤差_%"], row["對照組一般誤差_%"]
    if row["提醒"] == "沒貼好":
        parts.append(f"⚠ <b>沒貼好：</b>通車前平均差 {error:.1f}%，超過對照格一般誤差（{usual:.1f}%）的 2 倍。"
                     "合成單價沒有貼近真實單價，通車後的差距不可靠。")
    elif row["提醒"] == "可能湊中":
        parts.append(f"⚠ <b>可能湊中：</b>通車前誤差不到 1%。只有 10 季，卻有 {row['捐贈池格數']} 格可以挑，"
                     "貼得太準可能是湊出來的，不代表比較可靠。")
    rank, total = row["MSPE比值名次"].split("/")
    parts.append(f"<b>和對照格比：</b>{row['車站']} 的 MSPE 比值（通車後差距相對通車前誤差有多大）排第 {rank} 名，共 {total} 個，第 1 名最特別；p = {row['p值']:.2f}。"
                 + ("沒有達到 0.05，不能說通車有明顯影響。" if row["p值"] >= 0.05 else "低於 0.05，差距比多數對照格特別。"))
    return "<br>".join(parts)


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
    """同一種對照範圍下，1,000 和 1,200 公尺的結果並排。"""
    rows = []
    for site in ANALYZED_BY_WALK[1200]:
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
    with solara.Column(classes=["panel"], gap="8px"):
        heading("選一站", "深色和淺紫色的站可以分析，灰色的站交易不足。也可以直接點下面地圖上的車站。")
        StationLine()
        with solara.Row(gap="12px", style={"align-items": "center", "flex-wrap": "wrap"}):
            solara.Text("車站周邊的範圍：")
            with solara.ToggleButtonsSingle(value=walk_limit.value, on_value=lambda walk: choose(new_walk=walk)):
                for walk in WALK_LIMITS:
                    solara.Button(f"步行 {walk:,} 公尺{'（主要）' if walk == 1000 else ''}", value=walk, text=True)

    usable = ANALYZED_BY_WALK[walk_limit.value]
    if station.value not in usable:
        row = data.site_counts(walk_limit.value).loc[station.value]
        need = data.info()["每季最少筆數"]
        show_html(f"<b>{station.value} 不能分析。</b>步行 {walk_limit.value:,} 公尺內共有 {row['合計_不含2017Q1']:,} 筆住宅交易（不含 2017Q1），"
                  f"最少的一季只有 {row['最少一季']} 筆，不到每季 {need} 筆的標準。請改選 {'、'.join(usable)}。", ["warn"])
        if station.value in ANALYZED_BY_WALK[1200]:
            solara.Button(f"改用 1,200 公尺看 {station.value}", color="primary", on_click=lambda: choose(new_walk=1200))
    else:
        StationResult()


@solara.component
def StationResult():
    """可分析車站的數字卡、地圖、圖表和穩健性表。"""
    with solara.Row(gap="12px", style={"align-items": "center", "flex-wrap": "wrap"}):
        solara.Text("對照格的範圍：")
        with solara.ToggleButtonsSingle(value=pool.value, on_value=lambda name: choose(new_pool=name)):
            for name in POOLS:
                solara.Button(name, value=name, text=True)

    walk = walk_limit.value
    row = data.result(walk, station.value, pool.value)
    cards([
        ("① 通車前誤差（先看這個）", error_text(row["通車前誤差_%"]), f"越小越貼近；對照格一般是 {row['對照組一般誤差_%']:.1f}%"),
        ("② 通車後平均差距", signed(row["通車後差距_%"]), "真實單價比合成單價高（＋）或低（−）"),
        ("③ 安慰劑檢定 p 值", f"{row['p值']:.2f}", f"MSPE 比值排第 {row['MSPE比值名次'].replace('/', ' 名，共 ')} 個"),
    ])
    show_html(verdict(row), ["verdict"])

    series = data.pick("逐季單價.csv", walk, station.value, pool.value)
    placebo = data.pick("安慰劑差距.csv", walk, station.value, pool.value)
    keys = [walk, station.value, pool.value]
    with solara.Div(classes=["half"]):
        with solara.Column(classes=["panel"], gap="8px"):
            heading(f"{station.value} 用哪些格子合成？", f"{pool.value}共 {row['捐贈池格數']} 格可選，用到 {row['用到幾格']} 格。")
            maps.DonorMap(walk, station.value, pool.value, cell, lambda name: choose(new_station=name))
            CellInfo()
        with solara.Column(classes=["panel"], gap="8px"):
            heading("真實單價和合成單價", "通車前兩條線越貼近，通車後的比較才越可信。灰帶是 2017Q1 過渡季，不分析。")
            solara.FigurePlotly(solara.use_memo(lambda: charts.price_chart(series), keys), dependencies=keys)
            show_html("<p class='hint'>單價已扣除面積、車位、屋齡、建物型態的差異，是名目價格，沒有做物價平減。"
                      "合成單價採用「平移」做法：允許兩條線有固定的高低差，只比走勢。</p>")
    with solara.Div(classes=["half"]):
        with solara.Column(classes=["panel"], gap="8px"):
            heading("差距算特別大嗎？", "灰線是把沒有捷運的格子也做一次。橘線混在灰線裡，就表示差距不特別。")
            solara.FigurePlotly(solara.use_memo(lambda: charts.placebo_chart(series, placebo, station.value), keys),
                                dependencies=keys)
            show_html("<p class='hint'>虛線是對照格的第 5 和第 95 百分位，<b>不是信賴區間</b>。"
                      "超出圖框的對照格差距較大，沒有完整顯示。</p>")
        with solara.Column(classes=["panel"], gap="8px"):
            heading("換一種對照範圍，結果一樣嗎？", "每格是通車後差距、p 值和通車前誤差。點一格就切換。")
            RobustTable()
            original = data.table(data.walk_file("結果總表.csv", walk)).query("做法 == '原本'")
            low, high = original["p值"].min(), original["p值"].max()
            shown = "、".join(signed(data.result(walk, "A21", name, "原本")["通車後差距_%"]) for name in POOLS[:2])
            show_html(f"<p class='hint'>沒有平移的 {len(original)} 種組合，p 值是 {low:.2f}–{high:.2f}，結論相同；"
                      f"其中 A21 的差距在全桃園、10 公里內分別是 {shown}。"
                      "「沒貼好」指誤差超過對照格的 2 倍，這個門檻是本組自訂的。</p>")
    with solara.Column(classes=["panel"], gap="8px"):
        heading("步行距離放寬到 1,200 公尺，結論一樣嗎？", f"對照格的範圍：{pool.value}。筆數不含 2017Q1；「—」是交易不足，不能分析。")
        with solara.Div(classes=["wide"]):
            compare_walks()
        show_html("<p class='hint'>1,200 公尺是依筆數選的：在試過的距離裡，它是 A18 每季都滿 5 筆的最短距離。"
                  "不過本組決定做這個檢驗以前，已經看過 A18 的單價變化。"
                  "1,200 公尺包含了 1,000 公尺的交易，所以兩次結果<b>不是互相獨立的證據</b>。</p>")


# ---------- 第 4 頁：DiD ----------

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
    with solara.Row(gap="12px", style={"align-items": "center", "flex-wrap": "wrap"}):
        solara.Text("步行路網：")
        with solara.ToggleButtonsSingle(value=network.value, on_value=network.set):
            for name in did.NETWORKS:
                solara.Button(name, value=name, text=True)
        solara.Button("回到預設", text=True, color="primary", on_click=lambda: set_limits(1000, 1300, 2500))


def did_verdict(event):
    """平行趨勢檢定的判讀。"""
    if not event["ok"]:
        return f"⚠ <b>這組距離算不出來。</b>{event['reason']}"
    if event["p"] is None:
        return "⚠ <b>這組距離不能做聯合檢定。</b>網格數太少，無法同時檢定九個季度。"
    size = f"<br>迴歸用 {event['n']:,} 筆交易、{event['clusters']} 個網格、{len(event['stations'])} 個車站；處理組最少的一季有 {event['min_treat']} 筆。"
    if event["p"] < 0.05:
        text = f"p {'< 0.001' if event['p'] < 0.001 else '= %.3f' % event['p']}，<b>拒絕平行趨勢</b>。通車前兩組走勢已經不同，不適合用 DiD。"
    else:
        text = f"p = {event['p']:.3f}，<b>沒有拒絕平行趨勢</b>。這只代表證據不足，<b>不代表平行趨勢成立</b>。"
    return text + size


@solara.component
def DidPage():
    limits = (treat_max.value, control_min.value, control_max.value)
    keys = [network.value, *limits]
    result = solara.use_memo(lambda: data.did_result(network.value, *limits), keys)
    event, prices = result["event"], result["prices"]
    grid = data.table("11_DiD全部組合.csv")
    grid = grid[(grid["路網"] == network.value) & grid["p值"].notna()]
    rejected = int((grid["p值"] < 0.05).sum())

    show_html("<h2>DiD 的前提成立嗎？</h2><p class='body'>DiD 比較車站附近（處理組）和稍遠處（對照組）的房價變化，"
              "前提是<b>通車前兩組走勢平行</b>。拉動下面的距離，圖和檢定會重新計算。</p>")
    with solara.Div(classes=["half"]):
        with solara.Column(classes=["panel"], gap="6px"):
            heading("調整距離", "距離是到最近研究車站出口的步行距離。兩組中間的交易不使用。")
            LimitSliders()
            show_html(did_verdict(event), ["verdict"])
        with solara.Column(classes=["panel"], gap="6px"):
            heading("別只看目前這一組", f"{len(grid)} 種距離組合裡，有 {rejected} 種（{100 * rejected / len(grid):.0f}%）拒絕平行趨勢。"
                    "挑一組通過的來用，等於先看答案再選方法。")
            solara.FigurePlotly(charts.all_limits_chart(grid, *limits), dependencies=keys)
            show_html("<p class='hint'>每個點是一種組合；虛線是 p = 0.05，在線下就是拒絕。這些組合用的交易大量重疊，不是互相獨立的檢定。</p>")

    with solara.Column(classes=["panel"], gap="6px"):
        heading("事件研究：各季價差和 2016Q4 比", "平行趨勢成立時，通車前的紫色點應該都接近 0。直線是 95% 信賴區間。")
        if event["ok"]:
            solara.FigurePlotly(charts.event_chart(event), dependencies=keys)
        else:
            show_html(event["reason"], ["warn"])
        show_html("<p class='hint'>已控制面積、車位、用途登記、建物型態、屋齡、樓層和車站；標準誤以 1 公里網格群聚。"
                  "單看每一季的區間都包含 0，九季合起來檢定仍可能拒絕。"
                  "通車後的係數<b>不能直接當成捷運效果</b>，因為前提不穩定。</p>")

    with solara.Div(classes=["half"]):
        with solara.Column(classes=["panel"], gap="6px"):
            heading("每季單價中位數", "沒有扣除住宅特徵差異的名目單價，含 2017Q1。")
            solara.FigurePlotly(charts.did_price_chart(prices), dependencies=keys)
        with solara.Column(classes=["panel"], gap="6px"):
            heading("兩組的價差", "處理組減對照組的平均對數單價。通車前越水平，越接近平行。")
            solara.FigurePlotly(charts.did_gap_chart(prices), dependencies=keys)

    with solara.Column(classes=["panel"], gap="8px"):
        heading("步行範圍", "通車前的年份，是到未來車站位置的步行距離。")
        with solara.ToggleButtonsSingle(value=map_year.value, on_value=map_year.set):
            for year in range(2014, 2020):
                solara.Button(f"{year} 年底", value=year, text=True)
        maps.WalkMap(map_year.value, *limits)
        middle = (f"<span class='swatch' style='background:{GAP_ZONE}'></span>不使用 {limits[0]:,}–{limits[1]:,} 公尺"
                  if limits[0] < limits[1] else "")
        show_html(f"<span class='swatch' style='background:{TREAT};margin-left:0'></span>處理組 ≤ {limits[0]:,} 公尺{middle}"
                  f"<span class='swatch' style='background:{CONTROL}'></span>對照組 {limits[1]:,}–{limits[2]:,} 公尺", ["hint"])
        note = "檢定使用交易當年年底的路網。" if network.value == "當年路網" else "目前的檢定一律使用 2019 年底路網，其他年份只供對照。"
        show_html(f"<p class='hint'>每格約 20 公尺，只用於畫圖。{note}</p>")


# ---------- 第 5 頁：資料與限制 ----------

@solara.component
def DataPage():
    with solara.Div(classes=["half"]):
        with solara.Column(classes=["panel"], gap="8px"):
            heading("從原始資料到分析樣本", "單位：筆。資料是桃園市不動產買賣實價登錄。")
            steps = data.table("10_資料處理筆數.csv")
            plain_table(["步驟", "排除", "剩餘"],
                        [(r["步驟"], f"{r['排除筆數']:,}" if r["排除筆數"] else "—", f"{r['剩餘筆數']:,}") for _, r in steps.iterrows()],
                        number_columns=(1, 2))
        with solara.Column(classes=["panel"], gap="8px"):
            heading("各站步行範圍內的住宅交易", "單位：筆，不含 2017Q1。每一季都要有 5 筆以上才分析。")
            sites, wide = data.site_counts(), data.site_counts(1200)
            plain_table(["車站", "行政區", "1,000 公尺", "最少一季", "可分析", "1,200 公尺", "最少一季", "可分析"],
                        [(name, r["行政區"], f"{r['合計_不含2017Q1']:,}", r["最少一季"], r["可分析"],
                          f"{wide.at[name, '合計_不含2017Q1']:,}", wide.at[name, "最少一季"], wide.at[name, "可分析"])
                         for name, r in sites.iterrows()], number_columns=(2, 3, 5, 6))
    with solara.Column(classes=["panel"], gap="8px"):
        heading("使用限制")
        show_html("<ul class='body'>"
                  "<li><b>沒找到影響，不等於沒有影響。</b>合成單價大多貼得不夠準，較小的影響看不出來。</li>"
                  "<li><b>只代表 A17、A19、A21，以及放寬到 1,200 公尺的 A18。</b>其他 8 站有些季度交易不足，不能套用這個結論。</li>"
                  "<li><b>只到 2019 年 9 月。</b>不代表之後或現在的房價。</li>"
                  "<li><b>只看通車，不看宣布和施工。</b>房價若在通車前就先反應，這裡可能低估影響。</li>"
                  "<li><b>不能用來估計單一房屋的價格</b>，也不是投資建議。</li></ul>")
    with solara.Column(classes=["panel"], gap="8px"):
        heading("資料來源與方法")
        show_html("<ul class='body'>"
                  "<li>住宅交易：內政部不動產交易實價登錄。</li>"
                  "<li>步行路網：© OpenStreetMap contributors，各年底版本。合成控制法用 2016 年底路網，DiD 頁用各年底或 2019 年底路網。</li>"
                  "<li>行政界與地圖底圖（臺灣通用電子地圖，灰階）：內政部國土測繪中心。車站：© OpenStreetMap contributors。</li>"
                  "<li>平移做法：Ferman, B., & Pinto, C. (2021). Synthetic controls with imperfect pretreatment fit. "
                  "<i>Quantitative Economics, 12</i>(4), 1197–1221. "
                  "<a href='https://doi.org/10.3982/QE1596' target='_blank'>doi.org/10.3982/QE1596</a></li>"
                  "<li>平行趨勢檢定的限制：Roth, J. (2022). Pretest with caution: Event-study estimates after testing for parallel trends. "
                  "<i>American Economic Review: Insights, 4</i>(3), 305–322. "
                  "<a href='https://doi.org/10.1257/aeri.20210236' target='_blank'>doi.org/10.1257/aeri.20210236</a></li></ul>")


# ---------- 整個網頁 ----------

@solara.component
def Page():
    solara.Title("機捷通車與周邊房價")
    solara.Style(CSS)
    solara.lab.theme.themes.light.primary = PURPLE
    with solara.lab.Tabs(value=tab, grow=True, color=PURPLE, slider_color=PURPLE_MID):
        for name in TAB_NAMES:
            solara.lab.Tab(name)
    with solara.Column(classes=["page"], gap="16px"):
        [OverviewPage, EdaPage, StationPage, DidPage, DataPage][tab.value]()
