"""
群益 CapitalClient 流程測試：用假的 comtypes 模擬 SKCOM（不需要 Windows）
驗證：先註冊事件 → 登入 → EnterMonitor → pump 時收到 3003 → 訂閱 → Tick 送到 callback
"""

import importlib
import sys
import types


def _fake_comtypes(state):
    events = {}

    class Obj:
        def __init__(self, kind):
            self.kind = kind

        def SKCenterLib_SetLogPath(self, p): return 0
        def SKCenterLib_GetSKAPIVersionAndBit(self, a): return "2.13.58 x64"
        def SKCenterLib_Login(self, a, p): return 0 if p == "ok" else 300
        def SKCenterLib_GetReturnCodeMessage(self, n): return f"MSG{n}"
        def SKCenterLib_GetLastLogInfo(self): return "log"
        def SKCenterLib_RequestAgreement(self, a):
            state["pending"].append(("center", "OnShowAgreement", ("期貨API同意書:已簽署",)))
            return 0
        def SKCenterLib_Logout(self, a): return 0

        def SKQuoteLib_EnterMonitorLONG(self):
            state["pending"].append(("quote", "OnConnection", (3001, 0)))
            state["pending"].append(("quote", "OnConnection", (3003, 0)))
            return 0

        def SKQuoteLib_RequestTicks(self, page, code):
            state["code"] = code
            state["pending"].append(("quote", "OnNotifyTicksLONG",
                                     (2, 1, 0, 20261021, 93001, 5000, 2300000, 2300100, 2300100, 3, 0)))
            return page, 0

        def SKOrderLib_Initialize(self): return 0
        def ReadCertByID(self, a): return 0 if state.get("cert", True) else 600
        def GetUserAccount(self):
            state["pending"].append(("order", "OnAccount", ("A123456789", "TF,F020000,A123456789,1234567,X")))
            return 0

        def SKQuoteLib_LeaveMonitor(self): return 0
        def SKQuoteLib_CancelRequestTicks(self, c): return 0

    client_mod = types.ModuleType("comtypes.client")
    client_mod.GetModule = lambda path: None
    client_mod.CreateObject = lambda cls, interface=None: Obj(cls)

    def GetEvents(obj, handler):
        # 真的 comtypes 會讀 method.__self__：只接受類別上定義的方法（__getattr__ 產生的函式會失敗）
        for name in dir(type(handler)):
            if name.startswith("On"):
                getattr(handler, name).__self__
        if "__getattr__" in type(handler).__dict__:
            getattr(handler, "OnNotifyTicksLONG").__self__
        events[obj.kind] = handler
        return object()

    def PumpEvents(seconds):
        # 只有 pump 時才送事件，模擬 Windows 訊息迴圈
        while state["pending"]:
            target, name, args = state["pending"].pop(0)
            getattr(events[target], name)(*args)

    client_mod.GetEvents = GetEvents
    client_mod.PumpEvents = PumpEvents
    gen = types.ModuleType("comtypes.gen")
    skmod = types.ModuleType("comtypes.gen.SKCOMLib")
    skmod.SKCenterLib, skmod.SKQuoteLib, skmod.SKReplyLib, skmod.SKOrderLib = "center", "quote", "reply", "order"
    skmod.ISKCenterLib = skmod.ISKQuoteLib = skmod.ISKReplyLib = skmod.ISKOrderLib = None
    root = types.ModuleType("comtypes")
    root.client, root.gen = client_mod, gen
    gen.SKCOMLib = skmod
    return {"comtypes": root, "comtypes.client": client_mod, "comtypes.gen": gen, "comtypes.gen.SKCOMLib": skmod}


def _load(monkeypatch, state):
    for k, v in _fake_comtypes(state).items():
        monkeypatch.setitem(sys.modules, k, v)
    import capital_api.client as c
    import capital_api.futures_subscriber as f
    importlib.reload(c)
    importlib.reload(f)
    return c, f


def test_full_flow(monkeypatch):
    state = {"pending": []}
    c, f = _load(monkeypatch, state)
    assert c.SKCOM_AVAILABLE
    cl = c.CapitalClient(account="A123456789", password="ok")
    assert cl.connect()
    assert cl.cert_ok and cl.accounts[0].startswith("TF,")
    assert "期貨API同意書:已簽署" in cl.check_agreement(wait=0)
    assert cl.login_quote() and not cl.stocks_ready      # 事件還沒送達
    assert cl.wait_ready(timeout=2)                       # pump 後才收到 3003
    ticks = []
    sub = f.FuturesSubscriber(cl)
    assert sub.subscribe_txf(tick_callback=ticks.append)
    cl.pump(0)
    assert state["code"] == "TX00" and ticks[0]["price"] == 23001.0 and ticks[0]["time"] == "09:30:01.005"
    assert sub.subscribe_txf(tick_callback=ticks.append)  # 重連後重訂閱不會重複處理
    cl.pump(0)
    assert len(ticks) == 2


def test_subscribe_before_ready_refused(monkeypatch):
    state = {"pending": []}
    c, f = _load(monkeypatch, state)
    cl = c.CapitalClient(account="A123456789", password="ok")
    cl.connect()
    cl.login_quote()
    assert not f.FuturesSubscriber(cl).subscribe_txf(tick_callback=print)


def test_login_failure(monkeypatch):
    c, _ = _load(monkeypatch, {"pending": []})
    assert not c.CapitalClient(account="A123456789", password="bad").connect()


def test_cert_failure_reported(monkeypatch):
    c, _ = _load(monkeypatch, {"pending": [], "cert": False})
    cl = c.CapitalClient(account="A123456789", password="ok")
    assert cl.connect() and not cl.cert_ok
