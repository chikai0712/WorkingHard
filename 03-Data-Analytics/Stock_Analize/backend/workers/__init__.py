"""
獨立工作程式（worker）

每個 worker 是一個獨立的 Python 程式，各自有排程、紀錄檔與健康狀態：

    python -m workers.crawler   台股 / 大盤 / 籌碼 / 期貨 爬蟲
    python -m workers.news      新聞與公告
    python -m workers.analysis  技術分析（收盤後計算存檔）
    python -m workers.judge     AI 評審團（需要本機登入的 claude / codex / agy）
    python -m workers.capital   群益台指期即時監控（Windows 專用）

任何一個掛掉，其他照常運作；網頁（main.py）只負責顯示，不再跑排程。
共同參數：  run（預設，常駐）| once [工作名稱]（立刻跑一次）| list（列出工作）
"""
