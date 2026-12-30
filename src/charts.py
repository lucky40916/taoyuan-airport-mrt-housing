"""所有 plotly 圖表。每個函式回傳一張圖，不碰介面狀態。"""

import numpy as np
import plotly.graph_objects as go

from .config import CONTROL, DONOR_COLOR, FULL_NAMES, GRID, INK, MUTED, POLICY, PURPLE, PURPLE_MID, REAL, SYNTHETIC, TREAT
from .did import EVENT_QUARTERS, PRE_QUARTERS, QUARTERS, REFERENCE, TRANSITION

FONT = "Noto Sans TC, Microsoft JhengHei, PingFang TC, sans-serif"
LIGHT_GRAY = "#b9b8c4"


def base_figure(y_title, height=360, quarters=True):
    """共用的版面：白底、淡格線、圖例在上方。"""
    fig = go.Figure()
    fig.update_layout(
        height=height, margin=dict(l=62, r=18, t=34, b=48), plot_bgcolor="white", paper_bgcolor="white",
        font=dict(family=FONT, size=13, color=INK), hoverlabel=dict(font_family=FONT), hovermode="x unified",
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, xanchor="left"), dragmode=False)
    fig.update_yaxes(title=y_title, gridcolor=GRID, zeroline=False)
    fig.update_xaxes(showgrid=False, linecolor=LIGHT_GRAY, ticks="outside", tickcolor=LIGHT_GRAY)
    if quarters:
        fig.update_xaxes(type="category", categoryorder="array", categoryarray=QUARTERS,
                         range=[-0.6, len(QUARTERS) - 0.4], tickvals=QUARTERS[::2], tickangle=-45)
        middle = QUARTERS.index(TRANSITION)
        fig.add_shape(type="rect", x0=middle - 0.5, x1=middle + 0.5, y0=0, y1=1, yref="paper",
                      fillcolor="#dddce4", opacity=0.6, line_width=0, layer="below")
        fig.add_annotation(x=middle, y=1, yref="paper", yanchor="top", text="通車", showarrow=False,
                           font=dict(size=11, color=MUTED))
    return fig


def signed(value):
    """加上正負號；四捨五入後是 0 就不加。"""
    return "0.0%" if abs(value) < 0.05 else f"{value:+.1f}%".replace("-", "−")


def with_gap(quarters, values):
    """補上 2017Q1 的空位，讓線在過渡季斷開。"""
    lookup = dict(zip(quarters, values))
    return [None if q not in lookup else float(lookup[q]) for q in QUARTERS]


# ---------- 研究介紹 ----------

PERIODS = [("通車前", "2014-07-01", "2016-12-31", "#e6e3fa"), ("過渡期", "2017-01-01", "2017-03-31", "#c9c7d3"),
           ("通車後", "2017-04-01", "2019-09-30", "#fbe9d9")]
# 時間軸標籤的位置：事件日期 → (標籤中心的年份, 高度)。事件太密，所以手動錯開；正的在上方，負的在下方
LABEL_SPOTS = {
    "1995-07-01": (1995.9, 1.0), "1996-10-01": (1997.2, 2.0), "1998-06-19": (1999.2, 1.0), "2003-05-24": (2002.6, 2.0),
    "2004-03-09": (2004.4, 1.0), "2006-06-26": (2007.0, 2.0), "2012-08-01": (2011.0, -1.0), "2014-06-27": (2012.0, -2.0),
    "2015-08-14": (2014.3, -1.0), "2016-01-01": (2016.2, -2.0), "2016-03-25": (2017.9, -1.0), "2016-11-20": (2013.6, 1.0),
    "2017-01-25": (2015.0, 2.0), "2017-02-02": (2018.4, 2.0), "2017-03-02": (2019.6, 1.0), "2023-07-31": (2023.3, 1.0),
}


def year_number(date):
    """日期換成小數年份，例如 2017-07-01 約是 2017.5。"""
    year, month, day = (int(part) for part in date.split("-"))
    return year + (month - 1) / 12 + (day - 1) / 365


