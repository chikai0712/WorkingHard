"""30-minute market trend chart generator."""

from __future__ import annotations

import io
import logging
from datetime import timedelta
from typing import Optional

import pandas as pd

logger = logging.getLogger(__name__)


def plot_30m_trendlines(
    processor,
    title: str = 'TXF 30-Min K + Trendlines',
    save_path: Optional[str] = None,
    show: bool = False,
    lookback_hours: int = 48,
) -> Optional[bytes]:
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        logger.error("請安裝 matplotlib：pip install matplotlib")
        return None

    df = processor.get_bars_df()
    if df.empty or len(df) < 30:
        logger.warning("30 分鐘圖資料不足")
        return None

    df = df.copy()
    df['datetime'] = pd.to_datetime(df['datetime'])
    latest_time = df['datetime'].max()
    start_time = latest_time - timedelta(hours=lookback_hours)
    df = df[df['datetime'] >= start_time]
    if len(df) < 30:
        logger.warning("最近 48 小時分鐘K資料不足")
        return None
    df = df.set_index('datetime')

    # 以 30 分鐘重採樣
    rule = '30min'
    resampled = df.resample(rule).agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum',
    }).dropna()

    if len(resampled) < 6:
        logger.warning("重採樣後 30 分鐘 K 數量不足")
        return None

    # 建立簡化的趨勢線計算器，直接使用 TickProcessor 的邏輯
    try:
        import pandas as pd
        tmp = processor.__class__(max_bars=len(resampled) + 5)
        for idx, row in resampled.iterrows():
            tmp._bars.append({
                'datetime': idx.strftime('%Y-%m-%d %H:%M'),
                'open': float(row['open']),
                'high': float(row['high']),
                'low': float(row['low']),
                'close': float(row['close']),
                'volume': int(row['volume']),
            })
        tl = tmp.get_trendlines(window=3)
    except Exception as exc:
        logger.warning("30 分鐘趨勢線計算失敗：%s", exc)
        tl = {'support': None, 'resistance': None, 'swing_highs': [], 'swing_lows': []}

    n = len(resampled)
    xs = range(n)
    closes = resampled['close'].values
    highs = resampled['high'].values
    lows = resampled['low'].values
    opens = resampled['open'].values
    volumes = resampled['volume'].values

    tick_step = max(1, n // 8)
    x_ticks = list(range(0, n, tick_step))
    x_labels = [resampled.index[i].strftime('%H:%M') for i in x_ticks]

    fig, (ax1, ax2) = plt.subplots(
        2, 1,
        figsize=(15, 8),
        gridspec_kw={'height_ratios': [3, 1]},
        facecolor='#0f172a',
    )
    fig.suptitle(
        f'{title} | {resampled.index[0]:%m-%d %H:%M} ~ {resampled.index[-1]:%m-%d %H:%M}',
        color='white', fontsize=14, fontweight='bold', y=0.98,
    )

    for ax in (ax1, ax2):
        ax.set_facecolor('#111827')
        ax.tick_params(colors='#cbd5e1')
        for spine in ax.spines.values():
            spine.set_color('#334155')
        ax.grid(True, color='#1f2937', linewidth=0.5, linestyle='--')

    bar_width = 0.65
    for i in range(n):
        color = '#22c55e' if closes[i] >= opens[i] else '#ef4444'
        ax1.bar(i, abs(closes[i] - opens[i]), bottom=min(opens[i], closes[i]), color=color, width=bar_width, alpha=0.9)
        ax1.plot([i, i], [lows[i], highs[i]], color=color, linewidth=0.9)

    if tl['support'] and len(tl['support']['points']) >= 2:
        slope = tl['support']['slope']
        intercept = tl['support']['intercept']
        x0 = tl['support']['points'][0][0]
        x1 = n - 1
        y0 = slope * x0 + intercept
        y1 = slope * x1 + intercept
        ax1.plot([x0, x1], [y0, y1], color='#10b981', linewidth=2.0, linestyle='--', label=f"Support ({tl['support']['value']:.0f})")

    if tl['resistance'] and len(tl['resistance']['points']) >= 2:
        slope = tl['resistance']['slope']
        intercept = tl['resistance']['intercept']
        x0 = tl['resistance']['points'][0][0]
        x1 = n - 1
        y0 = slope * x0 + intercept
        y1 = slope * x1 + intercept
        ax1.plot([x0, x1], [y0, y1], color='#f43f5e', linewidth=2.0, linestyle='--', label=f"Resistance ({tl['resistance']['value']:.0f})")

    for idx, price in tl['swing_lows']:
        ax1.scatter(idx, price, color='#10b981', s=50, zorder=5, marker='^')
    for idx, price in tl['swing_highs']:
        ax1.scatter(idx, price, color='#f43f5e', s=50, zorder=5, marker='v')

    ax1.set_xlim(-1, n)
    ax1.set_xticks(x_ticks)
    ax1.set_xticklabels(x_labels, fontsize=8)
    ax1.set_ylabel('Price', color='#cbd5e1')
    ax1.legend(loc='upper left', fontsize=8, facecolor='#1e293b', labelcolor='white', framealpha=0.85)

    ax2.bar(xs, volumes, color=['#22c55e' if closes[i] >= opens[i] else '#ef4444' for i in range(n)], width=bar_width, alpha=0.75)
    ax2.set_xlim(-1, n)
    ax2.set_xticks(x_ticks)
    ax2.set_xticklabels(x_labels, fontsize=8)
    ax2.set_ylabel('Vol', color='#cbd5e1')

    latest = float(closes[-1])
    support = tl['support']['value'] if tl['support'] else None
    resistance = tl['resistance']['value'] if tl['resistance'] else None
    direction = 'Uptrend' if (tl['support'] and tl['support']['slope'] > 0.2) else 'Downtrend' if (tl['resistance'] and tl['resistance']['slope'] < -0.2) else 'Sideways'
    fig.text(0.01, 0.01, f'{direction}  Bars: {n} x 30m  Last: {latest:.0f}  Support: {support and f"{support:.0f}"}  Resistance: {resistance and f"{resistance:.0f}"}', color='#cbd5e1', fontsize=10, transform=fig.transFigure)

    plt.tight_layout(rect=[0, 0.03, 1, 0.97])

    if save_path:
        plt.savefig(save_path, dpi=120, bbox_inches='tight', facecolor=fig.get_facecolor())
        logger.info("30 分鐘圖已存檔：%s", save_path)

    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=120, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)

    if show:
        try:
            import subprocess
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
                f.write(buf.getvalue())
                tmp = f.name
            subprocess.run(['open', tmp])
        except Exception:
            pass

    return buf.getvalue()
