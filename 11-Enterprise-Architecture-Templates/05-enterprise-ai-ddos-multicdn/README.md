# 05 — 企業級 AI 安全平台與現代 DDoS / Multi-CDN

## 一、企業級 AI 安全平台

```mermaid
flowchart LR
    Client["員工 / 內部服務 / IDE"] --> GW["Envoy AI Gateway\n敏感詞與 PII 過濾 / Shadow AI 攔截 / Token Showback"]
    GW -->|L3 機密 / 簡單低延遲| Local["地端 vLLM + GPU"]
    GW -->|L1-L2 複雜非機密| Cloud["雲端旗艦模型"]
    Local <--> RAG["Qdrant RAG + MCP (含 sem mcp 精準實體上下文)"]
    Local --> HITL["Human-in-the-loop + Golden Dataset 幻覺檢核"]
    Cloud --> HITL
```

- **統一收斂入口**：所有 AI 流量必經 Envoy AI Gateway，統一落地敏感詞／PII 過濾、Shadow AI 阻斷、成本歸戶與稽核日誌。
- **地端＋雲端分級路由**：機密（L3）與高頻簡單任務一律走地端 `vLLM + GPU`；複雜且非機密任務走雲端模型。
- **RAG + MCP 降 Token 消耗**：搭配 Qdrant 向量檢索與 `sem mcp` 提供精準程式碼符號與依賴上下文，避免整庫塞入 Prompt。
- **幻覺管控**：核心業務採 Human-in-the-loop 審核，並以 Golden Dataset 定期回歸評估忠實度。

---

## 二、現代 DDoS 三層防禦與 Multi-CDN 雙端調度

1. **三層 DDoS 防禦**：
   - **外層**：Always-On Anycast 雲端清洗 ＋ 源站完全隱身（包含 IPv6 同步封鎖非 CDN/清洗中心來源）。
   - **中層**：WAAP 行為分析 ＋ TLS 指紋（JA3/JA4）識別住宅代理（Residential Proxy）與自動化機器人。
   - **內層**：Linux 核心層 **eBPF / XDP** 高速丟棄短爆發洪水 ＋ 核心交易與一般靜態／活動流量物理隔離。
2. **雙端 Multi-CDN 調度**：
   - **網站端**：智能 DNS ＋ 前端 JS 併發競速（`Promise.any` + `AbortController`）挑選最快可用節點。
   - **遊戲 App 端**：動態 Bootstrap Config ＋ 分片斷點續傳 ＋ 切換隨機抖動（避免百萬玩家同時切點造成冷快取風暴）。
   - **防震盪機制**：結合 RUM ＋ 主動撥測、切換冷卻期（Cooldown）與影子模式（Shadow Mode）先行驗證。

---

## 範本清單

- [`ai-platform/envoy-ai-gateway.yaml`](./ai-platform/envoy-ai-gateway.yaml)：Envoy AI Gateway 分級路由與 DLP 策略範本
- [`ai-platform/docker-compose-ai-stack.yml`](./ai-platform/docker-compose-ai-stack.yml)：Envoy AI Gateway + vLLM + Qdrant + MCP 本地部署範本
- [`ai-platform/ai_routing_guard.py`](./ai-platform/ai_routing_guard.py) & [`ai-platform/test_ai_routing_guard.py`](./ai-platform/test_ai_routing_guard.py)：敏感詞／PII 過濾、L1-L3 分級路由與 Golden Dataset 評測腳本（含單測）
- [`ddos-defense/three-layer-ddos-policy.yaml`](./ddos-defense/three-layer-ddos-policy.yaml) & [`ddos-defense/xdp_syn_rate_limit.c`](./ddos-defense/xdp_syn_rate_limit.c)：三層防禦策略與 eBPF/XDP 內層防洪水示範
- [`multi-cdn/web-cdn-racer.js`](./multi-cdn/web-cdn-racer.js)：網站端 `Promise.any` + `AbortController` 併發競速器
- [`multi-cdn/app-bootstrap-config.json`](./multi-cdn/app-bootstrap-config.json)：遊戲 App 端動態 Bootstrap、分片續傳與抖動切換設定
- [`multi-cdn/cdn_scheduler.py`](./multi-cdn/cdn_scheduler.py) & [`multi-cdn/test_cdn_scheduler.py`](./multi-cdn/test_cdn_scheduler.py)：RUM ＋ 主動撥測、冷卻期與影子模式調度器（含單測）
