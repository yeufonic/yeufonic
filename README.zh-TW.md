<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>帶可編輯樂譜的完整歌曲，由 YuE2 在你自己的 GPU 上生成。</b></p>

<p align="center">
  <img src="docs/readme/chips-zh-TW.svg" alt="從提示詞寫歌 · 翻唱你的錄音 · 純音樂 · 風格 LoRA：自己訓練或匯入 · 嗓音：自己訓練或匯入 · 分軌與母帶"><br>
  <img src="docs/readme/chip-engines-zh-TW.svg" alt="兩種引擎：ComfyUI 或 yue2.cpp"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-zh-TW.svg" alt="yeufonic.com 上的範例"></a><br>
  <a href="app/static/guides/zh-TW.md#jam-jam"><img src="docs/readme/chip-jam-zh-TW.svg" alt="Jam：在一首歌上嘗試不同風格或嗓音，並即時切換"></a><a href="app/static/guides/zh-TW.md#%E4%BA%BA%E8%81%B2%E5%92%8C%E8%81%B2-vocal-harmony"><img src="docs/readme/chip-harmony-zh-TW.svg" alt="和聲：為任何有人聲的版本加入最多 6 層疊加和聲"></a><br>
  <a href="app/static/guides/zh-TW.md#%E5%8D%A1%E6%8B%89-ok-%E4%BC%B4%E5%A5%8F%E5%AF%A6%E9%A9%97%E6%80%A7-karaoke-backing-tracks-experimental"><img src="docs/readme/chip-karaoke-zh-TW.svg" alt="卡拉 OK：去掉主唱，跟著螢幕上的歌詞一起唱"></a><a href="https://yeufonic.com/videos/"><img src="docs/readme/chip-video-zh-TW.svg" alt="音樂影片：歌手演唱你的歌曲，用場景講述一個故事"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#quick-start"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=%E7%89%88%E6%9C%AC&labelColor=17121f&color=7b5cff" alt="版本"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=%E4%B8%8B%E8%BC%89&labelColor=17121f&color=b04dff" alt="下載"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=%E6%98%9F%E8%99%9F&labelColor=17121f&color=d94dc4" alt="星號"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=%E6%9C%80%E8%BF%91%E6%8F%90%E4%BA%A4&labelColor=17121f&color=ff4d94" alt="最近提交"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/%E6%8E%88%E6%AC%8A-%E5%80%8B%E4%BA%BA%E9%9D%9E%E5%95%86%E6%A5%AD-fb923c?style=flat-square&labelColor=17121f" alt="授權: 個人非商業"></a>
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pt.md">Português</a> · <a href="README.ru.md">Русский</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.zh-CN.md">简体中文</a> · <b>繁體中文</b> · <a href="README.ar.md">العربية</a></p>

---

<p align="center">
  <a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">
    <img src="docs/readme/video-tour.jpg" alt="在 YouTube 上觀看 Yeufonic 四分鐘功能導覽" width="840">
  </a>
  <br>
  <sub><a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">在 YouTube 上觀看四分鐘功能導覽（1440p）</a> — 影片中所有音樂都是在 Yeufonic 中於本機製作的。</sub>
</p>

<p align="center">⭐ <b>喜歡 Yeufonic 嗎？</b><a href="https://github.com/yeufonic/yeufonic">在 GitHub 上給它加個星號</a>，幫助更多人發現它。</p>

---

> 本頁是[英文 README](README.md) 的機器翻譯。指南在應用程式中有繁體中文版（選單 → 指南），也可在這裡閱讀：**[繁體中文指南](app/static/guides/zh-TW.md)**。螢幕截圖顯示的是英文介面。

