"""
資料庫連線管理
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./stock_data.db")

# 建立資料庫引擎
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30} if "sqlite" in DATABASE_URL else {},
    echo=os.getenv("DEBUG", "False").lower() == "true"
)

# 多個獨立程式（爬蟲、新聞、分析、網頁）同時讀寫同一個 SQLite：
# 開啟 WAL（讀寫不互鎖）並在被鎖住時等待 30 秒，而不是直接報錯
if "sqlite" in DATABASE_URL:
    from sqlalchemy import event

    @event.listens_for(engine, "connect")
    def _sqlite_pragmas(dbapi_conn, _):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA busy_timeout=30000")
        cur.execute("PRAGMA synchronous=NORMAL")
        cur.close()

# 建立 Session 類別
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """取得資料庫 Session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """初始化資料庫（建立所有表）"""
    from database.models import Base
    from database.models_futures import Base as FuturesBase
    import database.models_ai  # noqa: F401  觀察名單 / AI 判斷表
    
    # 建立所有表
    Base.metadata.create_all(bind=engine)
    FuturesBase.metadata.create_all(bind=engine)

