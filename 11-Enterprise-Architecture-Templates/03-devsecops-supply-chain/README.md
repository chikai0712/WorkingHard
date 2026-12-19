# 03 — DevSecOps CI/CD 與容器供應鏈

## 分階段安全把關設計

```mermaid
flowchart LR
    PR["1. PR / MR (10-15m)\nGitleaks / Semgrep / Trivy fs\nSpectral+oasdiff+buf\nsem impact + sem promises"] --> DEV["2. DEV 整合\nSchemathesis + 冪等併發\nOWASP Noir -> Shadow API\nOWASP ZAP DAST"]
    DEV --> BUILD["3. Build -> Harbor\nKaniko 免特權\nTrivy Image Gate\nSyft SBOM + Cosign Digest 簽章\nsem certify"]
    BUILD --> PROD["4. Production & Runtime\nArgo CD + Kyverno (驗簽 + mutateDigest)\nVault + ESO\nFalco / Tetragon / Wazuh"]
```

## 關鍵落地原則

1. **工具映像檔全量鏡像進 Harbor 並鎖定版本**：所有 CI/CD 掃描器 Image（Gitleaks、Semgrep、Trivy、Syft、Cosign、Noir、ZAP、Kaniko）皆由內部 `harbor.internal.example.com/secops/` 供應並鎖定版本／Digest，防供應鏈遭上游篡改。
2. **新舊漸進（New Code Only → Hard Fail）**：SAST / SCA 初期針對既有專案採觀察模式或只卡 New Code，待誤報調校完成再升級為 Hard Fail。
3. **Shadow API 雙源驗證**：OWASP Noir 從原始碼盤點端點匯出 OpenAPI，必須與 API Gateway / WAF 真實流量日誌交叉比對，補齊靜態掃描盲區。
4. **密鑰不進 Git**：透過 HashiCorp Vault + External Secrets Operator（ESO）在 Runtime 注入；服務發現依環境選型（純 K8s 用 CoreDNS，K8s + VM 混部用 Consul）。

## 範本清單

- [`pipelines/.gitlab-ci.yml`](./pipelines/.gitlab-ci.yml)：GitLab CI 完整 4 階段供應鏈管線
- [`pipelines/github-actions-devsecops.yml`](./pipelines/github-actions-devsecops.yml)：GitHub Actions 對應範本
- [`harbor/harbor-project-policy.yaml`](./harbor/harbor-project-policy.yaml)：Harbor 專案治理（Tag Immutability、Trivy、Proxy Cache、Robot 最小權限）
- [`gitops/argocd-application.yaml`](./gitops/argocd-application.yaml)：Argo CD 唯一真實來源與自動回滾範本
- [`gitops/kyverno-verify-images.yaml`](./gitops/kyverno-verify-images.yaml)：Kyverno 強制驗證內部 Harbor 來源、Cosign 簽章、SBOM Attestation 與 `mutateDigest: true`
- [`gitops/vault-external-secret.yaml`](./gitops/vault-external-secret.yaml)：Vault + ESO 密鑰範本
- [`sem-rules/sem-promises.yaml`](./sem-rules/sem-promises.yaml)：Ataraxy Labs `sem` 架構分層承諾規則
- [`runtime-security/falco-custom-rules.yaml`](./runtime-security/falco-custom-rules.yaml)：Runtime 異常行為偵測規則
- [`metrics/dora-devsecops-scorecard.yaml`](./metrics/dora-devsecops-scorecard.yaml)：DORA 5 項指標 ＋ DevSecOps ＋ DevEx 護欄定義
