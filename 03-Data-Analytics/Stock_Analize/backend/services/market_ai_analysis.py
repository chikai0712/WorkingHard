"""Deterministic market analysis summary for morning reports."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

from sqlalchemy import desc

from database.models_futures import FuturesContract, FuturesDailyData, InstitutionalTradingData, FuturesOpenInterest, MarginTradingData
from database.session import SessionLocal


@dataclass
class MarketAnalysisResult:
    direction: str
    confidence: int
    support: Optional[float]
    resistance: Optional[float]
    invalid_if: str
    reasons: list[str]
    basis_percent: Optional[float] = None

    def render_lines(self) -> list[str]:
        lines = [
            "",
            "<b>4. AI / 趨勢分析</b>",
            f"方向：{self.direction}",
            f"信心：{self.confidence}/100",
        ]
        if self.support is not None:
            lines.append(f"支撐：{self.support:,.0f}")
        if self.resistance is not None:
            lines.append(f"壓力：{self.resistance:,.0f}")
        if self.basis_percent is not None:
            lines.append(f"正逆價差：{self.basis_percent:+.2f}%")
        lines.extend([f"- {reason}" for reason in self.reasons])
        lines.append(f"失效條件：{self.invalid_if}")
        return lines


class MarketAIAnalyzer:
    def __init__(self):
        self.db = SessionLocal()

    def close(self) -> None:
        self.db.close()

    def analyze_tx(self, target_date: Optional[date] = None) -> MarketAnalysisResult:
        report_date = target_date or self._latest_trading_date()
        contract = self.db.query(FuturesContract).filter(FuturesContract.symbol == "TX").first()
        if not contract:
            return MarketAnalysisResult(
                direction="資料不足",
                confidence=0,
                support=None,
                resistance=None,
                invalid_if="尚未建立台指期資料",
                reasons=["找不到 TX 合約資料"],
            )

        latest = (
            self.db.query(FuturesDailyData)
            .filter(FuturesDailyData.contract_id == contract.id, FuturesDailyData.date <= report_date)
            .order_by(desc(FuturesDailyData.date))
            .first()
        )
        recent = (
            self.db.query(FuturesDailyData)
            .filter(FuturesDailyData.contract_id == contract.id, FuturesDailyData.date <= report_date)
            .order_by(desc(FuturesDailyData.date))
            .limit(20)
            .all()
        )
        inst = (
            self.db.query(InstitutionalTradingData)
            .filter(InstitutionalTradingData.contract_id == contract.id, InstitutionalTradingData.date <= report_date)
            .order_by(desc(InstitutionalTradingData.date))
            .first()
        )
        oi = (
            self.db.query(FuturesOpenInterest)
            .filter(FuturesOpenInterest.contract_id == contract.id, FuturesOpenInterest.date <= report_date)
            .order_by(desc(FuturesOpenInterest.date))
            .first()
        )
        margin = (
            self.db.query(MarginTradingData)
            .filter(MarginTradingData.date <= report_date, MarginTradingData.market_type == "weighted")
            .order_by(desc(MarginTradingData.date))
            .first()
        )

        if not latest:
            return MarketAnalysisResult(
                direction="資料不足",
                confidence=0,
                support=None,
                resistance=None,
                invalid_if="缺少台指期收盤資料",
                reasons=["資料庫沒有最新 TX 日線"],
            )

        closes = [float(row.close) for row in recent if row.close is not None]
        highs = [float(row.high) for row in recent if row.high is not None]
        lows = [float(row.low) for row in recent if row.low is not None]
        last_close = float(latest.close or 0)
        ma5 = sum(closes[:5]) / min(5, len(closes)) if closes else last_close
        ma20 = sum(closes) / len(closes) if closes else last_close
        support = min(lows) if lows else last_close
        resistance = max(highs) if highs else last_close

        score = 0
        reasons: list[str] = []

        if last_close >= ma5:
            score += 1
            reasons.append(f"收盤站上 5 日均線 ({ma5:,.0f})")
        else:
            score -= 1
            reasons.append(f"收盤跌破 5 日均線 ({ma5:,.0f})")

        if last_close >= ma20:
            score += 1
            reasons.append(f"收盤站上 20 日均線 ({ma20:,.0f})")
        else:
            score -= 1
            reasons.append(f"收盤跌破 20 日均線 ({ma20:,.0f})")

        if inst and inst.total_net is not None:
            if inst.total_net > 0:
                score += 1
                reasons.append(f"三大法人合計偏多 ({inst.total_net:+.2f} 億)")
            elif inst.total_net < 0:
                score -= 1
                reasons.append(f"三大法人合計偏空 ({inst.total_net:+.2f} 億)")

        if oi and oi.foreign_oi_change is not None:
            if oi.foreign_oi_change > 0:
                score += 1
                reasons.append(f"外資未平倉增加 ({oi.foreign_oi_change:+,} 口)")
            elif oi.foreign_oi_change < 0:
                score -= 1
                reasons.append(f"外資未平倉減少 ({oi.foreign_oi_change:+,} 口)")

        if margin and margin.index_change_percent is not None:
            if margin.index_change_percent > 0:
                score += 1
                reasons.append(f"現貨指數偏強 ({margin.index_change_percent:+.2f}%)")
            elif margin.index_change_percent < 0:
                score -= 1
                reasons.append(f"現貨指數偏弱 ({margin.index_change_percent:+.2f}%)")

        basis_percent = None
        if margin and margin.index_price:
            basis_percent = ((last_close - float(margin.index_price)) / float(margin.index_price)) * 100
            if basis_percent > 0:
                reasons.append(f"期現正價差 {basis_percent:+.2f}%")
            elif basis_percent < 0:
                reasons.append(f"期現逆價差 {basis_percent:+.2f}%")

        if score >= 3:
            direction = "偏多"
        elif score <= -2:
            direction = "偏空"
        else:
            direction = "震盪"

        confidence = min(90, 50 + abs(score) * 10)
        invalid_if = f"跌破 {support:,.0f} 或站不回 {ma5:,.0f}"
        return MarketAnalysisResult(
            direction=direction,
            confidence=confidence,
            support=support,
            resistance=resistance,
            invalid_if=invalid_if,
            reasons=reasons[:6],
            basis_percent=basis_percent,
        )

    def build_morning_note(self, target_date: Optional[date] = None) -> str:
        """Build a concise, source-based morning note from stored TX data."""
        report_date = target_date or self._latest_stored_date()
        contract = self.db.query(FuturesContract).filter(FuturesContract.symbol == "TX").first()
        if not contract:
            return "<b>台指期 Morning Note</b>\n資料不足：尚未建立 TX 合約資料。"

        rows = (
            self.db.query(FuturesDailyData)
            .filter(FuturesDailyData.contract_id == contract.id, FuturesDailyData.date <= report_date)
            .order_by(desc(FuturesDailyData.date))
            .limit(5)
            .all()
        )
        latest = rows[0] if rows else None
        if not latest or latest.close is None:
            return "<b>台指期 Morning Note</b>\n資料不足：沒有可用的台指期收盤資料。"

        closes = [float(row.close) for row in rows if row.close is not None]
        latest_close = float(latest.close)
        first_close = closes[-1] if closes else latest_close
        week_change = latest_close - first_close
        week_percent = (week_change / first_close * 100) if first_close else 0
        ma5 = sum(closes) / len(closes) if closes else latest_close
        highs = [float(row.high) for row in rows if row.high is not None]
        lows = [float(row.low) for row in rows if row.low is not None]
        support = min(lows) if lows else None
        resistance = max(highs) if highs else None

        inst = (
            self.db.query(InstitutionalTradingData)
            .filter(InstitutionalTradingData.contract_id == contract.id, InstitutionalTradingData.date <= report_date)
            .order_by(desc(InstitutionalTradingData.date))
            .first()
        )
        oi = (
            self.db.query(FuturesOpenInterest)
            .filter(FuturesOpenInterest.contract_id == contract.id, FuturesOpenInterest.date <= report_date)
            .order_by(desc(FuturesOpenInterest.date))
            .first()
        )

        direction = "偏多" if latest_close >= ma5 and week_change >= 0 else "偏空" if latest_close < ma5 and week_change < 0 else "震盪"
        reasons = [
            f"收盤 {latest_close:,.0f}，近 {len(rows)} 個交易日 {week_change:+,.0f} 點 ({week_percent:+.2f}%)",
            f"收盤{'站上' if latest_close >= ma5 else '跌破'}近 {len(rows)} 日均價 {ma5:,.0f}",
        ]
        if inst and inst.total_net is not None:
            reasons.append(f"三大法人合計 {inst.total_net:+.2f} 億")
        if oi and oi.foreign_oi is not None:
            reasons.append(f"外資未平倉 {oi.foreign_oi:+,} 口")

        lines = [
            "<b>台指期 Morning Note</b>",
            f"資料日：{latest.date.isoformat()}",
            f"<b>Top Call：{direction}</b>",
            f"台指期收盤 <b>{latest_close:,.0f}</b>，近 {len(rows)} 個交易日變化 <b>{week_change:+,.0f} ({week_percent:+.2f}%)</b>。",
            "",
            "<b>市場與籌碼</b>",
        ]
        lines.extend(f"- {reason}" for reason in reasons)
        if support is not None or resistance is not None:
            lines.extend([
                "",
                "<b>關鍵價位</b>",
                f"支撐：{support:,.0f}" if support is not None else "支撐：-",
                f"壓力：{resistance:,.0f}" if resistance is not None else "壓力：-",
            ])
        lines.extend([
            "",
            "<b>今日觀察</b>",
            f"若站穩 {ma5:,.0f} 且法人籌碼改善，偏多結構延續；跌破支撐則降低多方判斷。",
            "本報告為資料整理與研究草稿，需人工覆核，不構成投資建議。",
        ])
        return "\n".join(lines)

    def _latest_stored_date(self) -> date:
        latest = self.db.query(FuturesDailyData.date).order_by(desc(FuturesDailyData.date)).first()
        return latest[0] if latest else self._latest_trading_date()

    @staticmethod
    def _latest_trading_date() -> date:
        today = date.today()
        if today.weekday() == 0:
            return today - timedelta(days=3)
        if today.weekday() == 6:
            return today - timedelta(days=2)
        if today.weekday() == 5:
            return today - timedelta(days=1)
        return today - timedelta(days=1)
