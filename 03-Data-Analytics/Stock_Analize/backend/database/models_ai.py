"""
觀察名單 / 持股 / AI 判斷紀錄（沿用 database.models 的 Base，init_db 會一起建表）
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Boolean, Text, JSON, UniqueConstraint

from database.models import Base


class WatchlistItem(Base):
    """觀察名單與持股（kind=holding 為持股）"""
    __tablename__ = "watchlist_items"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    market = Column(String(10), nullable=False, default="TW")
    name = Column(String(100))
    kind = Column(String(10), nullable=False, default="watch")   # holding | focus | watch
    group = Column(String(50))                                    # 自訂群組
    horizon = Column(String(10))                                  # long | short
    cost = Column(Float)
    shares = Column(Float)
    stop_loss = Column(Float)
    take_profit = Column(Float)
    buy_zone_low = Column(Float)
    buy_zone_high = Column(Float)
    note = Column(Text)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (UniqueConstraint("symbol", "market", name="uq_watchlist_symbol"),)


class AIJudgment(Base):
    """每次評審團判斷的完整紀錄（可回溯）"""
    __tablename__ = "ai_judgments"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    direction = Column(String(10), nullable=False)
    action = Column(String(10), nullable=False)
    confidence = Column(Float, nullable=False)
    agreement = Column(Float, nullable=False)
    status = Column(String(12), nullable=False, index=True)
    gated = Column(Boolean, default=False)
    gate_reason = Column(String(200))
    providers = Column(String(100))        # 例如 claude,openai,gemini
    trigger = Column(String(20), default="manual")   # manual | schedule | signal
    result = Column(JSON, nullable=False)  # ConsensusResult 全文
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class MarketChipDaily(Base):
    """大盤每日籌碼（每天一筆，來源 HiStock 子頁，每天累積、可回溯數月）"""
    __tablename__ = "market_chip_daily"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, unique=True, index=True)

    # 上市三大法人現貨買賣超（億元）
    inst_foreign = Column(Float)
    inst_trust = Column(Float)
    inst_dealer = Column(Float)
    inst_dealer_self = Column(Float)
    inst_dealer_hedge = Column(Float)
    inst_total = Column(Float)

    # 台股期貨三大法人未平倉淨口數
    fut_oi_foreign = Column(Float)
    fut_oi_trust = Column(Float)
    fut_oi_dealer = Column(Float)
    fut_oi_total = Column(Float)

    # 十大交易人（口）
    top5 = Column(Float)
    top10 = Column(Float)
    top5_special = Column(Float)
    top10_special = Column(Float)

    # 台指選擇權
    opt_vol_foreign = Column(Float)      # 交易口數淨額
    opt_vol_trust = Column(Float)
    opt_vol_dealer = Column(Float)
    opt_pc_volume = Column(Float)        # 交易量 P/C 比（%）
    opt_oi_foreign = Column(Float)       # 未平倉淨口數
    opt_oi_foreign_chg = Column(Float)
    opt_oi_trust = Column(Float)
    opt_oi_trust_chg = Column(Float)
    opt_oi_dealer = Column(Float)
    opt_oi_dealer_chg = Column(Float)
    opt_pc_oi = Column(Float)            # 未平倉 P/C 比（%）

    # 上市融資融券
    margin_balance = Column(Float)       # 億
    margin_change = Column(Float)        # 億
    short_balance = Column(Float)        # 張
    short_change = Column(Float)         # 張

    # 指數
    index_close = Column(Float)
    index_change = Column(Float)
    index_change_pct = Column(Float)
    turnover_100m = Column(Float)        # 成交金額（億）

    source = Column(String(50), default="histock")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class WorkerStatus(Base):
    """各獨立程式的健康狀態（每個工作一列），網頁用來顯示哪個功能壞了"""
    __tablename__ = "worker_status"

    id = Column(Integer, primary_key=True)
    worker = Column(String(30), nullable=False, index=True)    # crawler / news / analysis / judge / capital
    job = Column(String(60), nullable=False)                   # 例如 chips、twse_prices
    status = Column(String(10), nullable=False, default="idle")  # running / ok / error / idle
    last_start = Column(DateTime)
    last_end = Column(DateTime)
    last_ok = Column(DateTime)
    last_error = Column(Text)
    last_result = Column(JSON)
    run_count = Column(Integer, default=0)
    fail_count = Column(Integer, default=0)                    # 連續失敗次數
    next_run = Column(DateTime)
    host = Column(String(100))
    pid = Column(Integer)
    heartbeat = Column(DateTime)

    __table_args__ = (UniqueConstraint("worker", "job", name="uq_worker_job"),)


class NewsItem(Base):
    """新聞與公告（台股 + 美股）；以 url 去重"""
    __tablename__ = "news_items"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(30), nullable=False, index=True)    # mops / cnyes / moneydj / udn / ctee / yahoo_tw / yahoo_us …
    market = Column(String(5), nullable=False, default="TW", index=True)   # TW / US
    category = Column(String(30))                              # announcement / news
    title = Column(String(500), nullable=False)
    summary = Column(Text)
    url = Column(String(1000), nullable=False, unique=True)
    symbols = Column(JSON)                                     # 文中提到的代號 ["2330", "AAPL"]
    published_at = Column(DateTime, index=True)
    fetched_at = Column(DateTime, default=datetime.utcnow, index=True)


class AnalysisSnapshot(Base):
    """技術分析結果（每檔每日一列），由 analysis worker 收盤後計算"""
    __tablename__ = "analysis_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    price = Column(Float)
    health_score = Column(Integer)
    score = Column(Integer)
    rule_suggestion = Column(String(20))
    tags = Column(JSON)
    data = Column(JSON, nullable=False)       # 完整指標快照（screener.evaluate 輸出）
    computed_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("symbol", "date", name="uq_analysis_symbol_date"),)
