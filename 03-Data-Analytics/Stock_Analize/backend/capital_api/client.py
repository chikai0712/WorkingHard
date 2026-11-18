"""
群益 Capital API 客戶端
基於官方 CapitalAPI_2/PythonExampleV2 改寫

注意：
- 僅支援 Windows（COM 介面）
- 需先以系統管理員身分執行 SKCOM 的 install.bat 註冊元件
- COM 事件靠 Windows 訊息迴圈送達：主程式必須持續呼叫 client.pump()，
  只用 time.sleep() 的話，OnConnection / OnNotifyTicksLONG 永遠不會觸發
"""

import ctypes
import logging
import os
import sys
import time
from typing import Callable, List, Optional

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ── 載入群益 COM 元件 ──────────────────────────────────────
SKCOM_AVAILABLE = False
SKCOM_ERROR = ""
sk = None
try:
    import comtypes.client
    _here = os.path.dirname(os.path.abspath(__file__))
    _candidates = [
        os.getenv("SKCOM_DLL_PATH", ""),
        os.path.join(_here, "SKCOM.dll"),
        os.path.join(_here, "..", "..", "CapitalAPI_2", "元件", "x64", "SKCOM.dll"),
    ]
    _dll = next((p for p in _candidates if p and os.path.exists(p)), None)
    comtypes.client.GetModule(os.path.abspath(_dll) if _dll else "SKCOM.dll")
    import comtypes.gen.SKCOMLib as sk  # noqa: F811
    SKCOM_AVAILABLE = True
except Exception as e:  # 非 Windows 或未安裝元件
    SKCOM_ERROR = str(e)
    logger.warning(f"無法載入 SKCOM：{e}")


# Windows 訊息迴圈用
_user32 = None
if sys.platform == "win32":
    try:
        import ctypes.wintypes
        _user32 = ctypes.windll.user32
    except Exception:
        _user32 = None

# 連線事件代碼（策略王 COM 元件說明 6、代碼定義表）
SK_CONNECTED = 3001
SK_DISCONNECT = 3002
SK_STOCKS_READY = 3003
SK_CONNECTION_FAIL = 3021
AUTHORITY = {"prod": 0, "prod_sgx": 1, "test": 2, "test_sgx": 3}


class _CenterEvents:
    """SKCenterLib 事件：同意書狀態等"""

    def __init__(self, client):
        self.client = client

    def OnShowAgreement(self, bstrData):
        logger.info(f"[同意書] {bstrData}")
        self.client.agreement_info.append(bstrData)

    def OnTimer(self, nTime):
        pass


class _ReplyEvents:
    """SKReplyLib 事件：註冊公告必須回傳 -1 確認（官方範例寫法）"""

    def OnReplyMessage(self, bstrUserID, bstrMessages):
        logger.info(f"[群益公告] {bstrMessages}")
        return -1

    def OnConnect(self, bstrUserID, nErrorCode):
        pass

    def OnDisconnect(self, bstrUserID, nErrorCode):
        pass


class _OrderEvents:
    """SKOrderLib 事件：OnAccount 回傳可交易帳號（TS 證券、TF 期貨…）"""

    def __init__(self, client):
        self.client = client

    def OnAccount(self, bstrLogInID, bstrAccountData):
        logger.info(f"[帳號] {bstrAccountData}")
        self.client.accounts.append(bstrAccountData)

    def OnProxyStatus(self, bstrUserId, nCode):
        pass


class _QuoteEvents:
    """SKQuoteLib 事件：OnConnection 更新連線狀態，其他事件轉送給訂閱器"""

    def __init__(self, client):
        self.client = client

    def OnConnection(self, nKind, nCode):
        c = self.client
        c.last_connection_kind = nKind
        if nKind == SK_STOCKS_READY:
            c.stocks_ready = True
        elif nKind in (SK_DISCONNECT, SK_CONNECTION_FAIL):
            c.stocks_ready = False
            c.is_quote_connected = False
        logger.info(f"[OnConnection] {c.get_error_message(nKind)}（{nKind}）/ {c.get_error_message(nCode)}")
        c._dispatch("OnConnection", nKind, nCode)

    def OnNotifyTicksLONG(self, *args):
        self.client._dispatch("OnNotifyTicksLONG", *args)

    def OnNotifyHistoryTicksLONG(self, *args):
        self.client._dispatch("OnNotifyHistoryTicksLONG", *args)

    def OnNotifyBest5LONG(self, *args):
        self.client._dispatch("OnNotifyBest5LONG", *args)

    def OnNotifyQuoteLONG(self, *args):
        self.client._dispatch("OnNotifyQuoteLONG", *args)

    def OnNotifyServerTime(self, *args):
        self.client._dispatch("OnNotifyServerTime", *args)

    def OnNotifyKLineData(self, *args):
        self.client._dispatch("OnNotifyKLineData", *args)


