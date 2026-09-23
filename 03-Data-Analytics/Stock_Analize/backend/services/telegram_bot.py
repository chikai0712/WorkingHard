"""Telegram Bot polling and first-stage stock research intake."""

from __future__ import annotations

import logging
import os
import re
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

import requests
from sqlalchemy.orm import Session

from database.session import SessionLocal
from services.stock_service import StockService

logger = logging.getLogger(__name__)


class TelegramResearchBot:
    """Receives research inputs without exposing trading execution."""

    def __init__(
        self,
        bot_token: str,
        allowed_chat_ids: str = "",
        upload_dir: str = "data/telegram_uploads",
    ):
        self.bot_token = bot_token.strip()
        self.allowed_chat_ids = {
            value.strip() for value in allowed_chat_ids.split(",") if value.strip()
        }
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}"
        self._http = requests.Session()
        self._http.trust_env = False
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._offset = 0

    @classmethod
    def from_environment(cls) -> Optional["TelegramResearchBot"]:
        token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        if not token or token in {"你的BotToken", "your_bot_token"}:
            return None
        return cls(
            token,
            os.getenv("TELEGRAM_ALLOWED_CHAT_IDS", os.getenv("TELEGRAM_CHAT_ID", "")),
            os.getenv("TELEGRAM_UPLOAD_DIR", "data/telegram_uploads"),
        )

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._poll_loop,
            name="telegram-research-bot",
            daemon=True,
        )
        self._thread.start()
        logger.info("Telegram research bot polling started")

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5)
        logger.info("Telegram research bot polling stopped")

    def _poll_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                response = self._http.get(
                    f"{self.api_url}/getUpdates",
                    params={
                        "offset": self._offset,
                        "timeout": 20,
                        "allowed_updates": '["message"]',
                    },
                    timeout=25,
                )
                response.raise_for_status()
                payload = response.json()
                for update in payload.get("result", []):
                    self._offset = update["update_id"] + 1
                    self._handle_update(update)
            except requests.RequestException as exc:
                logger.warning("Telegram polling failed: %s", exc)
                self._stop_event.wait(5)
            except Exception:
                logger.exception("Unexpected Telegram bot error")
                self._stop_event.wait(5)

    def _handle_update(self, update: dict[str, Any]) -> None:
        message = update.get("message") or {}
        chat = message.get("chat") or {}
        chat_id = str(chat.get("id", ""))
        if not chat_id or not self._is_allowed(chat_id):
            return

        text = (message.get("text") or message.get("caption") or "").strip()
        if message.get("photo"):
            self._handle_photo(message, chat_id, text)
            return
        if text:
            self._handle_text(chat_id, text)

    def _is_allowed(self, chat_id: str) -> bool:
        return not self.allowed_chat_ids or chat_id in self.allowed_chat_ids

    def _handle_text(self, chat_id: str, text: str) -> None:
        command, _, argument = text.partition(" ")
        command = command.lower().split("@", 1)[0]

        if command in {"/start", "/help"}:
            self._send_message(
                chat_id,
                "股票研究 Bot 已連線。\\n\\n"
                "可用指令：\\n"
                "/analyze 2330 查詢本機最新資料\\n"
                "/status 查看 Bot 狀態\\n"
                "直接傳公開網址讀取網頁內容。\\n"
                "也可以直接傳股票代號或截圖。\\n\\n"
                "目前只做資料擷取與分析，不會自動下單。",
            )
            return

        if command == "/status":
            self._send_message(chat_id, "Bot 正常運作中。資料接收時間：" + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            return

        if command == "/analyze":
            self._analyze_symbol(chat_id, argument)
            return

        if self._looks_like_url(text):
            self._analyze_url(chat_id, text)
            return

        symbol = self._extract_symbol(text)
        if symbol:
            self._analyze_symbol(chat_id, symbol)
            return

        self._send_message(chat_id, "請傳股票代號，例如 `2330` 或使用 `/analyze 2330`。", parse_mode="Markdown")

    def _analyze_url(self, chat_id: str, url: str) -> None:
        try:
            from services.web_fetcher import PublicWebFetcher

            page = PublicWebFetcher().fetch(url)
            self._send_message(
                chat_id,
                f"網頁已讀取\\n標題：{page.title or '無標題'}\\n"
                f"網址：{page.url}\\n\\n"
                f"內容摘要原文：\\n{page.text[:3500]}\\n\\n"
                "目前已完成網頁擷取，下一步可接 AI 股票欄位辨識與分析。",
            )
        except (ValueError, requests.RequestException) as exc:
            logger.warning("Unable to fetch research URL: %s", exc)
            self._send_message(chat_id, f"網頁讀取失敗：{exc}")

        symbol = self._extract_symbol(argument)
        if not symbol:
            self._send_message(chat_id, "請提供股票代號，例如 `/analyze 2330`。")
            return

        db: Session = SessionLocal()
        try:
            stock = StockService(db).get_stock_by_symbol(symbol)
            if not stock:
                self._send_message(chat_id, f"找不到本機資料庫中的股票 {symbol}。請先同步資料或新增股票。")
                return
            price = StockService(db).get_latest_price(stock.id)
            if not price:
                self._send_message(chat_id, f"已找到 {stock.symbol} {stock.name}，但目前沒有價格資料。")
                return
            change = f"{price.change_percent:+.2f}%" if price.change_percent is not None else "-"
            self._send_message(
                chat_id,
                f"股票研究資料\\n"
                f"代號：{stock.symbol}\\n名稱：{stock.name}\\n市場：{stock.market}\\n"
                f"日期：{price.date}\\n收盤：{price.close:.2f}\\n"
                f"漲跌幅：{change}\\n成交量：{price.volume:,}\\n\\n"
                "這是第一階段資料回覆，尚未加入 AI 判讀。",
            )
        finally:
            db.close()

    def _handle_photo(self, message: dict[str, Any], chat_id: str, caption: str) -> None:
        photo = message["photo"][-1]
        file_id = photo.get("file_id")
        if not file_id:
            return
        try:
            file_info = self._api_request("getFile", {"file_id": file_id})
            file_path = file_info["result"]["file_path"]
            content = self._http.get(
                f"https://api.telegram.org/file/bot{self.bot_token}/{file_path}",
                timeout=30,
            )
            content.raise_for_status()
            suffix = Path(file_path).suffix or ".jpg"
            destination = self.upload_dir / f"{datetime.now():%Y%m%d_%H%M%S}_{file_id[:8]}{suffix}"
            destination.write_bytes(content.content)
            self._send_message(
                chat_id,
                f"已收到圖片並保存：{destination.name}\\n"
                f"圖片說明：{caption or '無'}\\n\\n"
                "下一步可接 OCR/視覺模型擷取股票資料。",
            )
        except (requests.RequestException, KeyError, OSError) as exc:
            logger.warning("Unable to save Telegram photo: %s", exc)
            self._send_message(chat_id, "圖片接收失敗，請稍後重試。")

    def _send_message(self, chat_id: str, text: str, parse_mode: Optional[str] = None) -> None:
        data = {"chat_id": chat_id, "text": text}
        if parse_mode:
            data["parse_mode"] = parse_mode
        self._api_request("sendMessage", data)

    def _api_request(self, method: str, data: dict[str, Any]) -> dict[str, Any]:
        response = self._http.post(f"{self.api_url}/{method}", json=data, timeout=20)
        response.raise_for_status()
        payload = response.json()
        if not payload.get("ok"):
            raise requests.RequestException(payload)
        return payload

    @staticmethod
    def _extract_symbol(value: str) -> Optional[str]:
        match = re.search(r"(?<!\d)(\d{4,6})(?!\d)", value)
        return match.group(1) if match else None

    @staticmethod
    def _looks_like_url(value: str) -> bool:
        parsed = urlparse(value)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
