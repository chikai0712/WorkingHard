# 01 — AI 基礎建設（AI Infrastructure）初始規格與設計草案

> 狀態：Phase 0 — 需求與架構定調（Draft v0.1）
> Planning 目錄：[CONTEXT.md](./.planning/CONTEXT.md) ｜ [ROADMAP.md](./.planning/ROADMAP.md) ｜ [STATE.md](./.planning/STATE.md)

---

## 1. 架構定位

本專案定義整個 AI 平台的**底層基礎設施基線（Foundation Layer）**，確保後續的 GPU 重新規劃（`03`）、自建 LLM 推論服務（`02`）、AI Gateway（`04`）與 Token 計費系統（`05`）都能在**標準化、可重複部署（IaC）、可觀測、符合資安隔離**的環境中穩定運行。

### 涵蓋範圍

1. **運算編排層（Compute & Orchestration）**：Kubernetes（自建 / EKS / GKE）或裸機混合架構、NVIDIA GPU Operator、節點池（CPU Control Plane / Gateway Pool / GPU Inference Pool）。
2. **網路架構層（Networking）**：Ingress / Gateway API、東西向微服務隔離（NetworkPolicy）、GPU 節點間高速互連（RDMA / RoCE / InfiniBand，若有多節點推論/微調需求）、對外商業 LLM API 的 Egress Proxy 與防火牆白名單。
3. **儲存架構層（Storage）**：模型權重快取與分發（Object Storage + 高速本地 NVMe / 共享 POSIX FS，縮短模型冷啟動時間）、向量資料庫與計費資料庫持久化儲存。
4. **可觀測性（Observability）**：DCGM Exporter（GPU 指標）、Prometheus / VictoriaMetrics、Grafana 儀表板、OpenTelemetry Trace、集中式日誌（Loki / ELK）。
5. **資安與治理基線（Security & Governance）**：Secret 管理（Vault / External Secrets）、RBAC 與 Namespace 隔離、Image Registry 掃描、模型檔案來源完整性驗證。

---

## 2. 參考架構圖

```mermaid
flowchart TB
    subgraph IaC["IaC & GitOps 交付層"]
        TF["Terraform / OpenTofu"]
        ARGO["Argo CD / Helm"]
    end

    subgraph Cluster["AI Kubernetes Platform"]
        subgraph CP["Control / Platform Node Pool (CPU)"]
            ING["Ingress / Envoy Gateway"]
            GW_NS["Namespace: ai-gateway"]
            FIN_NS["Namespace: token-accounting"]
            OBS_NS["Namespace: observability<br/>(Prometheus / DCGM / Grafana / OTel)"]
        end

        subgraph GPU_POOL["GPU Node Pool (NVIDIA GPU Operator)"]
            LLM_NS["Namespace: llm-serving<br/>(vLLM / SGLang / NIM)"]
            NVME["Local NVMe Cache"]
        end
    end

    subgraph Storage["共享儲存與外部依賴"]
        OBJ["Object Storage (S3 / MinIO)<br/>模型權重 / Eval 資料集"]
        REG["Private Container & Model Registry"]
        VAULT["Secrets Manager / Vault"]
    end

    TF --> Cluster
    ARGO --> Cluster
    OBJ --> NVME
    NVME --> LLM_NS
    VAULT --> GW_NS
    VAULT --> LLM_NS
    GPU_POOL --> OBS_NS
    GW_NS --> OBS_NS
```

---

## 3. 技術選型清單（候選比較）

| 領域 | 候選方案 | 優勢 | 適用場景 / 備註 |
|------|---------|------|----------------|
| **部署環境** | On-Prem K8s（kubeadm / RKE2）vs 雲端託管（EKS / GKE）vs 混合雲 | On-Prem 資料落地且長期 GPU 成本低；雲端彈性高、維運負擔小 | 需依現有機房 GPU 與合規要求定案 |
| **GPU 驅動管理** | NVIDIA GPU Operator（推薦）vs 手動安裝 Driver/Container Toolkit | 自動管理 Driver、Container Toolkit、DCGM、Device Plugin | K8s 環境幾乎必選 |
| **模型權重儲存** | MinIO / S3 + InitContainer/CSI 快取 vs NFS/Lustre/WekaFS | 物件儲存成本低；並行檔案系統冷啟動最快 | 中小規模先用 S3/MinIO + Local NVMe Cache |
| **IaC & GitOps** | Terraform + Helm + Argo CD | 宣告式管理、環境可重建、審計清楚 | 與現有工作區 `02-Cloud-Deploy` 經驗一致 |
| **可觀測性** | Prometheus + DCGM Exporter + Grafana + OTel | 社群標準、與 vLLM / AI Gateway 指標整合最完整 | 建議列為 Day-1 必備元件 |
| **Secret 管理** | HashiCorp Vault / AWS Secrets Manager + External Secrets Operator | 避免 API Key 與模型 Token 進 Git | 特別重要（對接外部 LLM Key 與 DB 憑證） |

---

## 4. 待決策項目（Open Decisions）

- [ ] **D1 — 基礎設施落點**：純地端機房（On-Prem）、純公有雲（AWS/GCP/Azure），還是混合雲（敏感資料地端 GPU + 彈性流量上雲）？
- [ ] **D2 — 編排平台**：是否統一採用 Kubernetes 作為所有 AI 元件（LLM / Gateway / Token Service）的執行底座？
- [ ] **D3 — 網路隔離與合規等級**：是否需要全斷網（Air-gapped）或經由統一 Egress Proxy 存取外部模型與 Hugging Face？
- [ ] **D4 — 模型分發策略**：是否自建內部 Model Registry / Hugging Face Mirror，並規範模型核准與安全掃描流程？
- [ ] **D5 — 高可用與備援目標**：AI 平台定位為內部工具（單區可接受短暫中斷）還是核心生產服務（需多節點 HA 與外部 API Fallback）？

---

## 5. 跨專案介面定義

| 對接子專案 | 本專案提供什麼 | 需要對方提供什麼 |
|-----------|--------------|----------------|
| `03-gpu-replanning` | GPU Operator、DCGM 監控指標、Node Label/Taint 規範 | GPU 節點硬體規格清單、MIG/Time-Slicing/排程器需求 |
| `02-llm-planning` | GPU Namespace、模型權重高速儲存、Ingress/Service 網路 | 模型大小、VRAM/CPU/RAM/儲存需求、健康檢查端點 |
| `04-ai-gateway` | 高可用 CPU 節點池、Secret 注入、對外 Egress 通道 | 預期併發量、Redis/Postgres 等狀態儲存依賴 |
| `05-token-accounting` | 關聯式/時序資料庫底座、Log/Event Pipeline、監控告警通道 | 資料保留年限、寫入 TPS、備份與稽核要求 |
