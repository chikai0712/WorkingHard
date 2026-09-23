#!/usr/bin/env python3
import http.server
import socketserver
import os

PORT = 8765
os.chdir('/Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base')

Handler = http.server.SimpleHTTPRequestHandler
Handler.extensions_map.update({'.html': 'text/html; charset=utf-8'})

with socketserver.TCPServer(("0.0.0.0", PORT), Handler) as httpd:
    print(f"伺服器啟動成功！")
    print(f"請在手機瀏覽器輸入：http://192.168.1.108:{PORT}/面試感謝信.html")
    print(f"或訪問目錄：http://192.168.1.108:{PORT}/")
    print("按 Ctrl+C 停止伺服器")
    httpd.serve_forever()
