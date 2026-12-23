"""DiD 頁的計算：依使用者選的步行距離分組，重做 07 的季度房價與事件研究。

模型和 07 的「住宅特徵調整」相同：
    對數單價 = 季度 + 處理組 + 處理組×季度 + 研究站 + 住宅特徵
參考季是 2016Q4，標準誤以 1 公里網格群聚（CR1），2017Q1 過渡季不放進迴歸。
"""

import numpy as np
import pandas as pd
from scipy import linalg, stats

QUARTERS = [f"{year}Q{q}" for year in range(2014, 2020) for q in range(1, 5)][2:23]   # 2014Q3～2019Q3
TRANSITION = "2017Q1"
REFERENCE = "2016Q4"
EVENT_QUARTERS = [q for q in QUARTERS if q != TRANSITION]
PRE_QUARTERS = [q for q in EVENT_QUARTERS if q < REFERENCE]
TO_WAN_PER_PING = 3.305785 / 10000      # 元/平方公尺 換成 萬元/坪

NETWORK, NETWORK_COLUMN = "當年路網", "年度"      # 用交易當年年底的步行路網

# 拉桿範圍（公尺）
TREAT_OPTIONS = list(range(500, 1501, 100))
START_OPTIONS = list(range(500, 2001, 100))
END_OPTIONS = list(range(1000, 5001, 500))
MIN_WIDTH = 500                         # 對照組範圍至少要有多寬


def valid_limits(treat, start, end):
    """處理組上限 ≤ 對照組起點，而且對照組至少 500 公尺寬。"""
    return treat <= start and start + MIN_WIDTH <= end


def select_trades(trades, prefix, treat, start, end):
    """依步行距離挑出處理組（1）和對照組（0）。中間的間隔區不用。"""
    distance = trades[prefix + "_m"]
    is_treat = distance <= treat                            # 包含上限
    is_control = (distance > start) & (distance <= end)     # 不含起點、包含上限
    sample = trades[is_treat | is_control].copy()
    sample["處理組"] = is_treat[is_treat | is_control].astype(int)
    sample["研究站"] = sample[prefix + "_站"]
    return sample


def quarterly_prices(sample):
    """每季兩組的單價中位數、筆數，以及平均對數單價的差。過渡季保留。"""
    data = sample[["季度", "處理組", "對數單價"]].copy()
    data["單價"] = np.exp(data["對數單價"]) * TO_WAN_PER_PING
    groups = data.groupby(["季度", "處理組"])
    median = groups["單價"].median().unstack().reindex(index=QUARTERS, columns=[1, 0])
    count = groups.size().unstack().reindex(index=QUARTERS, columns=[1, 0]).fillna(0).astype(int)
    mean_log = groups["對數單價"].mean().unstack().reindex(index=QUARTERS, columns=[1, 0])
    return pd.DataFrame({
        "處理組單價": median[1], "對照組單價": median[0],
        "處理組筆數": count[1], "對照組筆數": count[0],
        "對數單價差": mean_log[1] - mean_log[0],
    })


def supported_stations(sample):
    """通車前、後，兩組都至少有一筆交易的車站（同 07 的共同支持站）。"""
    data = sample[sample["季度"] != TRANSITION]
    period = np.where(data["季度"] > TRANSITION, "通車後", "通車前")
    counts = data.groupby(["研究站", period, "處理組"]).size().unstack([1, 2], fill_value=0)
    if counts.shape[1] < 4:
        return []
    return counts.index[(counts > 0).all(axis=1)].tolist()


def _dummies(values):
    """類別變數轉成 0/1，第一個類別當參考。"""
    return pd.get_dummies(values.astype(str), drop_first=True, dtype=float).to_numpy()


def event_study(sample):
    """事件研究。算得出來時 ok=True；否則 reason 說明原因。"""
    stations = supported_stations(sample)
    if not stations:
        return {"ok": False, "reason": "沒有任何車站在通車前後兩組都有交易。"}
    data = sample[(sample["季度"] != TRANSITION) & sample["研究站"].isin(stations)]

    counts = pd.crosstab(data["季度"], data["處理組"]).reindex(index=EVENT_QUARTERS, columns=[0, 1], fill_value=0)
    if (counts == 0).any().any():
        return {"ok": False, "reason": "有些季度的處理組或對照組沒有交易，請放寬距離。"}

    # 設計矩陣：截距、處理組、季度、處理組×季度、住宅特徵
    treat = data["處理組"].to_numpy(dtype=float)
    quarter = data["季度"].to_numpy()
    shown = [q for q in EVENT_QUARTERS if q != REFERENCE]
    quarter_columns = np.column_stack([quarter == q for q in shown]).astype(float)
    columns = [np.ones(len(data)), treat, quarter_columns, quarter_columns * treat[:, None],
               data["對數面積"], data["含車位"]]
    if data["用途未明"].nunique() > 1:
        columns.append(data["用途未明"])
    # 整棟交易的樓層已由建物型態控制，併入參考類別（同 07）
    floor = data["樓層類型"].replace({"整棟": "1至3層"})
    columns += [_dummies(data["研究站"]), _dummies(data["建物型態"]), _dummies(data["屋齡類型"]), _dummies(floor)]
    x = np.column_stack(columns).astype(float)
    y = data["對數單價"].to_numpy(dtype=float)

    # 先確認欄位沒有完全重疊，再估計
    cross = x.T @ x
    scale = np.sqrt(np.diag(cross))
    eigen = np.linalg.eigvalsh(cross / np.outer(scale, scale))
    if eigen[0] < 1e-10 * eigen[-1]:
        return {"ok": False, "reason": "這組樣本的變數完全重疊，模型估不出來。"}
    inverse = linalg.inv(cross)
    beta = inverse @ (x.T @ y)
    residual = y - x @ beta

    # CR1 群聚穩健共變異矩陣
    codes = pd.factorize(data["群聚"])[0]
    clusters = codes.max() + 1
    n, k = x.shape
    scores = np.zeros((clusters, k))
    np.add.at(scores, codes, x * residual[:, None])
    covariance = clusters / (clusters - 1) * (n - 1) / (n - k) * inverse @ (scores.T @ scores) @ inverse

    first = 2 + len(shown)
    event = slice(first, first + len(shown))
    table = pd.DataFrame({"季度": shown, "係數": beta[event],
                          "標準誤": np.sqrt(np.diag(covariance)[event].clip(min=0))})
    table.loc[len(table)] = [REFERENCE, 0.0, 0.0]
    table = table.set_index("季度").loc[EVENT_QUARTERS].reset_index()
    critical = stats.t.ppf(0.975, clusters - 1)
    table["下限"] = table["係數"] - critical * table["標準誤"]
    table["上限"] = table["係數"] + critical * table["標準誤"]

    # 聯合檢定：通車前九個係數是否同時為 0
    position = [first + shown.index(q) for q in PRE_QUARTERS]
    pre_cov = covariance[np.ix_(position, position)]
    f_value = p_value = None
    if clusters > len(position) and np.linalg.matrix_rank(pre_cov) == len(position):
        f_value = float(beta[position] @ linalg.solve(pre_cov, beta[position]) / len(position))
        p_value = float(stats.f.sf(f_value, len(position), clusters - 1))
    return {"ok": True, "table": table, "p": p_value, "F": f_value, "n": n, "clusters": int(clusters),
            "stations": stations, "min_treat": int(counts[1].min())}