一個為開放音樂模型 [YuE2](https://github.com/multimodal-art-projection/YuE) 打造的網頁介面。
用提示詞寫一首歌，或翻唱你自己的錄音。用一組音樂語料庫在本機訓練
LoRA。兩種方式都能編輯樂譜，然後從成品中分離出分軌。

- **從提示詞寫歌：**根據風格和歌詞寫出樂譜方案，編輯後渲染。
- **選擇你的引擎：**帶 YuE2 節點的 ComfyUI，或適合較小 GPU 的 yue2.cpp（GGUF）。
- **翻唱錄音：**轉錄你的歌，修改旋律與和弦，渲染出新版本。也可以翻唱你自己的某個版本，連同它的樂譜和歌詞。
- **純音樂：**逐段搭建結構，或演奏一段錄音的樂譜。
- **錄一段旋律：**唱、哼或用樂器彈出一段旋律，把幾個小節擴展成一整首歌。
- **翻唱和純音樂的 MIDI 匯入：**用鋼琴捲簾和 sf2 編輯 MIDI。
- **鋼琴捲簾：** 畫出一段旋律，或用 MIDI 鍵盤或電腦鍵盤彈奏，依圖層編輯旋律、樂器與和絃，其餘部分交給 YuE2 來寫。
- **從錄音得到風格：** **提取風格**會聽出一首歌的曲風、樂器、情緒和速度，並替你寫好風格。
- **風格 LoRA：**使用已發布的，或在 ComfyUI 引擎上用一個歌曲資料夾訓練你自己的。
- **錄製的音色：**用你自己的歌聲或語料庫裡的歌手訓練一個音色，讓任何版本都用它來唱（Docker 和 Windows）；見[錄製的音色](#recorded-voices)。
- **Jam：**不停下音樂，給你的版本換個玩法：改變聲音、情緒、速度或歌手，生成保留歌曲旋律與和弦的短片段，留下你喜歡的那一個；見 [Jam](#jam)。
- **渲染時播放：**新歌曲會在其餘部分仍在生成時開始播放，不喜歡就可以停掉，不必等它完成。
- **精修：**從任何版本中清除神經網路算繪可能留下的偽影（尖叫聲、哨音、玻璃般的閃爍、嘶聲），並用頻譜圖和隨設定即時變化的循環，比較原始、精修後的版本和被去除的部分；見[精修](app/static/guides/zh-TW.md#%E7%B2%BE%E4%BF%AE-refine)。
- **卡拉 OK（實驗性）：**為翻唱產生無主唱伴奏，或將任意分離出的 `instruments` 分軌轉為卡拉 OK 版本，可在曲庫中單獨篩選，透過**同步至音訊**（MMS-FA + uroman）在 1,130 多種語言中將歌詞直接強制對齊至人聲波形，搭配 **卡拉 OK** 視覺化舞台跟唱（包含可選的**導唱**提示音以及滑鼠懸停顯示的混音台平衡推桿），並匯出含自訂背景、標題與倒數計時的同步**卡拉 OK MP4 影片**；詳見 [卡拉 OK 伴奏](app/static/guides/zh-TW.md#%E5%8D%A1%E6%8B%89-ok-%E4%BC%B4%E5%A5%8F%E5%AF%A6%E9%A9%97%E6%80%A7-karaoke-backing-tracks-experimental)。
- **歌詞：**從一句話起草歌詞，或從錄音中提取。
- **對唱：**為歌詞的任何一行指定男聲、女聲或兩者，旋律會安排在那個聲部演唱的位置。
- <strong>音樂影片：</strong>為任何版本製作影片：歌手的嘴唇跟隨歌詞，場景講述故事，剪輯踩準音樂的節拍，全部在你自己的電腦上完成（NVIDIA 顯示卡、ComfyUI 引擎）；參見[音樂影片](#music-videos)。
- **語言：**應用程式及其使用指南提供十五種語言，均為機器翻譯：英文（美國和英國）、簡體與繁體中文、日文、韓文、德文、荷蘭文、法文、義大利文、俄文、西班牙文（西班牙與拉丁美洲）和葡萄牙文（巴西與葡萄牙）。
- **復古母帶機架：**擬物化的通道條，具備**母帶**與**人聲**匯流排（即時人聲/伴奏音量平衡與獨奏，自動重複利用保留的錄製音色兩半或分離出的分軌），包含 1073 風格的 EQ、即時頻譜上方的七段參數等化器、76-LN 壓縮器、**501 Chorus Echo**（支援 Sound-on-Sound 與 BPM Sync 的多磁頭磁帶延遲、BBD 立體聲合唱，以及 3 彈簧殘響箱）、立體聲擴展器、**480L 母帶殘響**，以及帶真空管溫暖感的 670 限制器。
- **3D 空間：**母帶機架中的一個模組，在耳機上把版本放到你周圍，可以整個混音或逐條分軌擺放，並存成耳機版本，或存成給環繞喇叭的 5.1（FLAC 或 AC-3）。
- **MCP 伺服器（預設關閉）：**讓 Claude Code 之類的 AI 代理用你自己的話製作歌曲、翻唱和純音樂，用你錄製的音色來唱，加入人聲和聲，換別的方式嘗試，在上面 Jam，為它們配圖，整理進播放列表，以及整理資料庫。見[從 AI 代理使用 Yeufonic](app/static/guides/zh-TW.md#%E5%BE%9E-ai-%E6%99%BA%E6%85%A7%E9%AB%94%E4%BD%BF%E7%94%A8-yeufonicmcp-using-yeufonic-from-an-ai-agent-mcp)。
- **分軌：**把任何版本拆成人聲、鼓、貝斯等，或拆成人聲和伴奏，可使用經典 Demucs 或可選的 **RoFormer**（BS-RoFormer 與能保留和聲的 Mel-Band RoFormer Karaoke），並可將 `instruments` 分軌直接轉為卡拉 OK 版本。
- **給 DAW 用：**把版本存成一個 zip，內含音訊、分軌、MIDI、樂譜和和弦譜。
- **資料庫：**空間、星標，並保存每個版本的設定，以便重新製作。
- **版本面板和編輯器：**左側面板顯示所選版本是如何製作的，而一個大視窗
  （三欄或分步）是製作和修改版本的地方。
- **歌曲配圖：**用本機模型（Flux.2、Gemma）製作歌曲或專輯封面，若想要更好的品質，也可以接上你自己的外部 LLM API
- **不用 Docker 的 Windows：**一個在本機原生安裝一切的安裝程式，給
  不想用 Docker 的人。
- **macOS：**給 Apple Silicon Mac 的磁碟映像檔，在本機原生安裝一切，透過 Metal 在
  Mac 的 GPU 上執行，支援兩種引擎、LoRA 訓練、風格 LoRA 和錄製的音色。它比 NVIDIA 顯示卡
  慢得多：見
  **[yeufonic.com/macos](https://yeufonic.com/macos/)**。
- **原生 Linux：**不用 Docker 安裝 Yeufonic。見 **[原生 Linux](app/static/guides/zh-TW.md#native-linux)**。
- **Docker（Linux 和 Windows WSL2）：**在 Docker 中安裝並執行 Yeufonic。見 **[快速開始](#quick-start)**。
- **[安裝、更新、變更](#install-update-change)：**每種平台上，每件事各一個步驟。
- **用 Yeufonic 生成的範例 LoRA 和歌曲：**  **[範例](https://yeufonic.com/examples/)**

一切都在一台電腦上執行，分成兩部分：應用程式和引擎。用 Docker 時它們是兩個
容器；Windows 安裝程式則以原生方式執行同樣的兩部分。沒有雲端，也不需要帳號；用於歌詞的
外部 LLM 是可選的。

    瀏覽器  ->  應用程式  （本專案）                 http://localhost:8090
                   |
                   v
                 引擎  （ComfyUI + YuE2 節點，或 yue2.cpp）  掌管 GPU

<a id="install-update-change"></a>
## 安裝、更新、變更

| | 安裝 | 更新 | 變更引擎、模型大小或附加元件 |
|---|---|---|---|
| **Windows** | 從[最新版本](https://github.com/yeufonic/yeufonic/releases/latest)執行 `Yeufonic-Setup-<version>.exe`（[更多](#on-windows-without-docker)） | 執行較新的安裝程式。有新版時應用程式會提示 | 再次執行安裝程式並改選其他選項 |
| **原生 Linux** | 從[最新版本](https://github.com/yeufonic/yeufonic/releases/latest)執行 `yeufonic-<version>-linux-x86_64.run`（[更多](app/static/guides/zh-TW.md#native-linux)） | 執行較新的 `.run` | `yeufonic setup` |
| **Mac** | 把 `Yeufonic.app` 從磁碟映像檔拖到「應用程式」（[更多](https://yeufonic.com/macos/)） | 把較新的應用程式拖過去覆蓋 | 結束 Yeufonic，然後執行 `bash /Applications/Yeufonic.app/Contents/Resources/setup.sh`，加上要變更的內容，例如 `--engine yue2cpp` |
| **Docker** | `git clone`、`sh scripts/fetch-models.sh`、`docker compose up -d --build`（[更多](#quick-start)） | `git pull && docker compose up -d --build` | `sh scripts/fetch-models.sh` 加上要變更的內容，例如 `--cpp` 或 `--low-vram`，然後 `docker compose up -d --build` |

更新會保留你的資料庫、設定、LoRA、模型和選擇，並只下載有變動的部分。

如果你喜歡這個應用程式，請給它一顆 ⭐️；如果你想請我喝杯咖啡，請使用 [Buy Me a Coffee](https://buymeacoffee.com/dynamohum)。

<a id="what-it-looks-like"></a>
## 它看起來是這樣

翻唱一段錄音：編輯器視窗的「樂譜」頁，顯示轉錄出的樂譜及其
和弦譜：

[![翻唱一段錄音](docs/screenshots/cover-a-recording.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/cover-a-recording.png)

資料庫佔滿整個視窗寬度，使用寬鬆卡片，左側的版本面板顯示所選
版本是如何製作的。卡片更寬，能顯示更多標題和提示詞；把滑鼠移到卡片的標題、設定或
提示詞上即可讀到全文。一開始使用的是緊湊卡片，面板旁的箭頭
可以把面板收起：

[![寬鬆版面](docs/screenshots/comfy-layout.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/comfy-layout.png)

同樣的畫面，採用 **淺色** 主題，這是 設定 → 主題 中的五種主題之一：

[![淺色主題](docs/screenshots/light-theme.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/light-theme.png)

在編輯器的三欄中從提示詞寫一首歌：

[![寫一首歌](docs/screenshots/write-a-song.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/write-a-song.png)

寫一首純音樂，結構逐段搭建：

[![純音樂](docs/screenshots/instrumental.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/instrumental.png)

為版本做母帶處理：

[![為版本做母帶處理](docs/screenshots/mastering-take.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/mastering-take.png)

在你選擇的歌詞上加人聲和聲：副歌大部分加上方三度，只在各句
結尾加下方三度：

[![在所選歌詞上的人聲和聲](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

整理播放列表和喜歡的歌曲：把最愛的版本收進自訂合集，瀏覽星標曲目，點擊欄位標題排序，並直接跳到任何曲目在資料庫中的空間：

[![播放列表](docs/screenshots/playlists.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/playlists.png)

想聽聽它做出的作品，**[examples](examples/)** 裡有範例歌曲，是用在應用程式中訓練的
風格 LoRA 製作的。它們可以在那個頁面上播放，MP3 也可以下載。

<a id="what-it-does"></a>
## 它能做什麼

- **翻唱一段錄音。**上傳一首歌，轉錄一次，編輯旋律與和弦，然後渲染。
  或從你的某個語料庫中挑一首歌：它的分析中已經有樂譜和歌詞。
  或用你自己的某個版本（儲存 → **用作錄音**），連同它的樂譜和歌詞，不佔額外空間。
  影片檔也可以：它的聲音會被保留為錄音。
  轉錄結果按錄音快取，所以重新渲染時會直接跳到音樂生成。
- **聽出錄音唱了什麼。**翻唱需要歌詞。**提取歌詞** 會分離出人聲，
  聽寫它，並把各行歌詞放到樂譜的各段落下。這是需要時才執行，而不是
  每次都做。若引擎有 Demucs 和 Whisper，人聲的分離和歌詞的聽寫在 GPU 上進行，否則在 CPU 上進行。
  可以把 Yeufonic 設定為使用外部 LLM，以獲得更高的準確度。
- **從提示詞寫歌。**根據風格和歌詞寫出樂譜方案，閱讀、修正，然後渲染。
  寫一個新方案只要幾秒鐘，所以不好的旋律丟掉也不可惜。
- **Jam。**不停下音樂，嘗試一首完成歌曲的其他版本：改變它的聲音、情緒、速度或
  歌手，生成保留旋律與和弦的短片段，留下你喜歡的那一個。見 [Jam](#jam)。
- **同樣的旋律，新的歌詞。**修改你喜歡的版本的歌詞，保持勾選 **保留此旋律**，
  它的樂譜就會配上新歌詞，以同一個種子唱成一個新版本。新方案則會是新的旋律。
- **或完全不用樂譜。**模式中的 *無樂譜* 不寫方案直接唱出歌詞：YuE2 邊唱邊寫旋律與和弦，
  就像最初的 YuE 那樣，做出一首與有方案的歌走向不同的歌。
- **人聲和聲。**YuE2 只唱一條旋律線。為你想要的段落選擇和聲聲部（例如副歌加上方
  三度，再加下方六度），設定每個聲部的音量及它在左右之間的位置，在保留前先試聽一個段落，
  並在完成的版本上選定每個聲部要唱的具體歌詞。*疊唱* 是把主唱再錄一軌，就像
  磁帶複製那樣，一個段落還可以把兩者展開，主唱在左、疊唱在右；主唱本身可以
  調小或調大，也可以往左或往右移。新歌或翻唱會在
  渲染時加上和聲；完成的版本則會得到一個加上和聲的新版本。和聲由
  版本自己的嗓音演唱，若是用錄製的音色唱的版本，則由 YuE2 的嗓音演唱。也可以在
  鋼琴捲簾的和聲軌中逐音寫出和聲，只放在你想要的歌詞上。每個和聲聲部都可以成為獨立的分軌，供
  DAW 使用。見指南中的 *人聲和聲*。
- **選擇和弦有多大膽。**YuE2 傾向於為整首歌寫一個四和弦的
  循環。和聲滑桿從「熟悉」到「調外」，會把規劃器推向它剛才
  沒用過的和弦，而不破壞歌曲的結構。
- **純音樂。**第三種模式：輸入風格和結構，輸出一首沒有人聲的歌。逐段搭建
  結構，為每段設定時長，或讓 YuE2 決定。搭配
  Mothersuperior 的 LoRA ar_lora_inst_v3abc_comfyui.safetensors 使用。或者選一段錄音，它的
  樂譜就會被演奏出來，包括所有段落，任何演唱的旋律都由樂器演奏。
- **用 LLM 起草歌詞和風格。**說說這首歌是關於什麼的、選好結構來使用 **寫歌詞**，
  或在風格框中輸入簡短想法並按 **寫風格**，將它擴展成豐富細緻的音樂風格提示詞
  （子曲風、樂器、節奏、速度、製作、情緒和人聲）。兩者都會使用本機的 Gemma 4，
  或你在設定中設定的外部 LLM。
- **選擇演繹方式。**用六種方式渲染同一份樂譜，從「緊湊」到「寬廣」，
  **變奏** 會用其他方式各渲染一次版本，讓你用耳朵比較。
- **選擇嗓音。**標籤可設定女聲、男聲或對唱，以及嗓音特色。YuE2 沒有人聲
  參數，所以標籤會寫進風格文字中，而版本會保留這個選擇。
- **微調一個版本。**編輯器中的 **高階** 面板可逐個版本設定方案要移到的
  調性和速度、渲染的擴散步數、規劃器的和弦習慣，以及完成檔案的響度和
  淡出。**恢復預設** 可以把它們還原。
- **用你自己的歌訓練 LoRA。**從一個歌曲資料夾準備語料庫，可以是同一位藝人、
  同一種曲風，或幾位風格相近的藝人，再用它訓練一個風格 LoRA。它最適合用在
  從提示詞寫的歌中，因為那時由 LoRA 寫旋律。見下方「訓練 LoRA」。
- **用錄製的音色唱一個版本。**用某人唱歌的錄音訓練一個音色——你自己對著
  內建錄音器唱的，或語料庫裡的歌手——使用它的版本會照常渲染，然後把人聲
  分離出來，用那個音色在其餘部分之上重新演唱。可選：它在自己的容器中執行（見下方「錄製的
  音色」）。
- **聽聽 LoRA 訓練的每一步。**一次訓練每 50 步保留一個檢查點。
  **檢查點** 會用同一個種子，在每個檢查點上各渲染一次同一首歌，成為以
  步數命名的版本。每個都有自己在旋律和結構上的偏好，同時保留 LoRA
  所訓練的風格和聲音。
- **借助風格 LoRA。**把別人訓練好的檔案放進 `models/loras/`，從清單中挑選一個，
  並分別設定對樂譜和聲音的強度。見下方「風格 LoRA」。
- **用三種方式閱讀樂譜。**「展開」會開啟一個全尺寸編輯器，旁邊有和弦尋找與取代，
  下方有三種檢視：和弦譜、真正的五線譜，以及標上各段和弦的
  歌詞。和弦符號放在雙引號中。用尋找與取代一次修正所有地方，
  或在樂譜中手動編輯任何單一和弦。
- **試聽方案，並匯出。**樂譜視窗的 **五線譜** 分頁會播放你編輯後的
  方案，標出正在播放的音符，每條旋律線都用風格中提到的樂器演奏
  ——吉他、鋼琴、弦樂、合成器——風格要求時還有鼓。**下載
  MIDI** 會把樂譜存給 DAW 用，每個聲部一軌：人聲和樂器旋律線、
  和弦及其低音，以及風格要求時的鼓，各自配上 General MIDI 樂器。
- **錄下你自己的旋律。**對著麥克風唱或哼（可選自動修音），或用吉他等樂器
  透過音訊介面彈奏旋律，有節拍器、預備拍和
  耳機監聽（想要延遲最低，請改用音訊介面本身的零延遲監聽）。
  **擴展為完整歌曲** 讓 YuE2 圍繞那幾個小節寫出一整首歌，
  每段副歌都有你的旋律，由你選擇的嗓音演唱，配上你寫的或起草的歌詞。
- **MIDI 匯入與試聽。**把標準 MIDI 檔（`.mid`、`.midi`）拖進「翻唱」
  模式，為原創曲調生成不同、常常出人意料的版本。應用程式會把各軌解析成
  人聲旋律、伴奏和和弦，提取內嵌的歌詞，並透過 FluidSynth 和隨附的
  General MIDI SoundFont（`.sf2`）提供高傳真試聽。
- **分軌。**提取人聲、鼓、貝斯、其他，並可選吉他和鋼琴；若引擎有 Demucs，就在
  引擎佇列中於 GPU 上進行，否則在 CPU 上。也可以只拆成人聲和
  樂器，做成伴奏。
  可以單獨下載，或打包成 zip 下載。
- **空間。**按專案把版本分開：每首歌、每張專輯一個空間，或一個放草稿的空間。建立、
  重新命名和刪除空間，並把版本從一個空間移到另一個。
- **用數值設定取樣。**方案多樣性和演繹方式會替你設定模型的取樣；高階+ →
  取樣 可以為任一階段手動設定 temperature、top_p、top_k 和 repetition_penalty，一次一個值。
- **版本備註。**在任何版本上寫幾句自己的話：它的用途、要保留的部分、要剪掉的部分。
  搜尋會依備註找到版本，版本的配方檔也會帶上它的備註。
- **把版本的配方存成檔案。**把版本的歌詞、樂譜、種子和設定存成一個小檔案，可以單獨存，
  也可以連同音訊和（翻唱的話）它的錄音一起存，再在任一引擎上匯入成同一個版本：用來保存配方，或
  分享給其他 Yeufonic 使用者。連同錄音一起儲存的翻唱會完整抵達，並連結到那段錄音，
  版本的人聲和聲也會一起帶過來。
- **把版本存成影片。**有圖片的版本可以存成 MP4，在整首歌的長度內顯示
  那張圖片，WhatsApp 等通訊應用程式會把它當成影片傳送和播放，而不是當成檔案。
- **把版本存給 DAW 用。**一個 zip，內含 24 位元 WAV 格式的版本、它的分軌、MIDI 和 ABC 格式的樂譜、
  標有速度和調性的和弦譜，以及配方，方便在 DAW 中繼續製作。
- **節拍追蹤的節拍音軌（C）。**切換播放器旁的 **C**（或按 **C**）即可聽到跟隨版本實際節奏的
  即時木魚聲節拍（重音強拍），或在 **儲存** 中勾選 **包含節拍音軌**，將一條從 0:00 對齊的 MP3
  隨下載一起打包（與 FLAC、WAV、MP3 或影片一起打包進 zip，直接加入 **給 DAW 用** 的 zip，
  或在未選擇任何格式時單獨儲存）。它在 CPU 上透過 Beat This!（MIT）執行，樂譜中有 `Q:` 標頭時
  會自動消除 2× / ½× 速度歧義，並將節拍結果快取在音訊檔案旁邊。可在 **設定 → 音訊、版本和分軌** 下
  調整其音量（20%–200%）。
- **再試幾個，以及對比。**用一組新種子或其他 LoRA 規劃器
  強度再次渲染一個版本，然後從歌曲的同一位置播放你勾選的那些互相比較，
  響度已匹配，也可以選擇盲聽。
- **版本保存在它所來自的版本裡。**變奏、再試幾個和檢查點
  所產生的版本，會保存在它們所來自的版本中，所以空間裡列出的是歌曲，而不是每首歌的每一次
  渲染。只要版本裡有內容，卡片上就會出現一個按鈕，按下後會在卡片下方的
  面板中打開它們，每一個都和其他版本一樣，也可以取出來獨立存在。
- **每個版本一張圖片。**每個新版本都會得到一張歌曲的圖片，顯示在版本卡片後面、
  版本面板頂端和編輯器後面（若在這台電腦上繪製，它會等歌曲完成後才開始，所以絕不會
  拖慢歌曲）：先根據標題、風格和開頭的歌詞寫出描述，不需要 LLM，然後由
  FLUX.2 klein、FLUX 3 klein 或 FIBO 2.0 在這台電腦上幾秒鐘內畫出來（安裝選項或輔助指令；FLUX.2 klein 9B 和
  ComfyUI FLUX 3 klein 可以依指南中的逐步說明手動加入），或由外部 LLM 的圖像模型畫出來，再去除它的背景。編輯器的 **圖片** 按鈕可以畫一張新的，或回到
  素色背景。兩種繪圖方式都沒有時，就沒有圖片。
- **封面工作室（A）。**塑造版本的圖片：引導式提示詞（預設風格或你自己的風格，用來作畫的標題、
  風格和歌詞，由模型寫上的標題文字，唱片封套磨損感），或按原文送出的你自己的提示詞；疊在
  圖片上的文字（標題、藝人名稱等），可設定字型、顏色、封套邊框，並可拖曳擺放，
  儲存後仍可編輯，也能用在同一空間的其他版本上；這張圖片的提示詞撰寫者、圖像生成器和
  種子；上傳或下載封面，帶或不帶文字。之前的圖片保留在
  **之前的封面** 中，最多十二張，可以查看並找回，連同文字。從版本儲存的 FLAC 或 MP3
  會帶上封面和藝人名稱。
- **資料庫。**每個版本都保存它的樂譜、風格、歌詞、種子和設定，所以可以
  重現、重做、加星標或刪除。按標題、風格、歌詞或 LoRA 搜尋，可以在一個空間或
  所有空間中搜尋。勾選多張卡片，一個按鈕就能全部清除。單鍵快捷鍵作用於所選版本：
  母帶處理、編輯、詳細資訊、標準化、變奏、再試幾個、加星標和刪除。
- **在所有檢視中常駐的播放器。**真實的波形，點擊即可跳轉；在資料庫中上一首、下一首
  （在 Jam 中則是 Roll History 的片段），十秒快轉快退、重複、A–B 循環、速度和音量，還有給結尾太突然的版本加的淡出（播放時就能聽到，並寫入儲存的檔案），並有鍵盤快捷鍵。開關 Jam 或編輯器時，底部播放器保持可見且不中斷；點擊左下角正在播放的標題（播放音訊時會脈動）總會直接跳到目前正在播放的版本——若正在播放的是 Jam 片段，則重新打開它的 Jam 頁面。旁邊的 **C**、**J** 和 **A** 按鈕會切換節拍追蹤的節拍音軌，或在 Jam、封面工作室中打開所選版本，在開啟時或版本有 Jam 片段、圖片時按鈕會亮起。
- **播放列表和喜歡的歌曲。**把版本歸入自訂播放列表，並在專屬的檢視中瀏覽你加了星標的
  歌曲。按標題、時長或加入日期排序，點擊任何歌曲標題即可直接跳到它在資料庫中的
  空間，並用滑鼠移到封面上出現的控制項直接播放曲目。
- **音訊視覺化與歌詞顯示。**可展開的視覺化工具會即時顯示頻率
  長條、波形示波器或圓形頻譜，旁邊是可捲動的歌詞頁檢視，
  可設定色彩主題——或是 Yeufonic 標誌本身，隨著音樂呼吸。**無**
  只顯示版本的圖片，靜止不動，給跑不動動態畫面的電腦用。
- **有新版本時會通知你。**應用程式每四小時會詢問自己的網站是否有更新的
  版本——只有一個請求，其他什麼都不會離開這台電腦。有新版本時，版本號旁會出現一個不顯眼的小標籤，
  選單中的 **檢查更新** 也會提供安裝程式（Windows），或更新 Docker 副本的
  兩條指令。兩者都可以在 設定 中關閉。


<a id="jam"></a>
## Jam

Jam 用來嘗試一首已有歌曲的其他版本，而不停下音樂。從一個版本打開它（版本面板上的 **Jam**，
或 **J**），那個版本就是 **種子**。Jam 共用常駐的底部播放器——開關 Jam 都不會中斷播放，在應用程式的任何地方點擊左下角正在播放片段的脈動標題，就能直接回到它的 Jam 頁面。改變聲音（曲風、樂器、製作和節奏，
各有自己的強度，或已儲存的風格或 LoRA）、在「暗到亮」和「平靜到激昂」面板上的情緒、
速度、歌手（人聲列中有 **歌詞** 按鈕，可逐個片段微調歌詞，或用 **寫歌詞** 寫新詞），然後按 **Roll**，或按旁邊的骰子，保留所有設定換一個新種子。短片段保留歌曲的旋律與和弦，用新的
聲音演奏，在上一個片段循環時切換過去。**Plan & Roll** 則寫一個新編曲，適合比
聲音更大的改變。**Roll 歷史** 上的 **同步**（有兩軌後預設開啟）可在種子和任何片段之間、在播放的完全相同位置即時切換（用每張卡片的 **播放** 按鈕、播放器的 **Previous / Next** 按鈕、**Shift+Left / Shift+Right**，或 **0** 切到種子、**1–9** 切到 **Pass #1–#9**、**Shift+0–9** 切到 **Pass #10–#19**——搭配播放器的 **A–B** 循環來比較單一段落）。點擊任何片段，在它的基礎上做下一個；在編輯器中打開一個，把它微調成獨立的版本；並把你喜歡的那個在你的空間中渲染成完整歌曲：

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

[使用指南](app/static/guides/zh-TW.md#jam-jam)中有詳細說明。

<a id="music-videos"></a>
## 音樂影片

把一個版本變成音樂影片。說明由誰來唱，選擇一種風格，應用程式就會為歌曲寫一個故事，繪製其中的場景，並逐個鏡頭拍攝，歌手的嘴唇跟隨歌詞。你可以閱讀故事，在拍攝之前檢視每個場景，也可以只重做某一個鏡頭而不動其他部分。範例見 [yeufonic.com/videos](https://yeufonic.com/videos/) 和 [YouTube](https://www.youtube.com/playlist?list=PLFbuXKGrUf8M)。

它需要 ComfyUI 引擎和 NVIDIA 顯示卡，可在 Windows、Linux 或 Docker 上使用，並需要大約 60 GB 的可用磁碟空間。已在配備 16 GB 顯示記憶體的 RTX 4070 Ti SUPER 和 64 GB 記憶體的電腦上測試。影片模型比那張顯示卡的記憶體大，因此 ComfyUI 會把一部分放在電腦記憶體中。更小的顯示卡也能執行，但會慢得多：有使用者在配備 8 GB 顯示記憶體的 RTX 4060 和 32 GB 記憶體的電腦上製作了整首歌的影片。大致參考：為一首 3 分鐘的歌曲製作影片，16 GB 顯示卡大約需要 30 到 40 分鐘，而 8 GB 顯示卡每分鐘歌曲大約用了 30 分鐘。

影片模型是 Lightricks 的 LTX-2.5，可選下載，共 40 GB，由安裝程式加入：在 Windows 上勾選 **Music videos (LTX-2.5)**，在 Linux 上於 `yeufonic setup` 中選擇它，使用 Docker 則執行 `sh scripts/fetch-models.sh --videos`。指南逐步說明了這個過程，並帶你做出第一支影片：[音樂影片](app/static/guides/zh-TW.md#%E9%9F%B3%E6%A8%82%E5%BD%B1%E7%89%87-music-videos)。

<a id="style-loras"></a>
## 風格 LoRA

LoRA 是一個小檔案，讓 YuE2 偏向某種聲音：一種曲風、一種傳統、一種製作風格。
把它放進 `models/loras/` 再按 **重新掃描**，或用 **安裝**，它就會出現在編輯器聲音設定中的 **風格
LoRA** 清單裡，三種模式都有。**下載** 可以把它交給別人。
這是它在編輯器中被選中的樣子，帶著它的強度和風格中的觸發詞：

[![風格 LoRA](docs/screenshots/style-lora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/style-lora.png)

這些通常是別人發布的檔案，例如在 Hugging Face 上，
而應用程式的工作是讓你不必了解它們的構造就能使用：

- **兩種強度，因為 LoRA 有兩半。***規劃器* 決定演奏什麼：樂譜
  方案——曲式、和聲、樂句——以及渲染據此寫出的音樂。*音色* 決定音訊。只
  包含其中一半的檔案，另一個強度會變灰；這個引擎無法載入的檔案
  會在清單中標明，而不是在渲染中悄悄失敗。
- **觸發詞會替你處理。**這些檔案大多數只有在風格文字
  以它們訓練時用的詞開頭時才有明顯作用。選擇 LoRA 會把它的觸發詞放到
  風格最前面，切換時會替換，選「無」則會移除。
- **每個都說明自己是什麼。**清單按發布者分組，每一項都帶有
  作者自己的描述和建議強度，顯示在選項上和工具提示中。你自己的
  LoRA 只要在旁邊放一個 `.txt` 也能有同樣效果：第一行是名稱，接著一行 `Trigger:`，然後是
  描述。

[使用指南](app/static/guides/zh-TW.md#%E9%A2%A8%E6%A0%BC-lora-style-loras)中有詳細說明，包括可以匯入 Yeufonic 的
第三方 LoRA 連結。

<a id="recorded-voices"></a>
## 錄製的音色

錄製的音色是一位歌手的嗓音，用他們唱歌的錄音訓練而成：你自己的，或語料庫裡的歌手。從選單打開
**音色** 來製作一個，然後在編輯器的 **錄製的音色** 欄位中選擇它，三種模式都可以。使用它的
版本會照常渲染；然後它的人聲會從伴奏中分離出來，用這個音色重新演唱，再
混回去。這是一個用某人自己的錄音訓練好的音色，以及它的設定和它所學習的素材：

[![錄製的音色](docs/screenshots/voices.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/voices.png)

它是可選的。用 Docker 時，它在引擎旁邊自己的容器中執行：

```sh
sh scripts/fetch-models.sh --voice      # about 1.1 GB into models/voice/
echo COMPOSE_PROFILES=voice >> .env
docker compose up --build
```

- **你自己的嗓音，或語料庫裡的歌手。****新增音色** 可以建立錄音音色，或用
  語料庫的歌曲訓練的音色。錄音音色會在它的頁面上收集錄音：**錄製…** 打開內建錄音器，
  唱完一段就加入一段，絕不自動修音；**上傳…** 接受音訊檔；**從庫中…** 加入你
  已有的錄音，例如你為翻唱錄的人聲，而不複製它們。涵蓋你音域的大約十分鐘歌聲
  就很足夠，頁面會幫你累計。
- **只分離需要分離的部分。**每段錄音都會註明它是純人聲還是帶伴奏的
  歌曲。純人聲（例如對著錄音器唱的）會直接使用，更快，嗓音也
  更乾淨；歌曲則先用 BS-Roformer 分離。
- **屬於音色的設定，以及屬於版本的設定。****八度** 可把音色上移或下移，給音域
  和版本相差很遠的歌手用；**人聲音量** 和 **樂器音量** 設定重新混音的平衡；
  **相似度** 設定它多貼近歌手本身的聲音（越高越像本人，但也可能聽起來更
  加工；在 100% 時，歌手從未唱過的詞可能會含糊不清，下方會有一行提示）。
  **尾音閘限** 柔和地淡出樂句結尾安靜的殘響尾巴和串音，**發聲門檻** 設定音高
  追蹤器要多有把握才把一幀當作有音高的音符來唱，**最低音高** 把低於歌手
  最低音的頻率標為無聲——調高 **尾音閘限**（*適中* / *Tight*）和 **發聲門檻**（*嚴格* / *非常嚴格*）可去除
  唱句結尾低沉如呻吟的雜音。它們是音色頁面上的預設值；編輯器和
  **Jam** 都會在所選音色下顯示全部十三項設定，可為單一版本修改，版本檔案也會帶上它們。
- **在製作版本前先試聽。****共振峰** 讓音色更大更低沉，或更小更明亮，
  音高不變；**混合** 把它和產生它的渲染人聲混在一起。在編輯器中，所選音色旁的
  **設定** 會打開所有這些選項，**試聽** 會播放這個音色唱的一段短循環（男聲或女聲，用
  Yeufonic 製作），在你調整設定時反覆播放。**另存為新音色…** 把你聽到的保存為獨立的
  音色，共用同一個模型。Docker 安裝需要為此重建音色服務（`docker compose up -d --build`）。
  你自己的循環也可以加入：一段單一嗓音獨唱、無效果的短錄音，15 到 30 秒，放在
  資料庫的 `voice-loops` 資料夾（這裡是 `data/voice-loops`；Windows 安裝中則在它的 `data` 資料夾內，除非
  `data_dir` 指定了其他位置），會以檔名列出（FLAC、WAV、MP3、M4A、OGG 或 Opus）。
- **訓練在 GPU 上排隊等候**，和 LoRA 一樣，並在工作標籤中顯示進度。設定 →
  *音色訓練* 設定音色從多少歌聲學習、訓練多少輪，以及訓練器架構（預設為 **RefineGAN**，
  若安裝時略過則在下載權重前會先詢問，或 **HiFi-GAN**）；批次大小依 GPU
  記憶體而定。**下載音色** 把訓練好的音色存下來送給別人，**匯入音色…** 加入一個音色，或來自其他地方的 RVC/Applio
  模型（它的 zip，或一起選取的 `.pth` 和 `.index`）。沒有索引匯入的音色
  之後可以用 **新增索引…** 補上，因為相似度會用到它。
- **現成的音色。**AI 音色範例，即其他人製作的 RVC 模型，可以從
  [voice-models.com](https://voice-models.com/) 等網站取得。**匯入音色…** 可直接接受下載的 zip。

結果是疊在分離伴奏上的轉換人聲，所以聽起來不如 YuE2 自己唱的人聲那麼
自然無縫；乾淨、無效果的錄音能得到最乾淨的音色。在 Windows 安裝中，它是安裝程式的一個元件
**Recorded voices**，而不是容器；在 Mac 上則是設定的一個選項（`setup.sh --voices`），
音色在 Mac 的 GPU 上訓練和演唱。

<a id="training-a-lora"></a>
## 訓練 LoRA

從選單打開 **語料庫**。應用程式會準備一個 **語料庫**：一個歌曲資料夾。通常這
會是某位藝人或某種曲風，用來訓練你的 LoRA。每首曲目都會分離
人聲、找出調性、速度和段落，並起草歌詞。然後你把它匯出為
訓練集，再用它訓練風格 LoRA。**全部執行** 會依序完成這三步，適合
你不想守著等的大型語料庫。訓練會佔用 GPU 直到結束，之後
LoRA 會出現在風格 LoRA 清單中，並為它學過的每首歌附上一個風格標籤。訓練
也會每 50 步儲存一個檢查點，收在清單中它的 LoRA 底下；語料庫的 **編輯**
表單會按訓練次數列出它們及其大小，讓你刪除不需要的。每個都對
風格有自己的詮釋。選好 LoRA 後，**刪除 LoRA** 旁的 **檢查點** 會用一個種子，在每個檢查點上各做一次
面板會做的東西，讓你用耳朵比較。若要節省
空間，設定中的 **訓練檢查點** 可以在訓練結束時刪除它們。要分享 LoRA，按選擇器下方的 **下載**：zip 會帶上
它的標籤，對方用 **安裝** 加入。

你的語料庫，每位藝人或每種曲風一個：

[![語料庫](docs/screenshots/corpora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpora.png)

一個語料庫，已分析、匯出並訓練，顯示每首歌的調性和速度：

[![一個語料庫](docs/screenshots/corpus.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpus.png)

它在從提示詞寫的歌中作用最大，因為那時由 LoRA 寫旋律。規劃器和音色通常調到
約 0.70 效果最好，但請多實驗找出最佳點，並把它們存為該 LoRA 的預設值。在翻唱中由你的錄音決定旋律，所以
音色可以保持在接近 0.50。[使用指南](app/static/guides/zh-TW.md#%E8%AA%9E%E6%96%99%E5%BA%AB%E8%88%87%E8%A8%93%E7%B7%B4-lora-corpora-and-training-a-lora)會一步步
帶你完成。

語料庫中每首分析過的歌都可以直接翻唱：從錄音清單中挑選它，選一個
LoRA，然後渲染，不用等轉錄或歌詞提取。風格會自動填入
這首歌被學習時的風格。見
[翻唱語料庫中的歌曲](app/static/guides/zh-TW.md#%E7%BF%BB%E5%94%B1%E8%AA%9E%E6%96%99%E5%BA%AB%E4%B8%AD%E7%9A%84%E6%AD%8C-covering-a-song-from-a-corpus)。

在推薦的完整品質（BF16）模型上訓練需要約 12.5 GB 的 GPU 記憶體，大部分
用在準備歌曲時（低記憶體的 INT8 模型約需 6 GB），可用記憶體不足時，訓練視窗
會發出警告。

一次訓練多少步，以及它能學到多少，都可以修改：見
[環境變數](#training)。

它預設開啟。在應用程式上設定 `TRAINING_ENABLED: "0"` 可以關閉它，`WITH_TRAINER=0` 則讓
引擎映像檔不包含訓練器。

<a id="on-windows-without-docker"></a>
## 在 Windows 上，不用 Docker

一個小巧的安裝程式會在 Windows 上原生安裝 Yeufonic。
它不需要 Docker、不需要 WSL，也不需要系統管理員權限。執行較新的安裝程式會自動更新現有的
安裝；再次執行它也是變更模型大小的方式（見下方）。

**你需要：**

- Windows 10 22H2 或 Windows 11，64 位元。
- NVIDIA 顯示卡，RTX 30 系列或更新，並安裝較新的驅動程式。建議 12 GB 顯示記憶體，
  8 GB 足以製作歌曲。6 GB 或更少時，請選擇較小的模型：ComfyUI 的低顯存
  模式，或 yue2.cpp 的 Compact 或 Low-VRAM 大小，可在 4 GB 顯示卡上執行（見
  [選擇模型大小](https://github.com/yeufonic/yeufonic#choosing-a-model-size)）。訓練 LoRA 可能
  需要更多顯存：準備歌曲時需約 12.5 GB 可用，所以使用推薦的 BF16 模型時，16 GB 是實際上的最低
  要求。若在安裝時選擇 INT8 模型，8 GB 顯示卡也能用來訓練。
  不支援 AMD 和 Intel 顯示卡。
- 16 GB 記憶體和約 30 GB 可用磁碟空間，資料庫越大需要越多。
- 網路連線，用於約 27 GB 的下載（使用較小的低記憶體模型時為 23 GB，見
  [選擇模型大小](#choosing-a-model-size)），大部分是模型。樂譜預覽
  會在播放時自行下載音符取樣，每種樂器約 7 MB。

安裝程式會在下載任何東西前檢查這些條件。

**安裝：**

| | |
|---|---|
| [![歡迎：顯示卡和條款](docs/screenshots/installer-welcome.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-welcome.png) | [![設定：引擎、模型大小和附加元件](docs/screenshots/installer-setup.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-setup.png) |
| [![安裝：進度和安裝記錄](docs/screenshots/installer-install.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-install.png) | [![完成](docs/screenshots/installer-done.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-done.png) |

1. **下載** `Yeufonic-Setup-<version>.exe`，來自
   [最新版本](https://github.com/yeufonic/yeufonic/releases/latest)。
2. **執行它。**安裝程式目前尚未簽署，所以 Windows 可能會顯示 *Windows protected your PC*。
   選擇 *More info*，然後選 *Run anyway*。
3. **選擇你的選項。**安裝程式從 **Welcome** 頁開始，它會列出你的顯示卡，並為它推薦
   引擎和模型大小。接著：
   - 接受條款，按 **Next** 進入 **Setup**。
   - 選擇 **引擎**：*ComfyUI*（預設）什麼都能做，包括 LoRA 訓練；*yue2.cpp*
     較小，適合記憶體較少的顯示卡，不能訓練 LoRA（它的語料庫頁列出已安裝的
     LoRA，可匯入、瀏覽和刪除）。
     [選擇引擎](#choosing-an-engine)說明如何決定。之後若要切換，再次執行安裝程式
     並選另一個：你的資料庫、設定和 LoRA 都會保留。
   - 選擇 **YuE2 模型大小**：*Full quality*（預設，也是我們推薦的）或 *Low
     memory*，一個給顯示記憶體很少的顯示卡用的較小模型。之後若改變主意，
     再次執行安裝程式並在此頁選另一個；它會下載新的並保留
     舊的，所以換回來不需要下載任何東西。ComfyUI 還有 *Low-VRAM mode*，適合 6 到 8 GB
     的顯示卡。用 yue2.cpp 時，同樣的選擇是 yue2.cpp 自己的大小：*Standard*（Q8），預設勾選，
     *Full quality*（BF16，7.2 GB，約兩倍的顯示記憶體），以及兩個給較小顯示卡的 *Compact*（Q6）
     和 *Low-VRAM*（Q5），可容納的歌曲較短。[選擇模型大小](#choosing-a-model-size)說明如何決定。
   - 選擇是否包含 **Lyric drafts (Gemma 4)**。若你會設定
     外部 LLM，就不要選它；這可以省下 8 GB 的下載（用 yue2.cpp 時為 6 GB）。
   - 選擇是否包含 **FLUX.2 [klein]**，預設不勾選。它在這台電腦上為每個版本
     畫一張圖片，約需下載 8 GB。若你的外部 LLM 能
     畫圖（Gemini 可以），或你不想要圖片，就不要選它。
   - 選擇是否包含 **FIBO 2.0 (take pictures)**，預設不勾選：搭配 turbo 附加元件產生攝影風格的
     版本圖片（僅限 ComfyUI，建議 16 GB 顯示卡，CC BY-NC 4.0
     僅限非商業用途，約需下載 15.6 GB）。
   - 選擇是否包含 **Style LoRAs**，預設不勾選：由各自作者製作的 41 個風格 LoRA
     （香頌、義大利歌謠、保加利亞人聲、卡瓦里、激進雷鬼、J-pop、夢幻流行、老派
     嘻哈、阿拉伯器樂、阿拉伯馬卡姆搖滾，以及 16 個概念滑桿），每個都附有觸發詞和建議強度，需下載
     4.2 GB。它們採用 CC BY-NC 4.0；[它們的儲存庫](https://huggingface.co/pshields/yue2-style-loras)
     列出了每位作者。
   - 選擇是否包含 **Music videos (LTX-2.5)**，預設不勾選：拍攝[音樂影片](#music-videos)的模型（僅限 ComfyUI，LTX-2.x Community License，約需下載 40 GB）。勾選它也會勾選 Gemma 和 FLUX.2 klein，它們負責編寫故事和繪製場景。
   - 選擇是否包含 **Recorded voices**，預設勾選：用錄音訓練歌手的嗓音，
     你自己的或語料庫的歌曲，並讓版本用它來唱（見[錄製的音色](#recorded-voices)）。
     約需下載 4 GB；若你不會使用，請取消勾選。
   - 保留或變更資料夾。預設是 `%LOCALAPPDATA%\Programs\Yeufonic`。每個部分都會註明是否
     已經安裝，頁面底部則顯示將下載哪些內容。
4. **等待安裝完成。****Install Now** 會在安裝程式視窗內執行安裝，顯示進度，並在
   **Show install log** 下顯示它所做的一切：它會檢查電腦，然後從各部分自己的
   發布者下載，並與公布的校驗和比對。若下載中斷，再次執行安裝程式：
   它會從中斷處繼續。**Cancel** 會停止全部。
5. **啟動 Yeufonic**，從 **Done** 頁（勾選 *Launch Yeufonic when I click Finish*）、開始功能表或桌面。它會在幾秒內
   以自己的視窗開啟，同時引擎完成啟動。它的圖示位於時鐘旁：點擊可打開
   視窗，按右鍵可結束。關閉視窗後 Yeufonic 仍在那裡執行，所以
   渲染或訓練會繼續進行。開始功能表中的 *Yeufonic (with console)* 會帶著一個
   隨時回報狀態的視窗啟動它，供需要診斷問題時使用。

**連接埠和資料夾：**安裝資料夾中的 `settings.ini` 可以變更它們。建立它，寫上
`[yue2]` 段落和你需要的那幾行，然後重新啟動 Yeufonic：

```ini
[yue2]
app_port = 8090
engine_port = 8188
data_dir = D:\YuE2 library
import_roots = D:\Music
open_browser = yes
window = app
engine_args = --disable-dynamic-vram
unload_when_idle = auto
```

`engine_args` 會在啟動引擎（ComfyUI）的指令中加入參數，用於它在某台電腦上行為異常時；
它自己的 `--help` 會列出這些參數。除非需要，否則不要加。`cpp_engine_args` 對 yue2.cpp 有同樣作用，它的
參數不同：從 ComfyUI 切換過來的安裝會保留它的 `engine_args` 以便切換回去，而 yue2.cpp
不會讀取它們。

`unload_when_idle` 決定何時要求引擎釋放顯示卡的記憶體。`auto`（預設）
在版本的圖片畫完後釋放，這樣 FLUX.2 klein 就不會在你的歌曲和其他程式底下一直佔著記憶體；
`1` 還會在引擎的工作做完時就釋放，代價是下一個版本要重新載入歌曲模型；
`0` 則從不釋放。

`data_dir` 是資料庫所在的位置（預設是安裝資料夾中的 `data`）。`import_roots`
是可以用來建立語料庫的資料夾，以逗號分隔（預設是你的使用者資料夾）。
視窗使用你預設瀏覽器的應用程式模式（若它有的話：Chrome、Edge、Brave 或 Vivaldi），
否則使用 Windows 內建的 Microsoft Edge 的。無論哪種，它都使用自己的設定檔，
所以你的瀏覽內容不會帶進來。`window = browser` 則改為在你的預設瀏覽器中以一般分頁
開啟 Yeufonic。
其他設定是環境變數：見[環境變數](#environment-variables)。

**更新：**執行較新的安裝程式。有新版時應用程式會告訴你：版本號旁的小標籤會替你
下載它。你的資料庫、設定和模型都會保留，而且只下載有變動的部分。

**變更引擎、模型大小或附加元件：**再次執行安裝程式（你手上的或較新的），並在它的 Setup 頁上
做不同的選擇。

**解除安裝：**使用 *設定 → 應用程式*。它會問兩件事：
- **保留你的資料庫嗎？**你的歌曲、版本、語料庫和 LoRA。除非你另有選擇，否則為「是」。
- **也保留已下載的模型嗎？**它會顯示它們的大小。除非你另有選擇，否則為「否」，以便
  釋放空間。

保留的內容會留在安裝資料夾中，再次安裝時會在那裡找到它們，所以保留的模型
不會再次下載。刪除那個資料夾就會移除它們。

**如果出了問題：**
- **記錄：**安裝資料夾中的 `logs` 資料夾包含 `install.log`、`engine.log` 和
  `app.log`，使用 yue2.cpp 時還有附加元件的 `gemma.log` 和 `pictures.log`。
- **修復：**開始功能表中的 *Repair Yeufonic* 會再次執行安裝。
- **同時使用 Docker：**Docker 版的 Yeufonic 使用相同的連接埠和相同的 GPU，
  所以啟動一個之前先停止另一個。

<a id="requirements"></a>
## 系統需求

- 在 Windows 或 Linux 上，建議使用 12 GB 或以上顯存的 NVIDIA GPU，搭配 16 GB 系統記憶體。8 GB 顯示卡
  值得一試：ComfyUI 會把放不下的部分移到系統記憶體，所以仍然可用，不過
  較小的顯示卡通常晶片也較慢，渲染時間會更長。在本機訓練 LoRA 需要
  更多：使用 BF16 時，準備歌曲期間需約 12.5 GB 可用顯存，所以 16 GB GPU
  顯存和 32 GB 系統記憶體是實際上的最低要求（引擎會把 11.5 GB 的 YuE2 權重
  和資料集快取暫存在主機記憶體中；在 WSL2 上，請在 `.wslconfig` 中設定 `memory=32GB`）。使用 INT8 模型時，
  8 GB 顯示卡也能訓練 LoRA。無論如何，你都可以使用
  在其他地方訓練好的 LoRA。這些數字是 ComfyUI 的：記憶體較少的顯示卡，
  應選擇 yue2.cpp 引擎（見[選擇引擎](#choosing-an-engine)）；它的 Low-VRAM 大小
  可在 4 GB 顯示卡上執行，歌曲較短（見[選擇模型大小](#choosing-a-model-size)）。
- Docker 和 NVIDIA container toolkit，讓容器能看到 GPU。
- 支援 CUDA 13.0 的 NVIDIA 驅動程式：`nvidia-smi` 的第一行顯示 `CUDA Version: 13.0` 或更高。
  驅動程式較舊時，在建置引擎前於 `.env` 中加入 `TORCH_CUDA=cu128`。一切都能運作，
  但低記憶體模型會慢很多（見[選擇模型大小](#choosing-a-model-size)）。這是
  ComfyUI 的情況：yue2.cpp 的現成映像檔需要 CUDA 13.0。
- 使用 ComfyUI 時約 30 GB 磁碟空間（yue2.cpp 較少），資料庫越大需要越多。
- Linux，或帶 WSL2 或 Docker Desktop 的 Windows。本專案是在 WSL2 上開發的；Windows 搭配
  Docker Desktop 需要一些設定，見下方。  另外，在 Windows 上，[安裝程式](#on-windows-without-docker)完全不需要這些。
- 顯示解析度至少 1920x1080，不過 Yeufonic 在更高解析度的螢幕上效果最好
- macOS 版本已在配備 M4 和 24 GB 記憶體的 Mac mini 上測試過，也在配備 M4 Pro 和 48 GB 的機型上測試過，後者的渲染速度約快一倍。

<a id="choosing-a-model-size"></a>
## 選擇模型大小

YuE2 在 ComfyUI 上有兩種大小（yue2.cpp 有它自己的，說明見
[docs/ENGINES.md](docs/ENGINES.md)）。一個安裝只有其中一種：**完整品質**（BF16，7.8 GB），這是
我們推薦的，或 **低記憶體**（INT8，4.0 GB），一個給顯示記憶體很少的顯示卡用的較小
副本。Windows 安裝程式會在它的 Setup 頁上詢問；用 Docker 時，`sh scripts/fetch-models.sh`
下載完整品質，`sh scripts/fetch-models.sh --int8` 下載低記憶體版；應用程式使用
`models/checkpoints` 中的那一個，選擇就只有這樣。兩個檔案都在時它使用完整品質，
`.env` 中的 `YUE2_CHECKPOINT=int8` 則會選另一個，所以 Docker 安裝可以兩個都保留並切換（用
`docker compose up -d` 重新啟動）。在 Windows 上，之後若要變更，再次執行安裝程式並做不同選擇
（你沒選的那個會保留，所以換回來不需要下載任何東西）。設定頁不會切換它，**關於** 會說明正在使用哪一個。

| | 完整品質（BF16） | 低記憶體（INT8） |
|---|---|---|
| 下載 | 7.8 GB | 4.0 GB |
| 渲染所增加的顯示記憶體 | 約 8 GB | 約 5 GB |
| LoRA 訓練 | 可以（推薦） | 可以（使用 INT8 模型） |
| 聲音 | 原始發布的模型 | 壓縮的副本；我們試聽時聽起來沒問題，無論有沒有製作潤飾解碼器 |

**可以預期什麼。**我們在一台電腦上為一首短歌計時：一張 RTX 4070 Ti SUPER（16 GB），PCIe 3.0 x16
連結，64 GB 記憶體，使用 Windows 安裝的引擎（CUDA 13.0）。為了看看較小的顯示卡
表現如何，顯示卡其餘的記憶體被保留起來，只讓下表的量可用。這些都是單次
執行，所以請把它們看作兩欄之間的比較，而不是你電腦上的數字。

| 引擎可用的顯示記憶體 | 完整品質：寫方案，然後渲染 | 低記憶體：寫方案，然後渲染 |
|---|---|---|
| 充足（約 13 GB） | 10 秒，然後 32 秒 | 10 秒，然後 27 秒 |
| 約 6 GB，執行 Windows 的 8 GB 顯示卡 | 10 秒，然後 32 秒 | 10 秒，然後 28 秒 |
| 約 5 GB，6 GB 顯示卡 | 182 秒，然後 305 秒 | 10 秒，然後 29 秒 |

- **8 GB 或以上的顯示卡**在這裡以全速執行完整品質模型。引擎會把
  放不下的部分移到系統記憶體，而記憶體充足的電腦做這件事的代價很小。記憶體較少或
  較慢的電腦，可能會更早變慢。
- **可用約 5 到 6 GB 時**，完整品質模型慢了十倍以上，低記憶體模型
  則沒有。這正是它的用途。
- **速度取決於模型周圍的軟體。**低記憶體模型需要為
  CUDA 13.0 建置的 PyTorch，Windows 安裝和 Docker 引擎都使用它。在為 CUDA 12.8 建置的引擎上
  （`TORCH_CUDA=cu128`，用於較舊的驅動程式），在同一張顯示卡上較早的一次測試中，它的渲染速度比完整品質慢約四倍，
  **關於** 會註明這一點。
- **LoRA**（純音樂 LoRA、製作潤飾解碼器和風格 LoRA）會套用在
  任一模型之上。風格 LoRA 和潤飾解碼器在低記憶體模型上執行無誤；
  我們還沒比較過它們聽起來如何。

我們的建議：若顯示卡空間足夠就用完整品質，若渲染太慢或
記憶體不足就試試低記憶體。

**較小的顯示卡。**對於 6 到 8 GB 的顯示卡，ComfyUI 有 **低顯存模式**：低記憶體模型搭配 ComfyUI 的
`--lowvram` 參數，佇列空了就卸載模型，並在 CPU 上分離分軌。在
Windows 安裝程式的 Setup 頁上選擇它，在 Linux 上用 `--low-vram`，Docker 則用 `sh scripts/fetch-models.sh --low-vram`
（`--no-low-vram` 會再把它拿掉）。再小的話，就用 yue2.cpp，它的 **Compact**（Q6）和 **Low-VRAM**（Q5）
大小是為 6 GB 和 4 GB 顯示卡設計的：它們容納的歌曲較短，對它們來說太長的方案會說明其中有多少
放得下。[docs/ENGINES.md](docs/ENGINES.md) 有詳細說明。

**可在 4 GB 顯示卡上執行。**使用 yue2.cpp 引擎及其 Low-VRAM 大小（Q5），Yeufonic 能在 4 GB 的 RTX 30 系列或更新的顯示卡上製作歌曲、翻唱和純音樂：歌曲最長約兩到三分鐘，不能訓練 LoRA，歌詞草稿和圖片則來自外部 LLM。我們是在一張較大的顯示卡上把可用記憶體限制在 3 GB 以下來測試的；真正的 4 GB 顯示卡預期會更慢。

**與 Mac 相比。**同樣的檢查（一首完整長度的歌、一首純音樂和一段 3 分鐘錄音的翻唱，使用
相同的輸入和種子）在那台電腦和一台配備 M4 Pro（20 核 GPU，48 GB）的 Mac mini 上進行，各用兩種引擎，以
即時倍數表示：大於 1 表示音樂的製作速度比播放還快。同樣是單次執行，所以請看作比較。

| | RTX 4070 Ti SUPER，ComfyUI | RTX 4070 Ti SUPER，yue2.cpp | M4 Pro，ComfyUI | M4 Pro，yue2.cpp |
|---|---|---|---|---|
| 一首歌 | 1.35x | 2.4x | 0.51x | 0.46x |
| 一首純音樂 | 0.86x | 1.0x | 0.43x | 0.53x |
| 一段翻唱 | 1.9x | 2.9x | 0.47x | 0.44x |

配備 24 GB 的基本款 M4 製作這首歌約為 0.2x。其餘的在 [yeufonic.com/macos](https://yeufonic.com/macos/)。

<a id="choosing-an-engine"></a>
## 選擇引擎

YuE2 在兩種引擎之一上執行，於安裝時選擇。**ComfyUI** 是預設，能做
本頁上的一切。**yue2.cpp** 是較小的原生引擎，適合記憶體較少的顯示卡：它能製作歌曲、
翻唱和純音樂，搭配附加元件還能在你的電腦上起草歌詞和畫版本圖片，但它
不能訓練 LoRA。[docs/ENGINES.md](docs/ENGINES.md) 有一張表，列出每種引擎
能做什麼、如何選擇，以及如何切換：在 Windows 安裝程式的 Setup 頁上，或用 Docker
（`sh scripts/fetch-models.sh --cpp`）。

<a id="quick-start"></a>
## 快速開始

```sh
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/fetch-models.sh          # about 19 GB, and creates the folders below
# sh scripts/fetch-models.sh --int8   # the smaller low-memory model instead: see Choosing a model size
# sh scripts/fetch-models.sh --cpp    # the yue2.cpp engine instead (5.4 GB): see Choosing an engine
# sh scripts/fetch-models.sh --low-vram   # a 6 to 8 GB card: see Choosing a model size (with --cpp, yue2.cpp's Q5)
# sh scripts/fetch-models.sh --pictures   # also FLUX.2 klein (8.3 GB), to draw take pictures here
# sh scripts/fetch-models.sh --fibo       # also FIBO 2.0 (15.6 GB, ComfyUI only, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --loras      # also 41 style LoRAs by their authors (4.2 GB, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --videos     # 另加音樂影片模型 LTX-2.5（40 GB，僅限 ComfyUI）
# sh scripts/fetch-models.sh --demos      # also the Starter Pack demo library (1.7 GB: takes, artwork, mastering, voice & LoRAs)
# sh scripts/fetch-models.sh --demos --reinstall   # the Starter Pack again: brings back demo takes deleted or in Trash
docker compose up -d --build
```

然後打開 <http://localhost:8090>。

使用 ComfyUI 時，引擎自己的 ComfyUI 頁面位於 <http://localhost:8189>（在 Windows 上是 <http://localhost:8188>），
只在這台電腦上，且不需登入。它和應用程式使用的是同一個引擎和 GPU：在那裡執行的工作
會在應用程式的佇列中顯示為來自外部，並擋住應用程式自己的工作，它的 History 則會顯示
應用程式送出的每個 graph。指南中有更多說明。使用 yue2.cpp 時，同一個位址是 yue2.cpp 自己的測試頁。

<a id="build-options"></a>
### 建置選項

這些需要重新建置，而不是改設定。

| 建置參數 | 預設 | 作用 |
|---|---|---|
| `WITH_TRAINER` | `1` | 在 **engine** 服務上。內建 LoRA 訓練器；`0` 則不包含它，語料庫也會隱藏。見上方「訓練 LoRA」 |
| `YUE2_TRAINER_REF` | 固定的 commit | 若包含訓練器，使用 ComfyUI-YuE2-Trainer 的哪個 commit |
| `COMFYUI_REF` | 固定的 commit | 引擎從 ComfyUI 的哪個 commit 建置。它落後了多少，見「參與貢獻」 |
| `TORCH_CUDA` | `cu130` | 在 **engine** 服務上：PyTorch 的 CUDA 版本。`cu130` 需要支援 CUDA 13.0 的驅動程式；`cu128` 可在較舊的驅動程式上執行，但低記憶體模型和 Gemma 會慢很多。從 `.env` 讀取（`TORCH_CUDA=cu128`），所以更新絕不會改變它 |
| `CUDA_ARCHITECTURES` | 所有近期顯示卡 | 僅在 yue2.cpp 的兩個伺服器於本機建置、而非下載現成版本時（`YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp`）：要為哪些 NVIDIA GPU 世代建置。腳本會在 `.env` 中把 `YUE2CPP_CUDA_ARCH` 設為這台電腦的顯示卡（RTX 40 為 `89`），建置速度比為所有顯示卡建置快得多 |
| `YUE2CPP_REF` | 固定的 commit | 在本機建置的 **engine-cpp** 映像檔上：要建置 yue2.cpp 的哪個 commit，並套用 `engine-cpp/patches` 中的修補 |

它們設定在 `compose.yml` 的 `build: args:` 下，或在命令列上傳入：

```sh
docker compose build --build-arg WITH_TRAINER=0 engine
```

下載腳本也會建立 `data/` 和 `engine-state/output/`。讓它來建立，而不要留給
Docker：Docker 為掛載建立的資料夾屬於 root，應用程式就無法在那裡寫入它的
資料庫。在 Linux 上，它也會把你的使用者和群組 id 寫入 `.env`，即 `APP_UID` 和
`APP_GID`，應用程式會以它們的身分執行，所以它寫入的東西屬於你。沒有它們時，它以
1000:1000 執行。若要手動設定，把你的 `id -u` 和 `id -g` 寫進 `.env`：

```sh
APP_UID=1000
APP_GID=1000
```

應用程式發布在連接埠 8090。若要用別的連接埠，在同一個 `.env` 中設定 `APP_PORT`，例如
`APP_PORT=8095`；引擎啟動時印出的位址會跟著改變。

在這些設定出現之前的安裝，會以 1000:1000 寫入檔案。設定好之後，把那些
檔案交給你的使用者和群組，然後執行 `docker compose up -d`：

```sh
sudo chown -R "$(id -u):$(id -g)" data engine-state/output
```

模型包括 YuE2（方案和渲染）、SheetSage2（轉錄）、Gemma 4 E4B（歌詞草稿）、
YuE2 純音樂 LoRA，以及 Realaudio 解碼器 LoRA 和 tokenizer head；加上 `--pictures` 時，
還有 FLUX.2 klein 4B 及其文字編碼器和 VAE；加上 `--fibo` 時，有 FIBO 2.0 及其 turbo 附加元件、
文字編碼器和 VAE（僅限 ComfyUI，CC BY-NC 4.0）；加上 `--loras` 時，有風格 LoRA。之後才下載的話，引擎會立即看到它們：
不需重新啟動。

只發布在 localhost 上，而且**沒有登入**：任何能連到這個連接埠的人都能使用
應用程式。若要從其他電腦連線，請把它放在會驗證身分的東西後面，並把你使用的
名稱或位址加到 compose.yml 的 `ALLOWED_HOSTS` 中，否則應用程式會拒絕請求。見
下方「其他執行方式」。

<a id="windows-with-docker-desktop"></a>
### 在 Windows 上使用 Docker Desktop

Docker Desktop 在與 WSL 本身相同的 WSL2 Linux 系統中執行容器，所以應用程式的執行
方式相同。周圍的設定需要注意：

1. **使用 WSL 2 引擎。**在 Docker Desktop 中，*Settings → General → Use the WSL 2 based engine*
   必須開啟。較舊的 Hyper-V 引擎無法使用 GPU。
2. **為你的發行版開啟 WSL 整合**，在 *Settings → Resources → WSL
   Integration* 中，然後打開新的終端機。沒有它，WSL 終端機中的 `docker` 就看不到
   Desktop 的 daemon。若 WSL 中也安裝了 Docker，`docker info --format
   '{{.OperatingSystem}}'` 會告訴你正在和哪一個溝通：Docker Desktop 會報出自己的名字，
   另一個則報出發行版的名稱。
3. **安裝目前的 NVIDIA 驅動程式**（Windows 版）。它包含 WSL 支援；Linux 內
   什麼都不用裝。用 `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` 檢查，
   它應該印出顯示卡，頂端顯示 `CUDA Version: 13.0` 或更高（若不是，見「系統需求」）。
4. **給 WSL 足夠的記憶體。**它的上限是電腦記憶體的一部分：渲染需要約
   14 GB，而 **LoRA 訓練需要 32 GB**（這樣引擎才能把 11.5 GB 的 YuE2 權重
   和訓練快取暫存在主機記憶體中，而不會被 Linux 核心以 OOM 終止容器）。建立
   `%UserProfile%\.wslconfig`，內容為：

   ```ini
   [wsl2]
   memory=32GB
   ```

   渲染至少設為 14 GB，LoRA 訓練則設為 32 GB（最多為你的記憶體減 2 GB），
   然後執行 `wsl --shutdown` 並重新啟動 Docker Desktop。
5. **在 WSL 內複製，不要在 C: 上。**打開 WSL 終端機（通常是 Store 中的 Ubuntu），
   在那裡執行快速開始。複製到 `C:\` 也能用，但 19 GB 的模型和資料庫
   就得跨過一座緩慢的橋進入 Linux，SQLite 的鎖定在跨越時也較不可靠。
6. **在那個 WSL 終端機中執行下載腳本**，或在 Git Bash 中。PowerShell 和命令提示字元
   無法執行 `sh`。

儲存庫強制使用 Unix 換行符號，所以在 Windows 上的複製仍能執行它的腳本。若
`sh scripts/fetch-models.sh` 仍然回報 `$'\r': command not found`，表示複製時使用了
覆蓋它的設定：請從 WSL 終端機重新複製。

<a id="updating"></a>
## 更新

```sh
git pull
docker compose up -d --build
```

在 Docker Desktop（Windows）上，請在你的 WSL 終端機中、Yeufonic 資料夾內執行。先確認
`docker info --format '{{.OperatingSystem}}'` 顯示 *Docker Desktop*。若它顯示的是你的 Linux 發行版，
表示 `docker` 正在和另一個引擎溝通，更新會在那裡重新建置。

資料庫會在第一次啟動時自動遷移。請閱讀發行說明，看看是否有需要手動
處理的事，例如 `compose.yml` 中的新設定。

若要變更引擎、模型大小或附加元件，執行 `sh scripts/fetch-models.sh` 並加上要變更的內容（它的 `--help` 會列出
選項），然後執行 `docker compose up -d --build`。Windows、原生 Linux 和 Mac：見
[安裝、更新、變更](#install-update-change)。

<a id="moving-from-yue2-studio"></a>
## 從 YuE2 Studio 搬移過來

Yeufonic 就是改名後的 YuE2 Studio，所以你的資料庫、設定、LoRA 和模型都會
原樣帶過來。

**在 Windows 上，**執行 Yeufonic 安裝程式。它會找到 YuE2 Studio 並就地更新，
保留在它自己的資料夾中，並把它的捷徑和應用程式清單項目換成 Yeufonic 的。除了
有變動的部分，不會重新下載任何東西。

**使用 Docker 時，**把 Yeufonic 複製到你的 YuE2 Studio 資料夾旁邊，再把你的東西搬過去：

```sh
cd YuE2gen-studio && docker compose down && cd ..
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/migrate-from-yue2studio.sh ../YuE2gen-studio
docker compose up
```

這個腳本會搬移 `data/`、`models/`、`engine-state/` 和你的 `compose.override.yml`。它會重用
引擎映像檔，而不是重新建置。Yeufonic 帶著你的資料庫啟動後，
YuE2 Studio 資料夾就可以刪除了。

<a id="using-it"></a>
## 使用方式

**[使用指南](app/static/guides/zh-TW.md)** 涵蓋應用程式所做的一切，依你想
做的事來組織：寫一首歌、翻唱錄音、純音樂、音色、風格
LoRA、分軌、資料庫，以及出問題時該怎麼辦。

它也在應用程式內，位於左上角的選單中，或在
<http://localhost:8090/guide>——那裡最有用，因為觸發詞和 LoRA
強度都是你在編輯器中工作時需要的東西。

它是怎麼建構的——兩個容器、應用程式如何驅動 ComfyUI、YuE2 在其中做什麼、
LLM 和 API，附有圖表——在 **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** 中。

<a id="settings"></a>
## 設定

按左上角的 **Yeufonic**。設定儲存在伺服器上，所以無論你用哪個瀏覽器都會跟著你，
重新建置後也會保留。

| 設定 | 作用 |
|---|---|
| 輸出音訊格式 | FLAC（預設）、WAV，或 320 kbps 的 MP3。分軌一開始使用的格式；當下也可以選擇別的。版本的 **儲存** 一開始會使用它上次儲存的格式 |
| 語言 | 應用程式文字的語言：瀏覽器的語言（預設，十五種中最接近的），或 English (US)、English (UK)、简体中文、繁體中文、日本語、한국어、Deutsch、Nederlands、Français、Italiano、Русский、Español (España)、Español (Latinoamérica)、Português (Brasil) 或 Português (Portugal) 之一。翻譯是機器翻譯的。你的標題、風格和歌詞保持你寫的原樣。指南在已翻譯的地方會跟著語言切換，同樣是機器翻譯。變更時頁面會重新載入 |
| 主題 | 錄音室（溫暖的深色，預設）、深色、淺色、跟隨電腦（深色或淺色，依系統而定）或高對比度 |
| 介面風格 | 錄音室石板（預設）：編輯器的三欄各有自己的顏色，語料庫和音色以卡片顯示，附篩選框、每個語料庫所含歌曲的長條，並標出每個音色的來源。經典保留較早的外觀。兩者都可搭配任何主題 |
| 標準化到 | 標準化後的版本有多響：−16、−14（預設）或 −11 LUFS |
| MCP 伺服器 | 預設關閉。開啟後可讓這台電腦上的 AI 代理使用 Yeufonic：見[從 AI 代理使用 Yeufonic](app/static/guides/zh-TW.md#%E5%BE%9E-ai-%E6%99%BA%E6%85%A7%E9%AB%94%E4%BD%BF%E7%94%A8-yeufonicmcp-using-yeufonic-from-an-ai-agent-mcp) |
| 分軌分離模型 | 一次執行一開始使用哪個模型 |
| 用 GPU 處理分軌和歌詞 | 預設開啟。若引擎有 Demucs 和 Whisper，分離人聲和聽寫歌詞會在引擎的 GPU 上、在渲染旁的佇列中執行；關閉時，或 LoRA 訓練期間，由 CPU 處理。使用 yue2.cpp 時一律由 CPU 處理 |
| 分軌儲存資料夾 | 分軌寫入的位置。它必須位於資料資料夾內 |
| 版本圖片 | 預設開啟，只要有東西能畫：安裝時選擇的 FLUX.2 klein，或服務商提供圖像模型的外部 LLM。**繪製者** 在兩者之間選擇（優先用這台電腦，因為不花錢），**描述者** 是根據版本的標題、風格和歌詞寫出圖像提示詞的那一方，搭配 **美術風格**，若你願意，還可加上 **你自己的提示詞** 來引導它（安裝了 Gemma 時預設用這台電腦上的 Gemma，否則用版本本身、不用 LLM；或用外部 LLM），**圖像模型** 則是由服務商的哪個模型來畫（若由它畫的話）。**僅在請求時** 不會自動畫，但仍可為任何版本畫一張；**無圖片** 用於沒有東西能畫的情況，並說明如何取得圖片 |
| 外部 LLM 和歌詞 | 在 GPU 上的本機 Gemma 和外部 OpenAI 相容 API 之間選擇，用於起草歌詞、分析語料庫和音訊轉錄。可避免佔用 GPU 顯存。若可行，建議使用未啟用計費的 API（例如 Google Gemini 的免費方案），以避免使用費用 |
| 儲存 | 打開儲存視窗（見下方）。它還包含三項設定：**訓練檢查點**，預設保留，或在訓練結束時刪除；**語料庫歌曲的工作副本**，預設在歌曲分析結束時移除；以及 **訓練集**，預設保留，或在訓練結束時移除 |

設定表單是根據伺服器上的規格產生的，所以新增設定只需要
修改伺服器端。

<a id="storage"></a>
### 儲存

語料庫佔用很多空間，其中有些不會再用到。**設定 → 儲存** 會顯示空間
用在哪裡（版本、語料庫、錄音、分軌、音色、LoRA、模型、引擎的資料夾），以及每個語料庫
包含什麼。在那上方，它會列出可以 **釋放** 的內容：Yeufonic 在過程中產生、之後還能再
產生的檔案。每一項都會說明它是什麼、移除它的代價，在你勾選並
確認之前什麼都不會移除。它能列出的有：

- **分析歌曲時產生的工作副本。**給引擎讀取的副本（去除標籤的歌曲、
  給轉錄器用的填充副本、用於風格的短片段）。移除它們沒有任何代價；
  歌曲再次分析時會重新產生。
- **已上傳到引擎的副本**，以及引擎中已完成訓練集的副本。同樣
  不會有任何感覺。
- **語料庫的訓練集。**它的歌曲重新寫成無損 FLAC，比原檔更大。
  用它訓練出的 LoRA 不受影響，仍留在風格 LoRA 清單中；只有再次訓練那個語料庫
  才需要訓練集，所以你要先按 **匯出** 把它重新寫出來，這需要幾分鐘。
- **語料庫的訓練檢查點。**一次訓練在過程中儲存的各個階段。每個都是
  風格 LoRA 清單中的一項，可以為新版本選用。移除後，這些項目會從清單中消失，
  再也無法選擇；完成的 LoRA 會保留並繼續運作。
- **存成 WAV 的分離人聲。**現在分析的歌曲會把分離出的人聲存成 FLAC，同樣的
  音訊只佔約一半空間。**轉換為 FLAC** 按鈕會對你已有的 WAV 做同樣的事：它
  逐一轉換，檢查 FLAC 解碼後與原音訊完全相同，然後才移除 WAV
  （未通過檢查的會保持原樣）。它在背景執行，可以停止。
- <strong>音樂影片的工作檔案。</strong>每個鏡頭都保留在已完成的影片旁邊，以便單獨重做。影片本身在下方有自己的列表<strong>音樂影片</strong>：所有版本的所有影片及其大小，可以一次移除多個，或只移除它們的鏡頭。完成的影片只有在你移除時才會消失。
- **音色學習用的素材。**每首歌分離出的人聲，以及錄製的音色訓練時用的片段，保留下來
  供你在它的頁面上試聽。音色本身不需要它們；它自己的錄音不會被動到。

你的版本、你的歌曲、你的錄音、完成的 LoRA 和模型永遠不會列入移除清單。正在訓練、匯出或分析的語料庫會顯示出來，但在完成前
無法動它。這個視窗也讓你選擇要 **自動** 整理什麼：工作
副本會在每首歌分析結束時移除（預設開啟，因為不會再有東西讀取它們），你也可以
讓訓練集在訓練結束時移除、檢查點在訓練結束時刪除，以及音色
學習用的素材在訓練完成後移除（預設全部關閉）。使用資料庫錄音的音色會指向那段錄音，
而不是保存一份副本。

Docker 把它自己的映像檔和建置快取保存在專案之外，所以儲存視窗不涵蓋它們；
`docker system df` 會顯示它們佔用多少空間。

<a id="things-worth-knowing-about-yue2"></a>
## 關於 YuE2 值得知道的事

- **兩個節點都必須設為 `full` 模式，才能保留和弦進行。**SheetSage2 的 `melody` 模式
  會去除和弦符號，YuE2 就會自己發明和聲。只有當你
  想讓伴奏自由跟隨新風格時，`melody` 才比較好。
- **歌詞框中的方括號標籤會引導模型，而不會被唱出來。**`[Genre: ...]` 和
  `[Chorus: bigger]` 會進入條件輸入。實測：加上 `[Genre: Indie Folk, Chamber
  Pop]` 讓一個方案從 E 小調變成降 E 並改變了和弦，而旋律並沒有為標籤的音節
  多出任何音符。
- **改一個詞就會改變旋律。**規劃器在寫下任何音符前會讀完所有歌詞，
  所以同一個種子只有在歌詞相同時才會給出相同的方案。若要保留旋律，請用新歌詞演唱它的樂譜，
  而不是寫一個新方案。
- **時長是上限，不是目標。**`max_duration` 會截斷；它從不拉長。實際
  長度來自樂譜：小節數 x 每小節拍數 x 60 / 速度，在六個版本中預測完成渲染的長度
  誤差約在 5% 以內。應用程式會在樂譜下方顯示這個估計值。
- **樂譜生成器很樂意整首歌都循環四個小節。**用 *和聲* 處理和弦，
  用 *方案多樣性* 處理旋律和結構，或手動修正和聲。
- **方案多樣性主要是重複懲罰。**它會壓制每個最近用過的 token，
  和弦和旋律音符都一樣。溫度在 0.55 到 1.0 之間影響不大。只針對
  方案測量（每一級 8 個，兩首虛構的歌）：
  - **從平靜到大膽：**和弦詞彙增加約三倍，而旋律保持在兩個
    八度以內。
  - **懲罰為 1.08 時**，旋律跨越多達五個八度，並在段落之間跳換音區，因此*古怪*和*狂野*
    都使用較低的值。
  - **一道約束讓較自由的檔位仍然可以演唱**（使用 ComfyUI 時）：規劃器會較少在歌曲中途更換拍號，較少寫出超過兩個八度
    或音區很低的人聲，以及重升、重降記號。
  - **太多會破壞樂譜：**聲部標頭也是 token。較早的 *狂野*（溫度
    1.25，懲罰 1.18）讓 6 個測試方案全部損壞。

  確實產生無法讀取的方案時（沒有人聲聲部、一行跨越好幾個八度、
  拍號不斷變化、整首歌沒有唱的部分，或方案一直延續好幾分鐘），會用新種子再寫一次。若仍然失敗，就會標記為
  失敗並附上原因，而不是被儲存和渲染。
- **模型有它們自己的授權**，與本程式碼分開。見下方「授權」。

<a id="layout"></a>
## 專案結構

```
compose.yml            engine + app, the one machine setup
compose.cpp.yml        yue2.cpp in place of ComfyUI, with Gemma and pictures beside it
compose.cpp-build.yml  yue2.cpp's servers built here rather than downloaded
compose.override.yml.example
                       your own settings and music mounts: copy it to
                       compose.override.yml, which is git-ignored
engine/Dockerfile      ComfyUI pinned to the commit this was built against, and the
                       WITH_TRAINER build arg, on, that builds the trainer in
engine/custom_nodes/   yue2_harmony, the node behind the Harmony slider
engine-cpp/            yue2.cpp's server, pinned, with our patches
engine-pictures/       stable-diffusion.cpp's server, for take pictures beside yue2.cpp
Dockerfile             the app: FastAPI, one static page, demucs
app/                   the application
  main.py              the HTTP API
  jobs.py              the GPU and stem job lanes: submit, wait, cancel, collect
  lyrics.py            the lyric prompt, and tidying what the model writes
  engine.py            the ComfyUI client, progress relay, template validation
  engine_cpp.py        the yue2.cpp client: reads the same graphs, answers as ComfyUI would
  db.py                SQLite: connection per thread, numbered migrations, settings
  library.py           the data folder: names, take.json, durations, waveform peaks
  stems.py             demucs
  config.py            settings read from the environment
  templates/           API-format graphs: transcribe, song_plan, render
  static/              the page. No build step
tests/                 pytest: the API, the job lanes against a fake engine, migrations
browser-tests/         the page in Chromium against a stand-in engine (Playwright)
scripts/fetch-models.sh
scripts/check-upstream.sh   how far ComfyUI, the trainer and the model repositories have moved,
                            and whether every download address still answers as pinned
models/                bind mounted into the engine (git ignored)
data/                  your library: sources, takes, stems, SQLite (git ignored)
engine-state/          ComfyUI's input, output and user folders (git ignored)
tools/ui-harness.mjs   drives the real app.js against a running instance, with a stub DOM
tools/git-hooks/       the pre-push hook that keeps top-level PDFs off GitHub
requirements-dev.txt   the app's packages plus pytest
eslint.config.mjs      lint rules for app.js
```

<a id="where-files-live"></a>
## 檔案存放位置

資料資料夾依內容為東西命名，所以不用資料庫也看得懂。

```
data/
  yue2.sqlite                                    everything the app knows
  sources/f72ac22518a9ea05-modern-girl.wav       your upload, hash first, then its name
  sources/f72ac22518a9ea05-modern-girl.vocals.flac  its vocal, kept once lyrics are extracted
  takes/modern-girl-take1-329e420d5990/
    modern-girl-take1.flac                       the rendered audio
    modern-girl-take1.peaks.json                 the waveform the player draws, cached
    take.json                                    title, style, lyrics, seed, score, date
  stems/hippie-doodling2-3f35c4d3c286/
    vocals.wav  drums.wav  bass.wav  other.wav
  models/torch/                                  demucs weights, downloaded on first use
  tmp/                                           work in progress, emptied on every start
```

資料夾名稱以版本的 id 結尾，讓兩個同名的版本分開。
`take.json` 保存卡片上顯示的種子和日期，所以從資料庫複製出去的資料夾
仍能說明它的來源。

<a id="backups"></a>
## 備份

所有重要的東西都在 `data/` 下：上傳的來源、渲染的版本、分軌
和資料庫。複製那個資料夾，你就有了整個資料庫。樂譜和設定存在
資料庫中，所以可以從中重現一個版本。

`data/tmp/` 和 `data/models/` 可以略過：一個在啟動時清空，另一個會重新
下載。`*.peaks.json` 檔案也可以，播放版本時會重建；錄音旁的
`*.vocals.flac` 也可以，下次提取歌詞時會重新分離。請在應用程式停止時
複製資料庫，或使用 `sqlite3 data/yue2.sqlite ".backup backup.sqlite"`，這樣副本
才會一致。

<a id="other-ways-to-run-it"></a>
## 其他執行方式

應用程式和引擎是透過 HTTP 和 WebSocket 溝通的獨立服務，所以它們不必
放在同一台電腦上。唯一重要的設定是 `ENGINE_URL`（yue2.cpp 則加上 `ENGINE_KIND=yue2cpp`）。

- **一台電腦**（本文件）：最簡單，也是快速開始的做法。
- **應用程式在 NAS 上，引擎在 GPU 主機上**：讓資料庫和介面一直在線，即使
  渲染的電腦進入睡眠。應用程式使用 `compose.split.yml`。在 GPU 主機上，把
  引擎的連接埠發布到區域網路上，而不是 127.0.0.1，並把 `ENGINE_URL` 設為它。把
  `ALLOWED_HOSTS` 設為你連到 NAS 時用的名稱。
- **Windows 上的 Docker Desktop**：可行，需要上方「在 Windows 上使用 Docker Desktop」中的設定。
  它會把連接埠發布到 Windows 主機上，所以在
  `ALLOWED_HOSTS` 列出其他裝置後，它們就能連到介面。
- **原生 Linux，不用容器**：`.run` 安裝程式（見[安裝、更新、變更](#install-update-change)）。
  或從一份 checkout 手動執行：
  安裝帶 YuE2 節點的 ComfyUI，或用 `engine-cpp/patches` 中的修補建置 yue2.cpp 的伺服器
  並設定 `ENGINE_KIND=yue2cpp`，然後把 `ENGINE_URL` 指向它。安裝
  `requirements.txt`、ffmpeg 和 demucs，然後從儲存庫用
  `DATA_DIR=./data VERSION_FILE=./VERSION uvicorn app.main:app --port 8090` 執行應用程式。沒有這兩個
  變數時，應用程式會去找 `/data`，並把它的版本顯示為未知。

無論你選哪種，應用程式每兩秒檢查一次引擎，沒有引擎也能啟動。缺少
節點或模型會顯示在標題列中，而不是讓渲染失敗。

<a id="environment-variables"></a>
## 環境變數

不在應用程式設定面板中的設定。使用 Docker 時，把它們加到 `compose.override.yml` 中 **app**
服務的 `environment:` 下（更新永遠不會覆蓋這個檔案），然後重新啟動。
最簡單的起點是範例檔，它包含下方所有設定（已註解掉），每項附一行說明，
還有掛載你的音樂的範例：

```sh
cp compose.override.yml.example compose.override.yml
```

然後取消註解你需要的部分。單獨一項設定看起來像這樣：

```yaml
services:
  app:
    environment:
      TRAIN_MIN_STEPS: "600"
```

這些值只在啟動時讀取一次。

**在 Windows 上，不用 Docker 時，**它們是一般的 Windows 環境變數：

1. 結束 Yeufonic：在時鐘旁的圖示上按右鍵，選擇 **Quit**。關閉視窗它仍會繼續執行。
2. 打開「開始」，輸入 *環境變數*，選擇 **編輯您帳戶的環境變數**。
3. 在 *使用者變數* 下按 **新增**。輸入名稱，例如 `TRAIN_MIN_STEPS`，以及
   值，例如 `600`，然後按兩次 **確定**。
4. 從開始功能表或桌面再次啟動 Yeufonic。

或在 PowerShell 中執行 `setx TRAIN_MIN_STEPS 600`，然後啟動 Yeufonic。要恢復預設，
刪除這個變數即可。Windows 安裝會自行設定資料庫資料夾、可用來建立語料庫的
資料夾和連接埠：請改在它的 `settings.ini` 中修改這些（見
[在 Windows 上，不用 Docker](#on-windows-without-docker)）。`ENGINE_URL`、`ENGINE_OUTPUT_DIR` 和
`TRAINING_ENABLED` 在那裡是固定的。

<a id="the-app"></a>
### 應用程式

| 變數 | 預設 | 作用 |
|---|---|---|
| `IMPORT_ROOTS` | `/import` | 可用來建立語料庫的資料夾，以逗號分隔，為容器內的路徑。每個都需要一個唯讀的 volume 掛載；`compose.override.yml.example` 中有範例。`./data/corpus` 一律提供 |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,::1` | 可以用來連到頁面的主機名稱。發布連接埠時，加上區域網路名稱或位址；`*` 會關閉這項檢查 |
| `ENGINE_URL` | `http://127.0.0.1:8188` | 引擎回應的位址。引擎在另一台電腦上執行時請修改 |
| `ENGINE_KIND` | `comfyui` | 是哪種引擎：`comfyui`，或 `yue2cpp` 代表 yue2.cpp 的伺服器（`compose.cpp.yml` 會設定它）。見「選擇引擎」 |
| `PICTURES_URL` | 未設定 | 使用 yue2.cpp 時，stable-diffusion.cpp 伺服器回應的位址（`compose.cpp.yml` 會設定它）。未設定時，不在這台電腦上畫圖 |
| `GEMMA_URL`, `GEMMA_MODEL` | 未設定，`gemma4:e4b-it-qat` | 使用 yue2.cpp 時，提供 Gemma 的 Ollama 回應的位址，以及使用哪個模型（`compose.cpp.yml` 會設定位址）。未設定時，Gemma 的功能關閉 |
| `ENGINE_OUTPUT_DIR` | 未設定 | 引擎的輸出資料夾，掛載到應用程式中。應用程式拿到副本後，渲染結果就會從那裡移除 |
| `MAX_UPLOAD_MB` | `2048` | 可上傳的最大錄音，以 MB 為單位。引擎有自己的上限，即 engine 服務上的 `ENGINE_MAX_UPLOAD_MB`，設為相同數字：兩者要一起調高 |
| `STEMS_ON_GPU` | `1` | `0` 讓分軌、人聲分離和歌詞聽寫留在 CPU 上，不論設定怎麼寫 |
| `STEMS_THREADS` | CPU 的一半 | 在 CPU 上分離時使用的 torch 執行緒數 |
| `STEMS_JOBS` | 4，或 CPU 的四分之一 | 同時處理的 demucs 片段數。一個約用 1.8 GB、2.5 倍即時速度，四個用 3.7 GB、3.6 倍。分離部署的 2 GB 上限需要把它設為 1，或提高上限 |
| `WEAK_RENDER_DB` | `-24` | 平均音量（dB），低於此值的版本會標記為 *渲染偏弱* |
| `DEFAULT_CAP` | `360` | 新版本一開始的時長上限，以秒為單位（10 到 900），直到在設定中修改 **新版本的時長上限** 為止。有方案的版本，其上限仍會提高以容納較長的方案 |
| `PEAK_GUARD` | `1` | 引擎有峰值保護時，峰值會削波的渲染會在儲存前於峰值周圍調低音量。`0` 則不使用 |
| `PEAK_CEILING_DB` | `-0.5` | 開啟保護時峰值可達的最高值，以低於滿刻度的 dB 表示 |
| `YUE2_CHECKPOINT` | 未設定 | 應用程式向引擎要求哪個 YuE2 模型：`bf16`、`int8` 或檔名。未設定時，若已安裝完整品質模型就用它，否則用低記憶體模型。寫在 `.env`（`YUE2_CHECKPOINT=int8`）或 `compose.override.yml` 中。見「選擇模型大小」 |
| `UNLOAD_WHEN_IDLE` | `auto` | 當沒有更多 GPU 工作等待時，是否要求引擎卸載它的模型。`auto` 會在任何 GPU 上於版本的圖片畫完後執行（除非下一個也是圖片），這樣 FLUX.2 klein 就不會在歌曲、應用程式的分軌和其他程式底下佔著顯示記憶體；在 GPU 與電腦共用記憶體的 Mac 上，則在 GPU 的工作做完時執行。`1` 表示工作做完時一律卸載，`0` 表示從不，即使畫完圖片後也不。下一個工作會重新載入它的模型。寫在 `.env` 中（`UNLOAD_WHEN_IDLE=1`） |
| `VOICE_URL` | `compose.yml` 中為 `http://voice:8190` | 音色服務回應的位址，用於錄製的音色。它只在 `.env` 中有 `COMPOSE_PROFILES=voice` 時執行；它沒有回應時，應用程式會隱藏錄製的音色。見「錄製的音色」 |
| `VOICE_WARM` | `1`（音色服務自己的設定） | 音色服務在自己的處理程序中分離並演唱版本的人聲，該程序在版本之間保持載入。`0` 則像 0.0.73 之前那樣，每次以獨立的腳本執行：較慢，且版本之間音色服務不會有任何東西留在記憶體中 |
| `VOICE_KEEP_PARTS` | `1` | 把用音色演唱的版本混音時的兩半保留下來，即用音色唱的人聲和其下的伴奏，放在版本音訊旁的 `voice` 資料夾中（`vocal.flac`、`backing.flac`；24 位元，兩者合起來就是完成的版本），讓母帶機架的人聲匯流排可以即時調整人聲與平衡音量。設為 `0` 可在混音後捨棄它們，或在設定 → 儲存中回收現有資料夾 |
| `TRAINING_ENABLED` | `1` | 語料庫和 LoRA 訓練；`0` 會把它們從應用程式中移除。訓練也需要引擎上開啟 `WITH_TRAINER`。見「訓練 LoRA」 |
| `DATA_DIR` | `/data` | 資料庫。只有在不用容器執行時才需要 |

<a id="training"></a>
### 訓練

一次訓練要多長，以及能學到多少。一 **步** 用兩首歌訓練；一 **輪** 表示
語料庫中的每首歌都看過一次。訓練越久越貼近語料庫，超過某個程度後
就會複製語料庫本身而不是它的風格。檢查點會保留下來，所以訓練過頭的一次訓練
可以用 **檢查點** 回聽較早的步數。

| 變數 | 預設 | 作用 |
|---|---|---|
| `TRAIN_MIN_STEPS` | `500` | 一次訓練最少的步數。小型語料庫需要這個下限：14 首歌跑十輪只有 150 步 |
| `TRAIN_PASSES` | `10` | 每首歌的輪數。大到步數超過下限的語料庫會用這個：60 首歌得到 600 步 |
| `TRAIN_STEPS` | 未設定 | 每次訓練固定的步數，取代上面兩項 |
| `TRAIN_CHECKPOINT_EVERY` | `50` | 一次訓練儲存檢查點的間隔步數 |
| `TRAIN_MAX_MINUTES` | `auto` | 每首歌從開頭起訓練多少分鐘。`auto` 會在匯出語料庫和開始訓練時根據顯示卡的可用記憶體計算，且絕不低於 3.5、不高於 6，也不超過最長的歌：16 GB 顯示卡約為 5.5。為訓練準備一首歌時會把整首歌放在 GPU 上，所以若記憶體不足，請設定較小的數字（例如 `3.5`）。記錄視窗會顯示所選的值 |
| `TRAIN_MAX_TOKENS` | `auto` | 規劃器的上下文長度：它把每首歌當成一個序列完整學習，並略過任何太長的歌。`auto` 依截斷後最長的歌設定大小（至少 8192，最多 16384）；數字則固定它。它本身代價不大：時間和記憶體取決於歌曲的實際長度 |
| `TRAIN_RANK_PLANNER` | `64` | 規劃器這一半（決定旋律和結構）能容納多少。越高能捕捉越多，檔案也越大，更容易過擬合 |
| `TRAIN_RANK_DECODER` | `32` | 音色那一半的同一設定 |
| `TRAIN_DECODER_STEPS` | `1000` | 音色那一半的步數，不論語料庫大小 |

<a id="troubleshooting"></a>
## 疑難排解

| 症狀 | 原因 | 解決方法 |
|---|---|---|
| 標題列顯示 *引擎離線* | 引擎容器沒有執行 | `docker compose up -d engine`，然後查看 `docker compose logs engine`（使用 yue2.cpp 時服務名稱是 `engine-cpp`） |
| 標題列顯示 *引擎無法啟動：驅動過舊* | NVIDIA 驅動程式不支援引擎建置所用的 CUDA 13.0 | 更新驅動程式，或在 `.env` 中加入 `TORCH_CUDA=cu128` 並執行 `docker compose up -d --build` |
| 標題列指出缺少某個節點 | ComfyUI 更新後某個節點改了名（僅限 ComfyUI） | 對照 `/object_info` 檢查 `app/templates/*.json` |
| torchaudio 無法載入它的擴充 | torch、torchvision 和 torchaudio 版本不一致 | 它們在兩個 Dockerfile 中被一起固定；請保持這樣 |
| `docker compose build` 卡住且沒有輸出 | 缺少 buildx 外掛 | 為你的 Docker 安裝 `docker-buildx` |
| 引擎在執行但看不到 GPU | 容器無法存取 GPU | `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` 應該會印出顯示卡 |
| 工作失敗，顯示 *the GPU ran out of memory* | 有其他程式在使用 GPU、顯示卡太小，或歌曲太長 | 關閉其他 GPU 工作、降低時長上限，訓練時則略過最長的歌；見「系統需求」 |
| 工作失敗，顯示 *the engine stopped during this job* | 引擎當掉並重新啟動了 | `docker compose logs engine` 會說明原因 |
| 純音樂中的 **寫樂譜方案** 是灰色的 | LoRA 不在 `models/loras` 中 | `sh scripts/fetch-models.sh`，然後 `docker compose restart engine`（yue2.cpp 不需重新啟動就能看到） |
| **寫歌詞** 是灰色的 | Gemma 不在 `models/text_encoders` 中；使用 yue2.cpp 時，它的 Gemma 附加元件沒有設定 | `sh scripts/fetch-models.sh`，然後 `docker compose restart engine`；使用 yue2.cpp 時，`sh scripts/fetch-models.sh --cpp --gemma`，然後 `docker compose up -d` |
| **語料庫** 只列出 LoRA，沒有新建語料庫或訓練 | `TRAINING_ENABLED` 是 `0`，或引擎以 `WITH_TRAINER=0` 建置，或引擎是不能訓練的 yue2.cpp：這時語料庫會列出已安裝的風格 LoRA，可匯入、瀏覽、下載或刪除 | 把兩者都設回 `1`，若是第二種情況就重新建置引擎；見上方「訓練 LoRA」。若要訓練，請切換到 ComfyUI |
| 標題列顯示缺少 checkpoint | `models/checkpoints` 中既沒有 `yue2_3b_bf16.safetensors` 也沒有 `yue2_3b_int8_convrot.safetensors`（ComfyUI；沒有模型的 yue2.cpp 不會啟動，它的記錄會說明） | `sh scripts/fetch-models.sh`（使用 yue2.cpp 時加 `--cpp`），然後 `docker compose restart engine` |
| **渲染此樂譜** 和 **寫新方案** 是灰色的 | 編輯器中沒有任何版本的樂譜 | 在資料庫中某個版本上按 **樂譜**，或寫一個方案 |
| 應用程式重新啟動，它的記錄說無法打開資料庫 | `data/` 屬於 root，因為是 Docker 建立的 | `sudo chown -R "$(id -u):$(id -g)" data engine-state/output`，並在 `.env` 中把你的 id 設為 `APP_UID` 和 `APP_GID` |
| 頁面顯示 *This host name is not allowed* | 你用了不在 `ALLOWED_HOSTS` 中的名稱連線 | 把那個名稱或位址加到 compose.yml 的 `ALLOWED_HOSTS` 中 |
| 和聲滑桿是灰色的 | 引擎映像檔比應用程式舊，沒有 `yue2_harmony` 節點（使用 yue2.cpp 時，沒有和聲修補） | `docker compose up -d --build` |
| 安裝程式停止並顯示 *Cannot reach https://pypi.org* | Python 的套件網站被封鎖，或從你的網路連線非常慢 | 按 **Retry**；若一直失敗，在執行安裝程式前把環境變數 `PIP_INDEX_URL` 設為 PyPI 的鏡像站（在 Windows 上於 *編輯系統環境變數* 中設定），原生安裝程式就會從那裡下載 Python 套件 |
| 中文、日文或韓文顯示成空白方框 | 瀏覽器沒有這些文字的字型：在 Linux 桌面上很常見 | 安裝 Noto CJK 字型（Debian 和 Ubuntu 上是 `fonts-noto-cjk`，Fedora 上是 `google-noto-sans-cjk-fonts`），然後重新載入頁面 |

<a id="contributing"></a>
## 參與貢獻

想修改程式碼，而不只是執行它？[CONTRIBUTING.md](CONTRIBUTING.md) 說明了
分支和測試實例的工作流程、要執行的檢查、引擎的版本固定，以及如何
發布版本。

<a id="credits"></a>
## 致謝

- YuE2 由 HKUST M-A-P 開發。權重採用 CC BY-NC 4.0。
- SheetSage2 和 MERT2 由同一團隊開發，用於轉錄。
- [YuE2 純音樂 LoRA](https://huggingface.co/Mothersuperior/YuE2-instrumental-cot-full-loras)、realaudio
  LoRA 和 tokenizer head，以及訓練正則化套件，由 Mothersuperior 製作。CC BY-NC 4.0。安裝程式從
  一份未經修改的副本 [pshields/yue2-mothersuperior-copies](https://huggingface.co/pshields/yue2-mothersuperior-copies) 下載它們，
  並以作者的儲存庫作為備援。
- Google 的 [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4)，用於歌詞草稿（使用 yue2.cpp 時，來自
  [Ollama 的模型庫](https://ollama.com/library/gemma4)）。Apache 2.0。
- Black Forest Labs 的 [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8)，以
  Qwen3 4B 作為文字編碼器，在選用時用於版本圖片。Apache 2.0。
- Lightricks 的 [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5)，用於音樂影片，由你自行加入。LTX-2.x Community License。
- 安裝時提供的風格 LoRA，由 becausereasons、storagejuju、atomtanstudio 和 ntc-ai 製作，原樣收集
  在 [pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras) 中，其 README 列出了每位作者。
  CC BY-NC 4.0。
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) 作為引擎。GPL-3.0。
- ServeurpersoCom 的 [yue2.cpp](https://github.com/ServeurpersoCom/yue2.cpp) 作為另一個引擎，附我們的修補。
  MIT。它的 [YuE2 GGUF 模型](https://huggingface.co/Serveurperso/YuE2-GGUF) 由 Serveurperso 製作，CC BY-NC 4.0，優先從
  一份未經修改的副本 [pshields/yue2-gguf-copies](https://huggingface.co/pshields/yue2-gguf-copies) 下載。
- [Ollama](https://github.com/ollama/ollama)，用來在 yue2.cpp 旁執行 Gemma。MIT。
- leejet 的 [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp)，用來在 yue2.cpp 旁
  畫版本圖片，以 Unsloth 的 [Qwen3 4B GGUF](https://huggingface.co/unsloth/Qwen3-4B-GGUF) 作為文字編碼器。
  MIT；編碼器為 Apache 2.0。
- Meta 的 [Demucs](https://github.com/facebookresearch/demucs)，用於分軌。MIT。
- [Applio](https://github.com/IAHispano/Applio)（以及 RVC 架構、Spin-v2/ContentVec/HuBERT 內容編碼器、RMVPE 音高追蹤器與 HiFi-GAN/RefineGAN 預訓練權重），用於錄製音色的訓練與轉換，原封不動鏡像於 [pshields/yeufonic-voice-models](https://huggingface.co/pshields/yeufonic-voice-models)。MIT。
- KitsuneX07 的 [pymss](https://github.com/KitsuneX07/pymss)，隨 RVC 一起提供，以及 viperx 製作的 BS-Roformer 人聲模型
  和 aufr33/viperx 製作的 Mel-Band RoFormer Karaoke 模型，用來進行人聲分離與卡拉 OK 分軌。MIT。
- Meta AI 的 [MMS-FA](https://github.com/facebookresearch/fairseq/tree/main/examples/mms)（CC BY-NC 4.0），搭配
  Ulf Hermjakob / USC ISI 的 [uroman](https://github.com/isi-nlp/uroman)（Apache 2.0），用於多語言波形歌詞對齊。
- [Discogs-EffNet](https://essentia.upf.edu/models.html) 及其分類器，來自 Universitat Pompeu Fabra 的 Music Technology Group，用於聽出錄音的風格。CC BY-NC-SA 4.0。
- Paul Rosen 和 Gregory Dyke 的 [abcjs](https://github.com/paulrosen/abcjs)，用於五線譜。
  MIT，內建於 `app/static/` 中，因此可離線使用。

<a id="license--copyright"></a>
## 授權與版權

Copyright (c) 2026 Paul Shields. 保留所有權利。

本儲存庫中的程式碼依 [Yeufonic Software License Agreement](LICENSE.md) 授權免費供個人、非商業用途使用。商業授權請聯絡 yeufonic@paulshields.com。

本軟體所執行的 AI 模型不屬於本儲存庫；它們直接從各自的製作者處下載，並受其各自的授權和使用條款約束（摘要見 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)）。你有責任查閱上游模型的條款，並確保對它們的使用，以及對生成音訊的任何散布或營利，都符合這些授權。
