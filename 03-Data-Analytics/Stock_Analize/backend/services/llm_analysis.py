"""Optional LLM analysis layer for market summaries."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import asdict
from typing import Optional

import requests

from services.market_ai_analysis import MarketAIAnalyzer, MarketAnalysisResult

logger = logging.getLogger(__name__)


class LLMAnalysisService:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.1")
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.timeout = int(os.getenv("LLM_TIMEOUT_SECONDS", "40"))

    def is_configured(self) -> bool:
        if self.provider == "openai":
            return bool(self.openai_api_key)
        if self.provider == "ollama":
            return True
        return False

    def analyze_tx(self, target_date=None) -> str:
        analyzer = MarketAIAnalyzer()
        try:
            result = analyzer.analyze_tx(target_date)
        finally:
            analyzer.close()

        prompt = self._build_prompt(result)
        llm_text = self._call_model(prompt)
        if llm_text:
            return llm_text.strip()
        return self._fallback_text(result)

    def _build_prompt(self, result: MarketAnalysisResult) -> str:
        payload = asdict(result)
        return (
            "你是台指期分析助手。請根據下列結構化資料，輸出繁體中文分析，並且只輸出以下欄位：\n"
            "1. 方向判斷\n"
            "2. 信心\n"
            "3. 支撐\n"
            "4. 壓力\n"
            "5. 主要理由\n"
            "6. 失效條件\n"
            "7. 觀察重點\n\n"
            "要求：\n"
            "- 用簡潔投資報告口吻\n"
            "- 不要提到你是 AI\n"
            "- 不要輸出 JSON\n"
            "- 不要超過 220 字\n"
            "- 如果資料不足，直接說資料不足並指出缺少什麼\n\n"
            f"資料：{json.dumps(payload, ensure_ascii=False)}"
        )

    def _call_model(self, prompt: str) -> Optional[str]:
        if self.provider == "openai":
            return self._call_openai(prompt)
        if self.provider == "ollama":
            return self._call_ollama(prompt)
        return None

    def _call_ollama(self, prompt: str) -> Optional[str]:
        try:
            resp = requests.post(
                f"{self.ollama_base_url}/api/chat",
                json={
                    "model": self.ollama_model,
                    "messages": [
                        {"role": "system", "content": "你是台指期分析助手。"},
                        {"role": "user", "content": prompt},
                    ],
                    "stream": False,
                    "options": {"temperature": 0.2},
                },
                timeout=self.timeout,
            )
            resp.raise_for_status()
            data = resp.json()
            message = data.get("message", {})
            content = message.get("content")
            return content if content else None
        except Exception as exc:
            logger.warning("Ollama analysis failed: %s", exc)
            return None

    def _call_openai(self, prompt: str) -> Optional[str]:
        try:
            resp = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openai_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.openai_model,
                    "messages": [
                        {"role": "system", "content": "你是台指期分析助手。"},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.2,
                },
                timeout=self.timeout,
            )
            resp.raise_for_status()
            data = resp.json()
            choices = data.get("choices", [])
            if not choices:
                return None
            return choices[0].get("message", {}).get("content")
        except Exception as exc:
            logger.warning("OpenAI analysis failed: %s", exc)
            return None

    @staticmethod
    def _fallback_text(result: MarketAnalysisResult) -> str:
        lines = [
            "<b>LLM 分析（回退）</b>",
            f"方向：{result.direction}",
            f"信心：{result.confidence}/100",
        ]
        if result.support is not None:
            lines.append(f"支撐：{result.support:,.0f}")
        if result.resistance is not None:
            lines.append(f"壓力：{result.resistance:,.0f}")
        if result.basis_percent is not None:
            lines.append(f"正逆價差：{result.basis_percent:+.2f}%")
        lines.extend([f"- {reason}" for reason in result.reasons[:4]])
        lines.append(f"失效條件：{result.invalid_if}")
        return "\n".join(lines)