def timeline_chart(events):
    """機捷里程碑（上方，紫色）和房市制度（下方，橘色）。"""
    fig = base_figure("", height=390, quarters=False)
    for name, start, end, color in PERIODS:
        fig.add_shape(type="rect", x0=year_number(start), x1=year_number(end), y0=-2.75, y1=2.75, fillcolor=color, line_width=0, layer="below")
    fig.add_shape(type="line", x0=1994.6, x1=2024.4, y0=0, y1=0, line=dict(color="#77758a", width=2), layer="below")
    for _, row in events.iterrows():
        color = POLICY if row["類別"] == "房市制度" else PURPLE_MID
        x, y = LABEL_SPOTS[row["日期"]]
        fig.add_annotation(x=year_number(row["日期"]), y=0, ax=x, ay=y, xref="x", yref="y", axref="x", ayref="y",
                           text=f"{row['日期文字']}<br><b>{row['短標題']}</b>", font=dict(size=11, color=INK), align="center",
                           showarrow=True, arrowhead=0, arrowwidth=1.2, arrowcolor=color, bgcolor="white", bordercolor=color, borderwidth=1, borderpad=3)
    for label, color, keep in [("機場捷運", PURPLE_MID, events["類別"] != "房市制度"), ("房市制度", POLICY, events["類別"] == "房市制度")]:
        part = events[keep]
        fig.add_scatter(x=[year_number(d) for d in part["日期"]], y=[0] * len(part), mode="markers", name=label,
                        marker=dict(size=11, color=color, line=dict(color="white", width=1.5)),
                        customdata=part[["日期文字", "事件", "資料來源"]].to_numpy().tolist(),
                        hovertemplate="%{customdata[0]}<br>%{customdata[1]}<br>來源：%{customdata[2]}<extra></extra>")
    fig.update_layout(hovermode="closest", showlegend=False, margin=dict(l=8, r=8, t=6, b=30))
    fig.update_xaxes(range=[1994.4, 2024.6], tickvals=list(range(1996, 2025, 2)), ticktext=[str(y) for y in range(1996, 2025, 2)])
    fig.update_yaxes(range=[-2.75, 2.75], visible=False)
    return fig


def monthly_chart(monthly):
    """清理後每月交易筆數；綠底是分析期間。"""
    fig = base_figure("交易筆數（筆）", height=372, quarters=False)
    fig.add_bar(x=monthly["交易月份"] + "-15", y=monthly["交易筆數"], marker_color="#8b83d6", name="",
                hovertemplate="%{x|%Y 年 %m 月}<br>%{y:,} 筆<extra></extra>")
    fig.add_shape(type="rect", x0="2014-07-01", x1="2019-10-01", y0=0, y1=1, yref="paper", fillcolor="#cfe6d8", opacity=0.55, line_width=0, layer="below")
    fig.add_annotation(x="2017-02-15", y=1, yref="paper", yanchor="bottom", text="綠底：分析期間 2014-07 至 2019-09", showarrow=False, font=dict(size=12, color=INK))
    fig.update_layout(showlegend=False, bargap=0.15, hovermode="closest", margin=dict(l=58, r=8, t=28, b=44))
    fig.update_xaxes(type="date", dtick="M12", tickformat="%Y", range=["2012-10-01", "2020-03-01"], title="交易月份（依交易日期）")
    fig.update_yaxes(tickformat=",")
    return fig


# ---------- 資料概況 ----------

# 每季筆數的分級：(下限, 名稱, 顏色)。不足 5 筆用淡粉色，其他越深越多
COUNT_LEVELS = [(0, "0 筆", "#f7f7fa"), (1, "1–4 筆（不足）", "#f9dfe5"), (5, "5–9 筆", "#dcd9f7"),
                (10, "10–29 筆", "#b3adea"), (30, "30–99 筆", "#7a72cf"), (100, "100 筆以上", "#3C3489")]
