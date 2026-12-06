# State: 05-token-accounting（Token 計算與計費專案）

## Current Position

- **Current Phase**: Phase 0 — 計量口徑與計費模型
- **Status**: Pending（剛初始化完成）
- **Next Action**: 確認 `README.md` 中的 D1~D5 待決策項目（內部 Showback/Chargeback vs 對外計費、自建模型成本換算口徑、預扣 vs 事後實算）。

---

## Activity Log

### [2026-12-03 09:10] — 初始化 Token 計算與計費子專案骨架與初始規格草案
- **Phase**: Phase 0 — 計量口徑與計費模型
- **Status**: Complete（初始化）
- **Done**: 建立 `10-AI-Platform/05-token-accounting/README.md`（架構定位、參考架構圖、Usage Event Schema v0.1、技術選型清單、D1~D5 待決策項目、跨專案介面）與獨立 `.planning/`（`CONTEXT.md`、`ROADMAP.md`、`STATE.md`）。
- **Next**: 進行 00-01，確認計費對象、自建 GPU 折算公式與告警通道，並與 `04-ai-gateway` 共同定稿 Usage Event Schema。
- **Blocker**: 尚未確認計費使用場景（內部成本分攤 vs 對外收費）與自建模型計價口徑。
