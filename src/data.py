"""讀取 data/ 裡的檔案。每個檔案只讀一次，之後直接重複使用。"""

import json
from functools import lru_cache

import numpy as np
import pandas as pd

from . import did
from .config import DATA_DIR, MAIN_WALK, METHOD, POOLS


@lru_cache(maxsize=None)
def table(name):
    """讀一個 CSV。"""
    return pd.read_csv(DATA_DIR / name, encoding="utf-8-sig")


@lru_cache(maxsize=None)
def layer(name):
    """讀一個 GeoJSON 圖層。"""
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def info():
    """讀設定說明檔。"""
    return json.loads((DATA_DIR / "10_說明.json").read_text(encoding="utf-8"))


def walk_file(name, walk):
    """合成控制的檔名：步行 1,000 公尺是 10_ 開頭，1,200 公尺是 14_ 開頭。"""
    return {1000: "10_", 1200: "14_"}[walk] + name


def pick(name, walk, station, pool, method=METHOD):
    """從合成控制的表裡，挑出一種步行距離、一站、一種捐贈池的列。"""
    data = table(walk_file(name, walk))
    keep = (data["車站"] == station) & (data["捐贈池"] == pool) & (data["做法"] == method)
    return data[keep]


def result(walk, station, pool, method=METHOD):
    """一種步行距離、一站、一種捐贈池的結果（誤差、差距、名次、p 值、提醒）。"""
    return pick("結果總表.csv", walk, station, pool, method).iloc[0]


def site_counts(walk=MAIN_WALK):
    """12 站的筆數表，以車站為索引。不含 2017Q1。"""
    return table({1000: "13_車站筆數.csv", 1200: "14_車站筆數.csv"}[walk]).set_index("車站")


def donor_count(walk=MAIN_WALK):
    """全桃園可以當對照的網格數。"""
    results = table(walk_file("結果總表.csv", walk))
    return int(results.loc[results["捐贈池"] == POOLS[0], "捐贈池格數"].iloc[0])


def lowest_p(walk=MAIN_WALK, pool=POOLS[0]):
    """一種步行距離和捐贈池下，所有車站的最小 p 值（平移版）。"""
    results = table(walk_file("結果總表.csv", walk))
    return results.loc[(results["做法"] == METHOD) & (results["捐贈池"] == pool), "p值"].min()


# ---------- DiD ----------

@lru_cache(maxsize=None)
def distance_grid():
    """每 20 公尺一格的步行距離；bounds 是地圖上的範圍。"""
    with np.load(DATA_DIR / "11_步行距離格網.npz") as file:
        return {key: file[key] for key in file.files}


@lru_cache(maxsize=64)
def did_result(treat, start, end):
    """算一組距離的季度房價和事件研究。算過的會記住，拉回來不用重算。"""
    trades = table("11_DiD精簡交易.csv.gz")
    sample = did.select_trades(trades, did.NETWORK_COLUMN, treat, start, end)
    return {"prices": did.quarterly_prices(sample), "event": did.event_study(sample)}


# ---------- 資料概況頁的熱度圖 ----------

def walk_counts(limit):
    """車站周邊：步行 limit 公尺內，12 站每季的筆數（2016 年底路網）。"""
    counts = table("15_各距離每季筆數.csv")
    return counts[counts["公尺"] == limit].set_index("車站")[did.QUARTERS]


def enough_stations(counts):
    """過渡期以外，每一季都有足夠筆數的站。"""
    lowest = counts[did.EVENT_QUARTERS].min(axis=1)
    return lowest.index[lowest >= info()["每季最少筆數"]].tolist()