TRANSITION_COLOR = "#dfdee6"      # 熱度圖的過渡期，不套分級顏色
AGE_COLORS = {"未滿3年": "#dcd9f7", "3–9年": "#a49de3", "10–19年": "#6a61c4", "20年以上": "#3C3489", "不明": "#c9c8d1"}
# 建物型態沒有大小順序，所以用不同顏色，不用深淺。配色同 05_專題資料取得_1.ipynb
TYPE_COLORS = {"住宅大樓": "#8EBCE6", "華廈": "#9FD0B5", "公寓": "#B9A5D2", "透天厝": "#F1C66F", "套房": "#E59BB1"}
MIX_COLORS = {"屋齡": AGE_COLORS, "建物型態": TYPE_COLORS}
WHITE_TEXT = ["10–19年", "20年以上"]      # 底色較深，數字用白色


def count_heatmap(counts, enough):
    """12 站每一季的交易筆數。counts 每列一站，enough 是每季都夠的站，用粗體。"""
    fig = base_figure("", height=430)
    table = counts[QUARTERS]
    level = sum((table >= low).astype(int) for low, _, _ in COUNT_LEVELS) - 1
    level[TRANSITION] = len(COUNT_LEVELS)                   # 過渡期自成一級，畫成灰色
    colors = [color for _, _, color in COUNT_LEVELS] + [TRANSITION_COLOR]
    scale = []
    for i, color in enumerate(colors):
        scale += [[i / len(colors), color], [(i + 1) / len(colors), color]]
    notes = [[[FULL_NAMES[name], "（過渡期，不分析）" if q == TRANSITION else ""] for q in QUARTERS] for name in table.index]
    fig.add_heatmap(x=QUARTERS, y=table.index.tolist(), z=level.to_numpy().tolist(), customdata=notes,
                    zmin=-0.5, zmax=len(colors) - 0.5, colorscale=scale, showscale=False, xgap=2, ygap=2,
                    text=table.to_numpy().tolist(), texttemplate="%{text}", textfont_size=11,
                    hovertemplate="%{customdata[0]}｜%{x}%{customdata[1]}<br>%{text} 筆<extra></extra>")
    fig.update_layout(hovermode="closest", margin=dict(l=112, r=10, t=26, b=60))
    fig.layout.shapes = ()
    fig.update_xaxes(tickvals=QUARTERS, range=[-0.5, len(QUARTERS) - 0.5])
    # automargin=False：邊距固定，左邊才不會多出一塊空白
    fig.update_yaxes(autorange="reversed", showgrid=False, type="category", automargin=False,
                     tickvals=table.index.tolist(),
                     ticktext=[f"<b>{FULL_NAMES[name]}</b>" if name in enough else FULL_NAMES[name] for name in table.index])
    fig.layout.annotations[0].update(text="通車過渡期", yanchor="bottom", yshift=2, font=dict(size=12, color=INK))
    return fig


