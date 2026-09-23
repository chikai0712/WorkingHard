"""Daily scheduled research report built from configured web sources."""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime
from html import escape
from pathlib import Path
from typing import Any

from services.web_fetcher import PublicWebFetcher

logger = logging.getLogger(__name__)


class DailyResearchReport:
    def __init__(self, config_path: str = "config/research_sources.json"):
        self.config_path = Path(config_path)
        self.fetcher = PublicWebFetcher()

    def load_sources(self) -> list[dict[str, Any]]:
        if not self.config_path.exists():
            logger.warning("Research source config not found: %s", self.config_path)
            return []
        with self.config_path.open("r", encoding="utf-8") as file:
            config = json.load(file)
        sources = [source for source in config.get("sources", []) if source.get("enabled")]
        return sorted(sources, key=lambda source: (source.get("priority", 99), source.get("category", "")))

    def build_reports(self) -> list[str]:
        sources = self.load_sources()
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        if not sources:
            return [
                "<b>每日股票研究報告</b>\n"
                f"資料時間：{now}\n\n"
                "目前沒有啟用的研究網址。\n"
                "請編輯 config/research_sources.json 後重新執行。"
            ]

        sections = [f"<b>每日股票研究報告</b>\n資料時間：{now}"]
        for index, source in enumerate(sources, start=1):
            name = escape(str(source.get("name") or source.get("url") or f"來源 {index}"))
            category = escape(str(source.get("category") or "general"))
            url = str(source.get("url", ""))
            try:
                page = self.fetcher.fetch(url)
                content = escape(page.text[:500]) if page.text else "無可擷取文字"
                sections.append(
                    f"\n<b>{index}. {name}</b> <code>{category}</code>\n"
                    f"標題：{escape(page.title or '無標題')}\n"
                    f"{content}\n"
                    f"來源：{escape(page.url)}"
                )
            except Exception as exc:
                logger.warning("Research source failed (%s): %s", url, exc)
                sections.append(
                    f"\n<b>{index}. {name}</b> <code>{category}</code>\n"
                    f"讀取失敗：{escape(str(exc))}\n"
                    f"來源：{escape(url)}"
                )

        reports: list[str] = []
        current = ""
        for section in sections:
            if current and len(current) + len(section) > 3800:
                reports.append(current)
                current = ""
            current += section
        if current:
            reports.append(current)
        return reports

    def build_report(self) -> str:
        """Return the first report chunk for callers that expect one message."""
        return self.build_reports()[0]


def send_taiwan_futures_morning_note() -> bool:
    """Build and send only the stored Taiwan futures morning note."""
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        logger.warning("Taiwan futures morning note skipped: Telegram is not configured")
        return False

    from capital_api.notifier import TelegramNotifier
    from services.market_ai_analysis import MarketAIAnalyzer

    analyzer = MarketAIAnalyzer()
    try:
        message = analyzer.build_morning_note()
    finally:
        analyzer.close()
    return TelegramNotifier(token, chat_id).send_message(message)


    """Fetch configured sources and send one Telegram report."""
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        logger.warning("Daily research skipped: Telegram is not configured")
        return False

    from capital_api.notifier import TelegramNotifier

    notifier = TelegramNotifier(token, chat_id)
    success = True

    try:
        from services.llm_analysis import LLMAnalysisService

        llm_service = LLMAnalysisService()
        if llm_service.is_configured():
            llm_text = llm_service.analyze_tx()
            success = notifier.send_message(f"<b>LLM 台指期分析</b>\n{llm_text}") and success
        else:
            logger.warning("LLM analysis skipped: provider not configured")
    except Exception as exc:
        logger.warning("LLM analysis failed: %s", exc)
        success = False

    try:
        from services.market_ai_analysis import MarketAIAnalyzer

        analyzer = MarketAIAnalyzer()
        try:
            morning_note = analyzer.build_morning_note()
            success = notifier.send_message(morning_note) and success
        finally:
            analyzer.close()
    except Exception as exc:
        logger.warning("Taiwan futures morning note failed: %s", exc)
        success = False

    except Exception as exc:
        logger.warning("Free market intel report failed: %s", exc)
        success = False

    report = DailyResearchReport(
        os.getenv("RESEARCH_SOURCES_CONFIG", "config/research_sources.json")
    )
    reports = report.build_reports()
    for index, message in enumerate(reports, start=1):
        if len(reports) > 1:
            message = f"<b>每日股票研究報告 {index}/{len(reports)}</b>\n" + message
        success = notifier.send_message(message) and success
    return success