class CapitalClient:
    """
    使用方式：
        client = CapitalClient()
        if client.connect() and client.login_quote() and client.wait_ready():
            sub = FuturesSubscriber(client); sub.subscribe_txf(tick_callback=...)
            while True:
                client.pump(1)       # 處理 COM 事件
    """

    def __init__(self, account: Optional[str] = None, password: Optional[str] = None,
                 authority: Optional[str] = None):
        if not SKCOM_AVAILABLE:
            raise RuntimeError(
                "SKCOM 未載入：" + SKCOM_ERROR + "\n"
                "請確認：1. 在 Windows 執行  2. 已用系統管理員身分執行 SKCOM 的 install.bat\n"
                "3. 已安裝 comtypes（pip install comtypes），或用 SKCOM_DLL_PATH 指定 SKCOM.dll 位置")

        # 身分證字號；也接受舊版設定名稱 SKCOM_ID / SKCOM_PASSWORD
        self.account = (account or os.getenv("CAPITAL_ACCOUNT") or os.getenv("SKCOM_ID", "")).strip()
        self.password = password or os.getenv("CAPITAL_PASSWORD") or os.getenv("SKCOM_PASSWORD", "")
        self.authority = (authority or os.getenv("CAPITAL_AUTHORITY", "prod")).strip()
        if not self.account or not self.password:
            raise ValueError("請在 backend/capital_api/.env 設定 CAPITAL_ACCOUNT（身分證字號）與 CAPITAL_PASSWORD")

        self.skC = self.skQ = self.skR = self.skO = None
        self.accounts: List[str] = []       # OnAccount 回傳的交易帳號
        self.cert_ok = False
        self.is_connected = False          # 已登入
        self.is_quote_connected = False    # EnterMonitor 已送出
        self.stocks_ready = False          # 收到 3003，可以訂閱
        self.last_connection_kind: Optional[int] = None
        self.quote_event_count = 0
        self.event_counts: dict = {}
        self.agreement_info: List[str] = []
        self._quote_listeners: List[object] = []
        self._event_conns: List[object] = []   # 必須保留引用，否則事件停止

    # ── COM 訊息迴圈 ───────────────────────────────────────
    @staticmethod
    def pump(seconds: float = 0.5):
        """處理 Windows 訊息，讓 COM 事件得以觸發（取代 time.sleep）

        用 Win32 PeekMessage / DispatchMessage 迴圈（群益官方說明建議的作法），
        非 Windows 時退回 comtypes.PumpEvents（測試用）。
        """
        end = time.monotonic() + seconds
        if _user32 is not None:
            msg = ctypes.wintypes.MSG()
            while True:
                while _user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1):   # PM_REMOVE
                    _user32.TranslateMessage(ctypes.byref(msg))
                    _user32.DispatchMessageW(ctypes.byref(msg))
                if time.monotonic() >= end:
                    return
                time.sleep(0.01)
        try:
            comtypes.client.PumpEvents(seconds)
        except Exception as e:
            if not getattr(CapitalClient, "_pump_warned", False):
                logger.warning(f"PumpEvents 失敗，改用 sleep（事件可能收不到）：{e}")
                CapitalClient._pump_warned = True
            time.sleep(max(0.0, end - time.monotonic()))

    def add_quote_listener(self, handler: object):
        """訂閱器把自己的事件物件掛進來；報價事件會轉送給所有 listener"""
        self._quote_listeners.append(handler)

    # SKQuoteLib 事件：連線狀態自己處理，其餘轉送給 listener
    # 注意：comtypes 只接受「真正定義在類別上的方法」當事件處理器，不能用 __getattr__ 動態產生
    def _make_quote_events(self):
        return _QuoteEvents(self)

    def _dispatch(self, name, *args):
        self.quote_event_count += 1
        self.event_counts[name] = self.event_counts.get(name, 0) + 1
        for h in self._quote_listeners:
            fn = getattr(h, name, None)
            if fn:
                try:
                    fn(*args)
                except Exception as e:
                    logger.error(f"[{name}] 處理事件時發生錯誤：{e!r}（參數 {len(args)} 個）")

    def stock_info(self, code: str) -> Optional[dict]:
        """查商品基本資料與最新報價（確認代碼存在、行情有在跳）"""
        try:
            st = sk.SKSTOCKLONG()
            st, n = self.skQ.SKQuoteLib_GetStockByNoLONG(code, st)
            if n != 0:
                logger.warning(f"查詢 {code}：{self.get_error_message(n)}（{n}）")
                return None
            return {"code": st.bstrStockNo, "name": st.bstrStockName, "close": st.nClose / 100.0,
                    "ref": st.nRef / 100.0, "volume": st.nTQty, "market": st.bstrMarketNo,
                    "decimal": getattr(st, "sDecimal", None)}
        except Exception as e:
            logger.warning(f"查詢 {code} 失敗：{e}")
            return None

    def request_quote(self, codes: str, page: int = 1) -> int:
        """訂閱即時報價（OnNotifyQuoteLONG）"""
        try:
            _, n = self.skQ.SKQuoteLib_RequestStocks(page, codes)
            return n
        except Exception as e:
            logger.warning(f"RequestStocks 失敗：{e}")
            return -1

    # ── 登入 ───────────────────────────────────────────────
    def connect(self) -> bool:
        try:
            self.skC = comtypes.client.CreateObject(sk.SKCenterLib, interface=sk.ISKCenterLib)
            self.skQ = comtypes.client.CreateObject(sk.SKQuoteLib, interface=sk.ISKQuoteLib)
            self.skR = comtypes.client.CreateObject(sk.SKReplyLib, interface=sk.ISKReplyLib)
            self.skO = comtypes.client.CreateObject(sk.SKOrderLib, interface=sk.ISKOrderLib)

            # 先註冊事件，才不會漏掉登入、連線過程中的通知
            self._event_conns = [
                comtypes.client.GetEvents(self.skC, _CenterEvents(self)),
                comtypes.client.GetEvents(self.skR, _ReplyEvents()),
                comtypes.client.GetEvents(self.skQ, self._make_quote_events()),
                comtypes.client.GetEvents(self.skO, _OrderEvents(self)),
            ]

            log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "CapitalLog")
            os.makedirs(log_path, exist_ok=True)
            self.skC.SKCenterLib_SetLogPath(log_path)

            if self.authority in AUTHORITY and self.authority != "prod":
                n = self.skC.SKCenterLib_SetAuthority(AUTHORITY[self.authority])
                logger.info(f"切換環境 {self.authority}：{self.get_error_message(n)}")

            try:
                logger.info(f"SKCOM 版本：{self.skC.SKCenterLib_GetSKAPIVersionAndBit(self.account)}")
            except Exception:
                pass

            nCode = self.skC.SKCenterLib_Login(self.account, self.password)
            if nCode == 0:
                self.is_connected = True
                logger.info(f"群益 API 登入成功（{self.account[:3]}****）")
                self.init_order_and_cert()
                return True
            logger.error(f"群益 API 登入失敗：{self.get_error_message(nCode)}（代碼 {nCode}）{self._last_log()}")
            hint = {300: "密碼錯誤", 306: "帳號請用身分證字號", 307: "密碼被鎖，請到群益金融網解鎖",
                    507: "裝置碼未綁定，請先用策略王登入綁定", 600: "這台電腦沒有有效憑證，請安裝群益憑證",
                    604: "憑證過期或已註銷，請到群益金融網重新申請"}.get(nCode)
            if hint:
                logger.error(f"→ {hint}")
            return False
        except Exception as e:
            logger.error(f"群益 API 連線時發生例外：{e}")
            return False

    def init_order_and_cert(self, wait: float = 3) -> bool:
        """下單物件初始化 + 讀取憑證 + 取得交易帳號

        群益客服說明：期貨行情要先完成憑證驗證（ReadCertByID），
        否則只會載入證券商品，期貨 / 選擇權商品查不到。
        """
        try:
            n = self.skO.SKOrderLib_Initialize()
            logger.info(f"下單元件初始化：{self.get_error_message(n)}（{n}）")
            n = self.skO.ReadCertByID(self.account)
            self.cert_ok = (n == 0)
            logger.info(f"讀取憑證：{self.get_error_message(n)}（{n}）")
            if not self.cert_ok:
                logger.error("→ 憑證驗證失敗：請確認這台電腦已安裝群益有效憑證（群益金融網 → 憑證專區）")
            n = self.skO.GetUserAccount()
            logger.info(f"查詢交易帳號：{self.get_error_message(n)}（{n}）")
            self.pump(wait)
            kinds = sorted({a.split(",")[0] for a in self.accounts if a})
            logger.info(f"可交易帳號類別：{kinds or '（無）'}（TS 證券、TF 期貨、OF 海期、OS 複委託）")
            if self.accounts and "TF" not in kinds:
                logger.warning("→ 沒有 TF 期貨帳號：期貨行情與下單可能無法使用")
        except Exception as e:
            logger.error(f"下單 / 憑證初始化失敗：{e}")
        return self.cert_ok

    def check_agreement(self, wait: float = 3) -> List[str]:
        """查詢 API 同意書簽署狀態（期貨報價需簽署期貨 API 同意書）"""
        try:
            n = self.skC.SKCenterLib_RequestAgreement(self.account)
            logger.info(f"同意書查詢：{self.get_error_message(n)}")
            self.pump(wait)
        except Exception as e:
            logger.warning(f"同意書查詢失敗：{e}")
        return self.agreement_info

    def login_quote(self) -> bool:
        if not self.is_connected:
            logger.error("請先呼叫 connect() 完成登入")
            return False
        try:
            nCode = self.skQ.SKQuoteLib_EnterMonitorLONG()
            if nCode == 0:
                self.is_quote_connected = True
                logger.info("已送出報價主機連線要求，等待商品資料下載…")
                return True
            logger.error(f"報價主機連線失敗：{self.get_error_message(nCode)}（代碼 {nCode}）")
            return False
        except Exception as e:
            logger.error(f"連線報價主機時發生例外：{e}")
            return False

    def quote_status(self) -> Optional[int]:
        """SKQuoteLib_IsConnected：0 斷線、1 連線中、2 下載中"""
        try:
            return int(self.skQ.SKQuoteLib_IsConnected())
        except Exception:
            return None

    def wait_ready(self, timeout: float = 60) -> bool:
        """等 OnConnection 收到 3003（報價商品載入完成）才能訂閱"""
        start = time.monotonic()
        next_log = start + 5
        while time.monotonic() - start < timeout and not self.stocks_ready:
            self.pump(0.5)
            if self.last_connection_kind in (SK_DISCONNECT, SK_CONNECTION_FAIL):
                break
            if time.monotonic() >= next_log:
                st = self.quote_status()
                logger.info(f"  等待中… IsConnected={st}（0 斷線 / 1 連線中 / 2 下載中），"
                            f"已收到報價事件 {self.quote_event_count} 次，最後狀態 {self.last_connection_kind}")
                next_log += 5
        if not self.stocks_ready:
            logger.error(f"{timeout:.0f} 秒內沒有收到報價商品載入完成（3003），最後狀態：{self.last_connection_kind}，"
                         f"IsConnected={self.quote_status()}，最後 LOG：{self._last_log()}")
        return self.stocks_ready

    def reconnect_quote(self, timeout: float = 60) -> bool:
        try:
            self.skQ.SKQuoteLib_LeaveMonitor()
        except Exception:
            pass
        self.stocks_ready = False
        return self.login_quote() and self.wait_ready(timeout)

    def disconnect(self):
        try:
            if self.skQ and self.is_quote_connected:
                self.skQ.SKQuoteLib_LeaveMonitor()
                self.is_quote_connected = False
                logger.info("已中斷報價主機連線")
            if self.skC and self.is_connected:
                try:
                    self.skC.SKCenterLib_Logout(self.account)
                except Exception:
                    pass
                self.is_connected = False
                logger.info("已登出群益 API")
        except Exception as e:
            logger.error(f"中斷連線時發生例外：{e}")

    def get_error_message(self, nCode: int) -> str:
        try:
            return self.skC.SKCenterLib_GetReturnCodeMessage(nCode) if self.skC else f"代碼 {nCode}"
        except Exception:
            return f"代碼 {nCode}"

    def _last_log(self) -> str:
        try:
            return f"【{self.skC.SKCenterLib_GetLastLogInfo()}】"
        except Exception:
            return ""

    def __enter__(self):
        if self.connect() and self.login_quote():
            self.wait_ready()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
