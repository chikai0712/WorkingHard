# Roadmap: Adaptive WAF Closed-Loop Defense Blueprint

## Goal

完成一份約 20 頁、結構一致、適合作架構審查的 Adaptive WAF Closed-Loop Defense Architecture Blueprint（V1.2）。

---

## Milestone 1 — Foundation（Chapter 1～4）

Goal: 建立 Blueprint 文件骨架與基礎章節，定義文件範圍、整體架構、元件職責與 Log Source Framework。

- [x] M1.1 建立子專案目錄與 GSD planning（CONTEXT / STATE / ROADMAP）
- [x] M1.2 撰寫 Chapter 1 文件資訊
- [x] M1.3 撰寫 Chapter 2 System Architecture
- [x] M1.4 撰寫 Chapter 3 Component Overview
- [x] M1.5 撰寫 Chapter 4 Log Source Framework

---

## Milestone 2 — Event, Detection, Closed-Loop & Log Processing（Chapter 5～8）

Goal: 定義 Event Flow、Detection Flow、Closed-Loop Defense 與 Log Processing Framework。

- [x] M2.1 Chapter 5 Event Flow Framework（六階段事件處理）
  - 驗證：含 Overview 流程圖與 Phase 1～6
  - 檔案：`docs/Adaptive-WAF-Closed-Loop-Defense-Blueprint-V1.2.md`
- [x] M2.2 Chapter 6 Detection Flow（兩階段偵測與 Scope）
  - 驗證：含 Detection Workflow 與現況/未來 Scope
  - 檔案：同上
- [x] M2.3 Chapter 7 Closed-Loop Defense（閉環流程與 Feedback）
  - 驗證：含 Closed-Loop Flow 與 Feedback Mechanism
  - 檔案：同上
- [x] M2.4 Chapter 8 Log Processing Framework（Collection / Correlation / Classification）
  - 驗證：含關聯鍵與三類 Log 分類
  - 檔案：同上

---

## Milestone 3 — Policy Framework（待開始）

Goal: 定義 Policy Framework、Lifecycle、Progressive TTL、Safety Guard 與 Policy Database。

- [ ] M3.1 Chapter 9 Policy Framework（策略類型、N+1、CDN 回寫責任邊界）
- [ ] M3.2 Chapter 10 Policy Lifecycle（建立、驗證、生效、過期、退役）
- [ ] M3.3 Chapter 11 Progressive TTL
- [ ] M3.4 Chapter 12 Safety Guard（誤判控制、API / Rule 配額）
- [ ] M3.5 Chapter 13 Policy Database（狀態與生命週期權威來源）

預估篇幅：約 7–8 頁

---

## Milestone 4 — Appendix（待開始）

Goal: 補齊附錄，支援架構審查與跨文件對照。

- [ ] M4.1 Log Mapping
- [ ] M4.2 Policy Mapping
- [ ] M4.3 Glossary

---

## Progress

| Milestone | Complete | Status |
|-----------|----------|--------|
| M1 Foundation (Ch 1–4) | 5/5 | ✅ Complete |
| M2 Event / Detection / Closed-Loop / Log Processing (Ch 5–8) | 4/4 | ✅ Complete |
| M3 Policy Framework (Ch 9–13) | 0/5 | 🔲 Pending |
| M4 Appendix | 0/3 | 🔲 Pending |
