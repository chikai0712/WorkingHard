"""
選股篩選規則（移植自 tw-stock-analyzer 的評分邏輯，以 Python 重寫）

輸入：日 K DataFrame（index=date，欄位 open/high/low/close/volume，至少 21 根）
輸出：指標快照 + 健康分數 + 篩選標籤 + 規則建議
"""

from typing import Any, Dict, Optional

import numpy as np
import pandas as pd


def _rsi(close: pd.Series, n: int = 14) -> pd.Series:
    """Wilder RSI"""
    diff = close.diff()
    gain = diff.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    loss = (-diff.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    rs = gain / loss.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(100.0)


def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    c = d["close"]
    for n in (5, 10, 20, 60):
        d[f"ma{n}"] = c.rolling(n).mean()
    d["rsi14"] = _rsi(c, 14)
    ema12, ema26 = c.ewm(span=12, adjust=False).mean(), c.ewm(span=26, adjust=False).mean()
    d["macd"] = ema12 - ema26
    d["macd_signal"] = d["macd"].ewm(span=9, adjust=False).mean()
    d["macd_hist"] = d["macd"] - d["macd_signal"]
    std20 = c.rolling(20).std()
    d["bb_upper"], d["bb_lower"] = d["ma20"] + 2 * std20, d["ma20"] - 2 * std20
    low9, high9 = d["low"].rolling(9).min(), d["high"].rolling(9).max()
    rsv = ((c - low9) / (high9 - low9).replace(0, np.nan) * 100).fillna(50)
    d["k"] = rsv.ewm(alpha=1 / 3, adjust=False).mean()
    d["d"] = d["k"].ewm(alpha=1 / 3, adjust=False).mean()
    d["vol_ratio"] = d["volume"] / d["volume"].rolling(5).mean()
    rng = (d["high"] - d["low"]).replace(0, np.nan)
    d["ibs"] = ((c - d["low"]) / rng).fillna(0.5)
    d["change_pct"] = c.pct_change() * 100
    return d


def _r(x, n=2):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), n)


def evaluate(df: pd.DataFrame, inst: Optional[Dict[str, float]] = None,
             market_bull: bool = True) -> Dict[str, Any]:
    if df is None or len(df) < 21:
        raise ValueError("日 K 不足 21 根，無法評估")
    d = compute_indicators(df)
    t, y = d.iloc[-1], d.iloc[-2]
    price, ma5, ma20, rsi, vr, ibs = t.close, t.ma5, t.ma20, t.rsi14, t.vol_ratio, t.ibs
    chg = t.change_pct

    health = 0
    health += 25 if price >= ma20 else 0
    health += 15 if price >= ma5 else 0
    if 50 <= rsi <= 75:
        health += 30
    elif rsi > 75 or 35 <= rsi < 50:
        health += 15
    else:
        health += 5
    health += 15 if vr >= 1.2 else 0
    health += 15 if chg > 0 else 0

    body = abs(t.close - t.open)
    upper = t.high - max(t.open, t.close)
    lower = min(t.open, t.close) - t.low
    kline = {
        "big_yang": bool(t.close > t.open and body / t.open > 0.03),
        "big_yin": bool(t.close < t.open and body / t.open > 0.03),
        "long_upper_shadow": bool(upper > body * 1.5 and upper > t.close * 0.01),
        "long_lower_shadow": bool(lower > body * 1.5 and lower > t.close * 0.01),
        "gap_up": bool(t.low > y.high),
        "gap_down": bool(t.high < y.low),
    }

    score, tags = 0, []
    if price > ma20:
        tags.append("above_ma20"); score += 1
    elif price < ma20:
        tags.append("below_ma20"); score -= 1
    score += 1 if rsi > 50 else (-1 if rsi < 50 else 0)
    if vr >= 1.5:
        tags.append("volume_spike"); score += 1
    if rsi < 30:
        tags.append("oversold")
    if rsi > 70:
        tags.append("overbought")
    if ibs <= 0.2:
        tags.append("ibs_low")
    if ibs >= 0.8:
        tags.append("ibs_high")
    if inst:
        if inst.get("foreign", 0) > 0: tags.append("foreign_buy")
        if inst.get("foreign", 0) < 0: tags.append("foreign_sell")
        if inst.get("trust", 0) > 0: tags.append("trust_buy")
        if inst.get("trust", 0) < 0: tags.append("trust_sell")
    if price > ma20 and score >= 2:
        tags.append("buy_signal")
    if price < ma20 and score <= -2:
        tags.append("sell_signal")

    if price > ma20 and rsi > 55:
        suggestion = "strong_buy"
    elif price > ma20:
        suggestion = "lean_long"
    elif price < ma20 and rsi < 45:
        suggestion = "strong_sell"
    elif price < ma20:
        suggestion = "lean_short"
    else:
        suggestion = "neutral"
    if not market_bull and suggestion == "strong_buy":
        suggestion = "neutral"

    last20 = d.tail(20)
    return {
        "as_of": str(d.index[-1]),
        "price": _r(price), "change_pct": _r(chg),
        "ma5": _r(ma5), "ma10": _r(t.ma10), "ma20": _r(ma20), "ma60": _r(t.ma60),
        "dist_ma20_pct": _r((price / ma20 - 1) * 100),
        "rsi14": _r(rsi, 1), "k": _r(t.k, 1), "d": _r(t.d, 1),
        "macd": _r(t.macd, 3), "macd_signal": _r(t.macd_signal, 3), "macd_hist": _r(t.macd_hist, 3),
        "bb_upper": _r(t.bb_upper), "bb_lower": _r(t.bb_lower),
        "vol_ratio": _r(vr), "ibs": _r(ibs), "volume": int(t.volume),
        "high20": _r(last20["high"].max()), "low20": _r(last20["low"].min()),
        "health_score": int(health), "score": int(score), "tags": tags,
        "kline": kline, "rule_suggestion": suggestion,
    }
