# ComfyUI 穿插小劇場短片 Prompts（專為你已下載的 Wan 2.2 TI2V 5B 設計）

你本機的 ComfyUI 已經下載好：
- **影片模型**：`wan2.2_ti2v_5B_fp16.safetensors`
- **背景音樂模型**：`ace_step_1.5_turbo_aio.safetensors`

以下 3 支 **5 秒搞笑小劇場短片**，生成後只要直接放進：
`07-Personal/ai-video-studio/public/episodes/ep01-php2shell/clips/`
並在 `episode.json` 對應的 `clipPath` 填入路徑（例如 `"episodes/ep01-php2shell/clips/clip-01-kitchen-panic.mp4"`），Remotion 就會自動從「動態漫畫版」無縫切換成你的 **Wan 2.2 真實小劇場影片**！

---

## 穿插短片 1：`clip-01-kitchen-panic.mp4`（用在 S03 廚房爆單、廚師跳窗落跑）
- **建議設定**：Wan 2.2 TI2V 5B / 16:9（`832x480` 或 `1280x720`）/ 5 秒
- **英文 Prompt（直接貼 ComfyUI）**：
  > Pixar-style bright 3D cartoon comedy scene inside a cozy modern restaurant kitchen. A ridiculously huge mountain of printed white order receipts pours out of a ticket printer and buries the small stainless steel counter. A red alarm light flashes overhead. A hilarious panicked chef wearing a tall white chef hat drops his spatula in shock, throws his hands in the air, and sprints comically toward the back exit door while vegetables bounce on the table. Bright lighting, expressive comedy faces, crisp clean 3D animation, smooth motion.

---

## 穿插短片 2：`clip-02-waiter-note.mp4`（用在 S05 呆萌服務生看舊便條紙、對奧客敬禮）
- **建議設定**：Wan 2.2 TI2V 5B / 16:9 / 5 秒
- **英文 Prompt（直接貼 ComfyUI）**：
  > Pixar-style bright 3D cartoon comedy scene inside a sunny cafe dining room. A sneaky cartoon customer wearing sunglasses sits at Table 5 and slyly places a bright yellow sticky note on the table with a mischievous grin. A friendly clueless waiter in a neat vest and red bowtie pulls an old wrinkled sticky note out of his apron pocket, looks confused for a second, then enthusiastically salutes the sneaky customer and hands over a giant golden cash register key. Expressive slapstick comedy, bright clean lighting, crisp 3D animation.

---

## 穿插短片 3：`clip-03-shift-change.mp4`（用在 S10 老闆拿大聲公喊全體換班！）
- **建議設定**：Wan 2.2 TI2V 5B / 16:9 / 5 秒
- **英文 Prompt（直接貼 ComfyUI）**：
  > Pixar-style bright 3D cartoon comedy scene in a bright restaurant hallway. A cheerful restaurant manager blows a whistle and holds a green megaphone. Exhausted sleepy old chefs walk out the left exit door waving goodbye, while a fresh energetic team of smiling chefs in crisp spotless uniforms marches happily in from the right holding glowing green checkmarks. Upbeat comedy energy, bright clean daylight, smooth 3D Pixar-style animation.

---

## 加分彩蛋：用你的 `ace_step_1.5_turbo` 生一首輕快搞笑背景音樂！
- **Prompt**：
  > Upbeat quirky comedic pizzicato strings and light marimba background music for a fun tech explainer YouTube video, cheerful playful rhythm, clean modern production, no vocals, 112 bpm
- 存到 `public/episodes/ep01-php2shell/bgm.mp3` 後告訴我，我一鍵幫你混音（自動降到 -22dB 不蓋人聲）！
