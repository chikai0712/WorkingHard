"""Free market intelligence report built from public TWSE and TAIFEX sources."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date, timedelta
from html import escape
from typing import Any, Optional

from database.session import SessionLocal
from crawler.twse_api import TWSEClient
from crawler.taifex_institutional_scraper import TAIFEXInstitutionalScraper

logger = logging.getLogger(__name__)


@dataclass
class BasisQuote:
    symbol: str
    stock_close: float
    futures_close: float

    @property
    def basis_percent(self) -> Optional[float]:
        if not self.stock_close:
            return None
        return ((self.futures_close - self.stock_close) / self.stock_close) * 100


class FreeMarketIntelReport:
    """Produce a transparent, source-based morning report for index-futures research."""

    def __init__(self):
        self.twse_client = TWSEClient()

    def build_report(self, target_date: Optional[date] = None) -> str:
        report_date = target_date or self._latest_trading_date()
        lines = [
            "<b>免費版台指期大盤整理</b>",
            f"資料日：{report_date.isoformat()}",
            "說明：只使用公開資料；主力/多空金額等為可驗證代理欄位，不等同付費 App 專有定義。",
        ]

        lines.extend(self._build_institutional_section(report_date))
        lines.extend(self._build_margin_section(report_date))
        lines.extend(self._build_free_model_notes())
        return "\n".join(lines)[:3900]

    def _build_institutional_section(self, target_date: date) -> list[str]:
        db = SessionLocal()
        try:
            scraper = TAIFEXInstitutionalScraper(db)
            data = scraper.fetch_institutional_trading(target_date)
        except Exception as exc:
            logger.warning("Unable to collect TAIFEX institutional data: %s", exc)
            data = None
        finally:
            db.close()

        if not data:
            return [
                "",
                "<b>1. 期貨官方籌碼</b>",
                "來源：TAIFEX",
                "狀態：讀取失敗或當日尚未提供資料",
            ]

        foreign = data.get("foreign", {})
        trust = data.get("trust", {})
        dealer = data.get("dealer", {})
        oi = data.get("open_interest", {})

        def signed(value: Any, digits: int = 2) -> str:
            if value is None:
                return "-"
            number = float(value)
            return f"{number:+,.{digits}f}"

        return [
            "",
            "<b>1. 期貨官方籌碼</b>",
            "來源：TAIFEX 臺股期貨法人交易與未平倉",
            f"外資淨額：{signed(foreign.get('net'))} 億 / 未平倉：{oi.get('foreign_oi', '-')}",
            f"投信淨額：{signed(trust.get('net'))} 億 / 未平倉：{oi.get('trust_oi', '-')}",
            f"自營淨額：{signed(dealer.get('net'))} 億 / 未平倉：{oi.get('dealer_oi', '-')}",
            f"三大法人合計：{signed(data.get('total_net'))} 億",
        ]

    def _build_margin_section(self, target_date: date) -> list[str]:
        data = self.twse_client.get_margin_trading(target_date)
        if not data:
            return [
                "",
                "<b>2. 融資融券</b>",
                "來源：TWSE",
                "狀態：讀取失敗或非交易日",
            ]

        def signed(value: Any, digits: int = 1) -> str:
            if value is None:
                return "-"
            number = float(value)
            return f"{number:+,.{digits}f}"

        return [
            "",
            "<b>2. 融資融券</b>",
            "來源：TWSE 信用交易統計",
            f"融資餘額：{data.get('margin_balance', 0):,.1f} 億 ({signed(data.get('margin_change'))} 億)",
            f"融券餘額：{int(data.get('short_selling_balance', 0)):,} 張 ({signed(data.get('short_selling_change'), 0)} 張)",
        ]

    def _build_free_model_notes(self) -> list[str]:
        return [
            "",
            "<b>3. 免費版排行定義</b>",
            "權證做多/做空：需用 TWSE/TPEx 權證行情、成交與券商分點資料自行加總；本系統先保留公式層，不假造付費排行。",
            "主力收購代理：可用分點淨買超、自營商淨額、成交金額占比等欄位推導，但名稱與 App 專有指標不完全相同。",
            "個股期現價差：公式 = (個股期貨近月 - 現貨收盤) / 現貨收盤 × 100%。正值為正價差，負值為逆價差。",
            "下一步：補 TWSE/TPEx 權證與分點原始資料下載器，再建立免費版多空排行。",
        ]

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
