# Context: Adaptive WAF Closed-Loop Defense Blueprint

## Project Purpose

產出一份可通過架構審查的 **Architecture Blueprint**，定義 Adaptive WAF 雙階段防禦與 Policy 閉環機制。

本專案以**文件為唯一交付物**，不以聊天記錄為準。

## Document Identity

| 欄位 | 值 |
|------|-----|
| Project Name | Adaptive WAF Closed-Loop Defense Blueprint |
| Document Type | Architecture Blueprint |
| Current Version | V1.2 Draft |
| Primary File | `docs/Adaptive-WAF-Closed-Loop-Defense-Blueprint-V1.2.md` |

## In Scope（只討論）

- 架構
- 流程
- Log 流向
- Policy 流向
- Closed Loop
- 元件責任

## Out of Scope（明確不討論）

- Kafka Topic Schema
- Flink SQL
- API Payload
- CDN Vendor API
- 程式碼
- Kubernetes YAML
- Database Schema
- Deployment Guide

## Milestone Plan

| Milestone | 內容 | 預估篇幅 |
|-----------|------|----------|
| M1 | Chapter 1～4（文件資訊、架構、元件、Log Source） | 基礎章節 |
| M2 | Chapter 5～8（Event / Detection / Closed-Loop / Log Processing） | 約 5–6 頁 |
| M3 | Chapter 9～13（Policy Framework / Lifecycle / TTL / Safety Guard / Policy DB） | 約 7–8 頁 |
| M4 | Appendix（Log Mapping、Policy Mapping、Glossary） | 附錄 |

目標總篇幅：約 **20 頁**，結構一致、適合作架構審查。

## Constraints

- 不以實作細節取代架構敘述
- 每次 Milestone 完成後更新 STATE.md / ROADMAP.md
- 下一 Milestone 須經使用者確認後才開始
