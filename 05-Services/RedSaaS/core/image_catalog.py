"""掃描工具 Docker image 清單，供 /api/images 路由使用。"""

IMAGE_CATALOG = [
    # ── scan ────────────────────────────────────────────────────────────────
    {
        "id":       "nmap",
        "name":     "Nmap",
        "desc":     "主機發現與連接埠掃描",
        "image":    "instrumentisto/nmap",
        "tag":      "7.95",
        "category": "scan",
    },
    {
        "id":       "nuclei",
        "name":     "Nuclei",
        "desc":     "基於模板的漏洞掃描器",
        "image":    "projectdiscovery/nuclei",
        "tag":      "v3.11.0",
        "category": "scan",
    },

    # ── web ─────────────────────────────────────────────────────────────────
    {
        "id":       "zap",
        "name":     "OWASP ZAP",
        "desc":     "Web 應用程式動態掃描",
        "image":    "zaproxy/zap-stable",
        "tag":      "2.17.0",
        "category": "web",
    },
    {
        "id":       "pentest-tools",
        "name":     "Pentest Tools",
        "desc":     "SQLMap + Gobuster + Nikto 組合包",
        "image":    "redsaas-pentest-tools",
        "tag":      "latest",
        "category": "web",
    },

    # ── c2 ──────────────────────────────────────────────────────────────────
    {
        "id":       "caldera",
        "name":     "MITRE Caldera",
        "desc":     "MITRE ATT&CK 自動化攻擊模擬平台",
        "image":    "mitre/caldera",
        "tag":      "5.0.0",
        "category": "c2",
    },
    {
        "id":       "dnscat2",
        "name":     "Dnscat2",
        "desc":     "DNS 隧道 C2 伺服器",
        "image":    "strm/dnscat2-server",
        "tag":      "latest",
        "category": "c2",
    },

    # ── ad ──────────────────────────────────────────────────────────────────
    {
        "id":       "kerbrute",
        "name":     "Kerbrute",
        "desc":     "Kerberos 使用者枚舉與暴力破解",
        "image":    "ropnop/kerbrute",
        "tag":      "latest",
        "category": "ad",
    },

    # ── credential ──────────────────────────────────────────────────────────
    {
        "id":       "responder",
        "name":     "Responder",
        "desc":     "LLMNR/NBT-NS 毒化與 NTLMv2 Hash 擷取",
        "image":    "scottwilson/responder",
        "tag":      "latest",
        "category": "credential",
    },

    # ── lateral ─────────────────────────────────────────────────────────────
    {
        "id":       "impacket",
        "name":     "Impacket",
        "desc":     "Windows 網路協定攻擊套件",
        "image":    "rflathers/impacket",
        "tag":      "latest",
        "category": "lateral",
    },
    {
        "id":       "evil-winrm",
        "name":     "Evil-WinRM",
        "desc":     "WinRM 遠端管理攻擊 Shell",
        "image":    "oscarakaelvis/evil-winrm",
        "tag":      "latest",
        "category": "lateral",
    },
    {
        "id":       "crackmapexec",
        "name":     "CrackMapExec",
        "desc":     "內網大範圍橫向移動框架",
        "image":    "byt3bl33d3r/crackmapexec",
        "tag":      "latest",
        "category": "lateral",
    },
]
