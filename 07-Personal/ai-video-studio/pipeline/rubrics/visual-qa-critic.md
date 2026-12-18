# Gate 3B — 獨立 AI 審查官 #2：《多模態視覺質檢 Critic》Rubric

> **執行方式**：在最終 MP4 渲染前，使用 `remotion still` 針對每一幕抽取關鍵幀 PNG，交由具備視覺能力（`read_file`）的獨立審查步驟逐張檢視。
> **熔斷規則**：`max_retries = 2`。任何畫面出現文字截斷、字幕遮擋或圖片畸形不得進入最終渲染。

## 逐張視覺檢查清單

1. **安全邊距與不重疊**：底部 `SubtitleBar` 與右下角圓形吉祥物（`MascotOverlay`）是否遮住卡片重要資訊、按鈕或底部總結條？
2. **前 3 秒大字與蒙太奇螢幕字**：第 1 段 `broll-hook` 的 `heroOverlay`（`[最大數字] + [一句結果]`）是否醒目不壓臉／不遮字？第 2 段蒙太奇每張標籤是否精簡在 4–8 字內？
3. **文字截斷與排版**：標題、卡片內文、`BenchmarkProofCard` 數據條、`ColdWaterCard` 三盆冷水、手機鎖屏通知是否有斷行錯亂、超出圓角邊框或過於擁擠？
4. **高對比易讀性**：字體與背景色對比度是否足夠清晰（手機直看小畫面也能清楚讀字）？
5. **AI 插畫與寫實 B-Roll 品質**：寫實 POV B-Roll 是否零人臉、零亂碼文字、零品牌 Logo？3D 情境插畫與 4 表情吉祥物是否角色一致、無手指畸形？
6. **真實證據清晰度**：`TutorialStepCard`／`KenBurnsEvidenceLayer` 內的實機截圖是否正確載入、焦點紅框精準對齊且 **0 PII 個資外洩**？

## 強制輸出格式（JSON）

```json
{
  "passed": true,
  "frames_inspected": 8,
  "failed_frames": [],
  "fixes": [
    {
      "scene_id": "S04",
      "issue": "底部字幕略微貼近 bottomVerdict 條",
      "fix": "縮減卡片內邊距或精簡第 3 條文字長度"
    }
  ]
}
```