def mix_chart(shares, groups, kind):
    """各組通車前後的組成，每組兩條。kind 是「屋齡」或「建物型態」。"""
    fig = base_figure("", height=480, quarters=False)
    data = shares.set_index(["比較組", "時期"])
    rows = [(group, period) for group in groups for period in ("通車前", "通車後")]
    labels = [f"{group} {period}" for group, period in rows]
    places = [i + (i // 2) * 0.5 for i in range(len(rows))]          # 每組之間多空半格，看得出哪兩條是同一組
    for name, color in MIX_COLORS[kind].items():
        values = [float(data.at[row, name]) for row in rows]
        fig.add_bar(x=values, y=places, customdata=labels, orientation="h", name=name, width=0.76,
                    marker=dict(color=color, line=dict(color="white", width=2)),
                    text=[f"{v:.0f}%" if v >= 8 else "" for v in values], textposition="inside", insidetextanchor="middle",
                    textangle=0, textfont=dict(color="white" if name in WHITE_TEXT else INK),
                    hovertemplate="%{customdata}｜" + name + " %{x:.1f}%<extra></extra>")
    fig.update_layout(barmode="stack", hovermode="closest", margin=dict(l=96, r=14, t=44, b=44),
                      legend=dict(traceorder="normal"))
    fig.update_xaxes(title="占交易筆數（%）", range=[0, 100.5])
    fig.update_yaxes(range=[places[-1] + 0.6, -0.6], tickvals=places, ticktext=labels, showgrid=False)
    return fig


# 單價分布的顏色：(通車前, 通車後)。車站用網站的紫色，捐贈池用和範圍圖相同的藍色
VIOLIN_COLORS = {"車站周邊": ("#a49de3", PURPLE_MID), "捐贈池": ("#9dc0e4", DONOR_COLOR)}
VIOLIN_TOP = 50                   # 縱軸只畫到 50 萬元／坪，和 data/21_ 的曲線相同


def faded(color, opacity):
    """把 #rrggbb 變成半透明的顏色。"""
    red, green, blue = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({red},{green},{blue},{opacity})"


def price_violin(curves, points, summary):
    """4 站和捐贈池的單價分布。每組一個小提琴，左半是通車前，右半是通車後；4 站再畫出每筆交易的點。"""
    fig = base_figure("單價（萬元／坪）", height=500, quarters=False)
    groups = list(dict.fromkeys(summary["比較組"]))
    numbers = summary.set_index(["比較組", "時期"])
    size = 0.46                                             # 半邊最寬是多少（兩組之間的距離是 1）
    for i, group in enumerate(groups):
        colors = VIOLIN_COLORS["捐贈池" if group == "捐贈池" else "車站周邊"]
        for period, side, color in (("通車前", -1, colors[0]), ("通車後", 1, colors[1])):
            row = numbers.loc[(group, period)]
            curve = curves[(curves["比較組"] == group) & (curves["時期"] == period)]
            dots = points[(points["比較組"] == group) & (points["時期"] == period) & (points["單價_萬元坪"] <= VIOLIN_TOP)]
            price, edge = curve["單價_萬元坪"].to_numpy(), i + side * curve["相對寬度"].to_numpy() * size
            middle, low, high = row["單價中位數_萬元坪"], row["單價Q1_萬元坪"], row["單價Q3_萬元坪"]
            note = f"{row['筆數']:,.0f} 筆<br>中位數 {middle:.1f}<br>中間一半的交易：{low:.1f}–{high:.1f}"
            fig.add_scatter(x=[i, *edge, i, i], y=[price[0], *price, price[-1], price[0]], mode="lines", fill="toself",
                            fillcolor=faded(color, 0.45), line=dict(color="#26243a", width=1), hoveron="fills", showlegend=False,
                            hoverinfo="text" if dots.empty else "skip", text=f"<b>{group} {period}</b><br>全部 {note}")
            if not dots.empty:
                fig.add_scatter(x=i + side * dots["左右位置"].abs().to_numpy() * size, y=dots["單價_萬元坪"], mode="markers", showlegend=False,
                                marker=dict(color=color, size=3.2, opacity=0.55),
                                hovertemplate=f"<b>{group} {period}</b><br>這一筆 %{{y:.1f}} 萬元／坪<br>全部 {note}<extra></extra>")
            # 三條短線：粗的是中位數，細的是 Q1 和 Q3。底下墊白邊，才不會被點蓋住
            ends = dict(x0=i + side * 0.03, x1=i + side * 0.12)
            for level, width in ((low, 1.4), (high, 1.4), (middle, 3.5)):
                fig.add_shape(type="line", y0=level, y1=level, line=dict(color="white", width=width + 2), **ends)
                fig.add_shape(type="line", y0=level, y1=level, line=dict(color="black", width=width), **ends)
            # 中位數寫在粗線旁邊，淡白底讓數字不會和點混在一起
            fig.add_annotation(x=i + side * 0.135, y=middle, xanchor="left" if side > 0 else "right", yanchor="middle", showarrow=False,
                               text=f"<b>{middle:.1f}</b>", font=dict(size=13, color="black"), bgcolor="rgba(255,255,255,0.8)", borderpad=1)
            fig.add_annotation(x=i + side * 0.22, y=0, yref="paper", yanchor="top", yshift=-6, showarrow=False,
                               text=f"{period}<br>n = {row['筆數']:,.0f}", font=dict(size=12, color="black"))
        fig.add_annotation(x=i, y=0, yref="paper", yanchor="top", yshift=-46, showarrow=False,
                           text=f"<b>{FULL_NAMES.get(group, group)}</b>", font=dict(size=14, color="black"))
    fig.update_layout(hovermode="closest", margin=dict(l=64, r=10, t=12, b=78),
                      hoverlabel=dict(bgcolor="white", bordercolor=LIGHT_GRAY, font=dict(family=FONT, size=13, color=INK)))
    frame = dict(zeroline=False, showline=True, mirror=True, linecolor="black", linewidth=1.2)      # 四邊都有框線
    fig.update_xaxes(range=[-0.55, len(groups) - 0.45], showticklabels=False, showgrid=False, ticks="", **frame)
    fig.update_yaxes(range=[0, VIOLIN_TOP], tickvals=list(range(0, VIOLIN_TOP + 1, 10)), ticks="outside", tickcolor="black", ticklen=5,
                     tickfont=dict(size=12, color="black"), title_font=dict(size=14, color="black"), **frame)
    return fig


# ---------- 合成控制 ----------

def price_chart(series):
    """實際單價和合成單價。"""
    fig = base_figure("調整後單價（萬元／坪）", height=430)
    lines = [("實際單價", "真實單價_萬元坪", REAL, "solid"), ("合成單價（平移）", "合成單價_萬元坪", SYNTHETIC, "dash")]
    for name, column, color, dash in lines:
        fig.add_scatter(x=QUARTERS, y=with_gap(series["季度"], series[column]), name=name, mode="lines+markers",
                        line=dict(color=color, width=2, dash=dash), marker=dict(size=7), connectgaps=False,
                        hovertemplate="%{y:.1f} 萬元／坪")
    return fig


def placebo_chart(series, placebo, station):
    """這一站的差距，和捐贈池的網格比。"""
    fig = base_figure("實際比合成高多少（%）")
    quarter_columns = [q for q in QUARTERS if q in placebo.columns]
    # 所有捐贈池網格併成一條線，中間用空值斷開，畫起來比較快
    x_all, y_all = [], []
    for row in placebo[quarter_columns].itertuples(index=False):
        x_all += QUARTERS + [QUARTERS[-1]]
        y_all += with_gap(quarter_columns, row) + [None]
    fig.add_scatter(x=x_all, y=y_all, mode="lines", line=dict(color="rgba(150,148,168,0.28)", width=1),
                    name=f"{len(placebo)} 個捐贈池網格", hoverinfo="skip", connectgaps=False)
    for name, column in [("捐贈池第 95 百分位", "安慰劑差距P95_%"), ("捐贈池第 5 百分位", "安慰劑差距P5_%")]:
        fig.add_scatter(x=QUARTERS, y=with_gap(series["季度"], series[column]), mode="lines", name=name,
                        line=dict(color=MUTED, width=1.2, dash="dot"), hovertemplate="%{y:.1f}%",
                        showlegend=False, connectgaps=False)
    fig.add_scatter(x=QUARTERS, y=with_gap(series["季度"], series["差距_%"]), mode="lines+markers", name=station,
                    line=dict(color=REAL, width=2.6), marker=dict(size=7), hovertemplate="%{y:.1f}%", connectgaps=False)
    fig.add_hline(y=0, line=dict(color=INK, width=1))
    # 少數捐贈池網格的差距很大，y 軸以 5～95 百分位和這一站為準
    limit = max(series[["差距_%", "安慰劑差距P5_%", "安慰劑差距P95_%"]].abs().max()) * 1.6
    fig.update_yaxes(range=[-limit, limit])
    return fig


# ---------- DiD ----------

def did_price_chart(prices):
    """處理組、對照組的季度單價中位數。"""
    fig = base_figure("單價中位數（萬元／坪）", height=330)
    for group, color, dash in [("處理組", TREAT, "solid"), ("對照組", CONTROL, "dash")]:
        fig.add_scatter(x=QUARTERS, y=prices[group + "單價"].tolist(), name=group, mode="lines+markers",
                        line=dict(color=color, width=2, dash=dash), marker=dict(size=7),
                        customdata=prices[group + "筆數"].tolist(),
                        hovertemplate="%{y:.1f} 萬元／坪（%{customdata:,} 筆）")
    return fig


def did_gap_chart(prices):
    """兩組平均對數單價的差。通車前如果平行，這條線應該接近水平。"""
    fig = base_figure("平均對數單價差", height=330)
    fig.add_scatter(x=QUARTERS, y=prices["對數單價差"].tolist(), mode="lines+markers", name="處理組－對照組",
                    line=dict(color=PURPLE, width=2), marker=dict(size=7), hovertemplate="%{y:.3f}")
    fig.add_hline(y=0, line=dict(color=LIGHT_GRAY, width=1))
    fig.update_yaxes(rangemode="tozero")
    return fig


def event_chart(event):
    """事件研究係數和 95% 信賴區間。通車前用深色，通車後用灰色。"""
    fig = base_figure("相對 2016Q4 的對數單價差", height=400)
    data = event["table"].set_index("季度")
    after = [q for q in EVENT_QUARTERS if q > TRANSITION]
    for quarters, name, color in [(PRE_QUARTERS, "通車前（檢定用這 9 季）", PURPLE), (after, "通車後（不當成捷運效果）", "#8d8b9b")]:
        part = data.loc[quarters]
        fig.add_scatter(
            x=quarters, y=part["係數"].tolist(), mode="markers", name=name, marker=dict(size=9, color=color),
            error_y=dict(type="data", array=(part["上限"] - part["係數"]).tolist(), color=color, thickness=1.6, width=4),
            customdata=part[["下限", "上限"]].to_numpy().tolist(),
            hovertemplate="%{y:.3f}（95% 信賴區間 %{customdata[0]:.3f} 到 %{customdata[1]:.3f}）")
    fig.add_scatter(x=[REFERENCE], y=[0], mode="markers", name="參考季 2016Q4",
                    marker=dict(size=11, symbol="diamond-open", color=INK, line_width=2), hovertemplate="參考季，固定為 0")
    fig.add_hline(y=0, line=dict(color=INK, width=1, dash="dash"))
    return fig


def all_limits_chart(grid, treat, start, end):
    """所有拉桿組合的 p 值，標出目前這一組。"""
    fig = base_figure("通車前聯合檢定 p 值", height=330, quarters=False)
    fig.update_layout(hovermode="closest")
    label = [f"處理組 ≤ {t:,}<br>對照組 {s:,}–{e:,} 公尺<br>p = {p:.4f}" for t, s, e, p in
             zip(grid["處理組上限_m"], grid["對照組起點_m"], grid["對照組上限_m"], grid["p值"])]
    fig.add_scatter(x=grid["處理組上限_m"].tolist(), y=grid["p值"].tolist(), mode="markers", name="其他距離組合",
                    marker=dict(size=8, color="rgba(110,108,130,0.32)"), text=label, hovertemplate="%{text}<extra></extra>")
    now = grid[(grid["處理組上限_m"] == treat) & (grid["對照組起點_m"] == start) & (grid["對照組上限_m"] == end)]
    if len(now):
        fig.add_scatter(x=now["處理組上限_m"].tolist(), y=now["p值"].tolist(), mode="markers", name="目前這組",
                        marker=dict(size=15, color=REAL, line=dict(color="white", width=2)),
                        hovertemplate="目前這組：p = %{y:.4f}<extra></extra>")
    fig.add_hline(y=0.05, line=dict(color=INK, width=1.2, dash="dash"))
    fig.update_xaxes(title="處理組上限（公尺）", tickvals=list(range(500, 1501, 100)), range=[440, 1560])
    fig.update_yaxes(range=[-0.03, 1.02])
    return fig
