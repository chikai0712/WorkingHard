# 04 — 資安治理、異常偵測與 MITRE ATT&CK

## 資安治理六大面向與 30 / 60 / 90 天接手策略

1. **治理與資產**：對齊 NIST CSF 2.0 / ISO 27001 / NIST AI RMF，優先盤點 Crown Jewels（金流、帳務、會員與發版系統）。
2. **身分與存取**：SSO、抗釣魚 MFA（FIDO2 / WebAuthn）、最小權限、清查幽靈帳號、密鑰入 Vault。
3. **網路與終端**：辦公室與營運環境隔離、EDR、ZTNA、跳板機 / VDI、DDoS / WAAP。
4. **應用與供應鏈**：CI/CD 資安關卡、Harbor 不可變映像、Cosign 簽章與 SBOM。
5. **資料與 AI 保護**：DLP、浮水印、AI Gateway 敏感詞過濾與地端模型隔離。
6. **偵測、應變與復原**：SIEM 集中稽核、CSIRT、不可變離線備份防勒索演練。

## 防範「基準線污染（帶病學習）」五道防線

1. 啟動學習前先做威脅獵捕（Threat Hunting）清洗歷史教材。
2. 以**同儕分群（Peer Grouping）**與**架構預期狀態**交叉驗證異常，不單靠個體歷史。
3. **硬性資安紅線不交給動態模型學習**（例如 prod 容器起 shell、金流核心未授權跨區連線一律即時觸發）。
4. 訓練樣本自動排除促銷高峰、系統故障與大型發版異常區間。
5. 凍結核心基準線版本，並定期以 **Atomic Red Team / Caldera / VECTR** 實測「警報叫不叫得響」。

## 範本清單

- [`governance/30-60-90-day-playbook.yaml`](./governance/30-60-90-day-playbook.yaml)：30 / 60 / 90 天接手路線與六大面向檢核
- [`anti-bot/credential-stuffing-defense.yaml`](./anti-bot/credential-stuffing-defense.yaml)：TLS 指紋（JA3/JA4）＋ 無感驗證（Turnstile / App Attest / Play Integrity）＋ 灰區動態圖形驗證
- [`detection/sigma-credential-stuffing.yaml`](./detection/sigma-credential-stuffing.yaml) & [`detection/sigma-shadow-api-abuse.yaml`](./detection/sigma-shadow-api-abuse.yaml)：跨平台 Sigma 偵測規則
- [`detection/risk_scoring_engine.py`](./detection/risk_scoring_engine.py) & [`detection/test_risk_scoring.py`](./detection/test_risk_scoring.py)：結合 ATT&CK / Sigma / UEBA / 紅線政策與基準線防污染的風險評分範本
- [`mitre-attack/enterprise-v20-layer.json`](./mitre-attack/enterprise-v20-layer.json)：MITRE ATT&CK Enterprise v20（15 大戰術含 `stealth` 與 `defense-impairment`）Navigator 熱區圖疊圖（防禦優先清單：線上遊戲 APT41 `G0096` / Winnti `G0044`、金流 APT38 `G0082` 高風險技術）
- [`mitre-attack/threat-profile-gaming-layer.json`](./mitre-attack/threat-profile-gaming-layer.json)：線上遊戲（老虎機）威脅輪廓：APT41 + Winnti 及其歸屬行動的完整技術（標到子技術）
- [`mitre-attack/threat-profile-payment-layer.json`](./mitre-attack/threat-profile-payment-layer.json)：金流／賭場威脅輪廓：APT38 及其歸屬行動的完整技術
- [`mitre-attack/threat-profile-gaming-payment-combined-layer.json`](./mitre-attack/threat-profile-gaming-payment-combined-layer.json)：兩者合併：紅色（分數 2）＝遊戲與金流威脅共用、優先防禦；橘色＝僅遊戲；藍色＝僅金流
- 以上三個圖層由 [`../scripts/build_threat_layers.py`](../scripts/build_threat_layers.py) 從 MITRE 官方 STIX 資料產生，ATT&CK 改版時重跑即可
- [`mitre-attack/dettect-data-sources.yaml`](./mitre-attack/dettect-data-sources.yaml) & [`mitre-attack/atomic-red-team-plan.yaml`](./mitre-attack/atomic-red-team-plan.yaml)：DeTT&CT 評分與 Atomic Red Team / Caldera / VECTR 自動驗證計畫
