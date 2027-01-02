<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>带可编辑乐谱的完整歌曲，由 YuE2 在你自己的 GPU 上生成。</b></p>

<p align="center">
  <img src="docs/readme/chips-zh-CN.svg" alt="从提示词写歌 · 翻唱你的录音 · 纯音乐 · 风格 LoRA：自己训练或导入 · 嗓音：自己训练或导入 · 分轨与母带"><br>
  <img src="docs/readme/chip-engines-zh-CN.svg" alt="两种引擎：ComfyUI 或 yue2.cpp"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-zh-CN.svg" alt="yeufonic.com 上的示例"></a><br>
  <a href="app/static/guides/zh-CN.md#jam-jam"><img src="docs/readme/chip-jam-zh-CN.svg" alt="Jam：在一首歌上尝试不同风格或嗓音，并即时切换"></a><a href="app/static/guides/zh-CN.md#%E4%BA%BA%E5%A3%B0%E5%92%8C%E5%A3%B0-vocal-harmony"><img src="docs/readme/chip-harmony-zh-CN.svg" alt="和声：为任何有人声的版本添加最多 6 层叠加和声"></a><br>
  <a href="app/static/guides/zh-CN.md#%E5%8D%A1%E6%8B%89-ok-%E4%BC%B4%E5%A5%8F%E5%AE%9E%E9%AA%8C%E6%80%A7-karaoke-backing-tracks-experimental"><img src="docs/readme/chip-karaoke-zh-CN.svg" alt="卡拉 OK：去掉主唱，跟着屏幕上的歌词一起唱"></a><a href="https://yeufonic.com/videos/"><img src="docs/readme/chip-video-zh-CN.svg" alt="音乐视频：歌手演唱你的歌曲，用场景讲述一个故事"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#quick-start"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=%E7%89%88%E6%9C%AC&labelColor=17121f&color=7b5cff" alt="版本"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=%E4%B8%8B%E8%BD%BD&labelColor=17121f&color=b04dff" alt="下载"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=%E6%98%9F%E6%A0%87&labelColor=17121f&color=d94dc4" alt="星标"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=%E6%9C%80%E8%BF%91%E6%8F%90%E4%BA%A4&labelColor=17121f&color=ff4d94" alt="最近提交"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/%E8%AE%B8%E5%8F%AF-%E4%B8%AA%E4%BA%BA%E9%9D%9E%E5%95%86%E4%B8%9A-fb923c?style=flat-square&labelColor=17121f" alt="许可: 个人非商业"></a>
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pt.md">Português</a> · <a href="README.ru.md">Русский</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <b>简体中文</b> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ar.md">العربية</a></p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">
    <img src="docs/readme/video-tour.jpg" alt="在 YouTube 上观看 4 分钟的 Yeufonic 功能导览" width="840">
  </a>
  <br>
  <sub><a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">在 YouTube 上观看 4 分钟的功能导览（1440p）</a>——视频中的所有音乐都是在 Yeufonic 中本地生成的。</sub>
</p>

<p align="center">⭐ <b>喜欢 Yeufonic 吗？</b><a href="https://github.com/yeufonic/yeufonic">在 GitHub 上给它加个星标</a>，帮助更多人发现它。</p>

---

> 本页是[英文 README](README.md) 的机器翻译。指南在应用内有简体中文版（菜单 → 指南），也可以在这里阅读：**[简体中文指南](app/static/guides/zh-CN.md)**。截图显示的是英文界面。

一个为开放音乐模型 [YuE2](https://github.com/multimodal-art-projection/YuE) 打造的网页界面。
用提示词写歌，或翻唱你自己的录音。用一个音乐语料库在本地训练 LoRA。
两种方式都能编辑乐谱，然后从成品中分离出分轨。

- **从提示词写歌：**根据风格和歌词写出乐谱方案，编辑后渲染。
- **选择引擎：**带 YuE2 节点的 ComfyUI，或适合小显卡的 yue2.cpp（GGUF）。
- **翻唱录音：**转录你的歌曲，修改旋律与和弦，渲染出新版本。也可以翻唱你自己的某个版本，连同它的乐谱和歌词。
- **纯音乐：**逐段搭建结构，或演奏一段录音的乐谱。
- **录一段旋律：**唱、哼，或用乐器弹奏，把几个小节扩展成一整首歌。
- **翻唱和纯音乐的 MIDI 导入：**用钢琴卷帘和 SF2 编辑 MIDI。
- **钢琴卷帘：** 画出一段旋律，或用 MIDI 键盘或电脑键盘弹奏，按图层编辑旋律、乐器与和弦，其余部分交给 YuE2 来写。
- **从录音得到风格：** **提取风格**会听出一首歌的流派、乐器、情绪和速度，并替你写好风格。
- **风格 LoRA：**使用已发布的 LoRA，或在 ComfyUI 引擎下用一个歌曲文件夹训练你自己的。
- **录制的音色：**用你自己的歌声或某个语料库的歌手训练一个音色，让任何版本都用它来唱（Docker 和 Windows）；见[录制的音色](#recorded-voices)。
- **Jam：**不停下音乐，让你的版本换个玩法：改变声音、氛围、速度或歌手，生成保留歌曲旋律与和弦的短片段，留下你喜欢的那一段；见 [Jam](#jam)。
- **渲染时播放：**新歌曲会在其余部分仍在生成时开始播放，不喜欢就可以停掉，不必等它完成。
- **精修：**从任何版本中清除神经网络渲染可能留下的伪影（尖叫声、哨音、玻璃般的闪烁、嘶声），并用频谱图和随设置即时变化的循环，比较原始、精修后的版本和被去除的部分；见[精修](app/static/guides/zh-CN.md#%E7%B2%BE%E4%BF%AE-refine)。
- **卡拉 OK（实验性）：**为翻唱生成无主唱伴奏，或将任意分离出的 `instruments` 分轨转为卡拉 OK 版本，可在曲库中单独筛选，使用**同步到音频**（MMS-FA + uroman）在 1,130 多种语言中将歌词直接强制对齐到人声波形，配合 **卡拉 OK** 可视化舞台跟唱（支持可选的**导唱**提示音及悬停呼出的调音台平衡推子），并导出带自定义背景、标题和倒计时的同步**卡拉 OK MP4 视频**；详见 [卡拉 OK 伴奏](app/static/guides/zh-CN.md#%E5%8D%A1%E6%8B%89-ok-%E4%BC%B4%E5%A5%8F%E5%AE%9E%E9%AA%8C%E6%80%A7-karaoke-backing-tracks-experimental)。
- **歌词：**用一句话起草，或从录音中提取。
- **对唱：**为歌词的任意行指定男声、女声或两者，旋律会落在那个声音演唱的位置。
- <strong>音乐视频：</strong>为任意版本制作视频：歌手的嘴唇跟随歌词，场景讲述故事，剪辑踩准音乐的节拍，全部在你自己的电脑上完成（NVIDIA 显卡、ComfyUI 引擎）；参见[音乐视频](#music-videos)。
- **语言：**应用及其用户指南提供十五种语言，均为机器翻译：英语（美国和英国）、简体中文和繁体中文、日语、韩语、德语、荷兰语、法语、意大利语、俄语、西班牙语（西班牙和拉丁美洲）以及葡萄牙语（巴西和葡萄牙）。
- **复古母带机架：**一个拟物风格的通道条，带有**母带**与**人声**总线（实时人声/伴奏音量平衡与独奏，自动复用保留的录制音色两半或已分离的分轨），包含 1073 风格的 EQ、实时频谱上方的七段参数均衡器、76-LN 压缩器、**501 Chorus Echo**（带 Sound-on-Sound 与 BPM Sync 的多磁头磁带延迟、BBD 立体声合唱以及 3 弹簧混响箱）、立体声扩展器、**480L 母带混响**，以及带电子管暖度的 670 限制器。
- **3D Space：**母带机架中的一个模块，在耳机里把版本放置在你周围，可以针对整体混音或逐个分轨，并保存为耳机版或用于环绕声音箱的 5.1（FLAC 或 AC-3）。
- **MCP 服务器（默认关闭）：**让 Claude Code 之类的 AI 代理按你自己的话制作歌曲、翻唱和纯音乐，用你录制的音色来唱，添加人声和声，换种方式尝试，在其上 Jam，为它们配图，把它们收进播放列表，并整理资料库。见[从 AI 代理使用 Yeufonic](app/static/guides/zh-CN.md#%E4%BB%8E-ai-%E6%99%BA%E8%83%BD%E4%BD%93%E4%BD%BF%E7%94%A8-yeufonicmcp-using-yeufonic-from-an-ai-agent-mcp)。
- **分轨：**把任何版本拆分为人声、鼓、贝斯等，或拆分为人声和伴奏，可选经典 Demucs 或可选的 **RoFormer**（BS-RoFormer 以及可保留和声的 Mel-Band RoFormer Karaoke），并可将 `instruments` 分轨直接转为卡拉 OK 版本。
- **用于 DAW：**把一个版本保存为一个 zip，包含音频、分轨、MIDI、乐谱和和弦谱。
- **资料库：**空间、星标，并保留每个版本的设置，以便重新制作。
- **版本面板和编辑器：**左侧面板显示所选版本是如何做出来的；一个大窗口（三栏或分步显示）
  是制作和修改版本的地方。
- **歌曲配图：**用本地模型（Flux.2、Gemma）生成歌曲/专辑封面，或者为了更好的质量，接入你自己的外部 LLM API。
- **无需 Docker 的 Windows 版：**一个安装程序，原生地完成全部设置，适合
  不想使用 Docker 的人。
- **macOS：**一个适用于 Apple 芯片 Mac 的磁盘映像，原生地完成全部设置，通过 Metal 在
  Mac 的 GPU 上运行，支持两种引擎、LoRA 训练、风格 LoRA 和录制的音色。它比 NVIDIA 显卡
  慢得多：见
  **[yeufonic.com/macos](https://yeufonic.com/macos/)**。
- **原生 Linux：**不用 Docker 安装 Yeufonic。见 **[原生 Linux](app/static/guides/zh-CN.md#native-linux)**。
- **Docker（Linux 和 Windows WSL2）：**在 Docker 中安装和运行 Yeufonic。见 **[快速开始](#quick-start)**。
- **[安装、更新、更改](#install-update-change)：**每个平台上，每件事只需一步。
- **用 Yeufonic 生成的示例 LoRA 和歌曲：**  **[示例](https://yeufonic.com/examples/)**

一切都在一台机器上运行，分为两部分：应用和引擎。使用 Docker 时是两个
容器；Windows 安装程序以原生方式运行同样的两部分。没有云，也不需要账户；
用于歌词的外部 LLM 是可选的。

    浏览器  ->  应用  （本项目）                       http://localhost:8090
                   |
                   v
                 引擎  （ComfyUI + YuE2 节点，或 yue2.cpp）  独占 GPU

<a id="install-update-change"></a>
## 安装、更新、更改

| | 安装 | 更新 | 更改引擎、模型大小或附加组件 |
|---|---|---|---|
| **Windows** | 运行[最新版本](https://github.com/yeufonic/yeufonic/releases/latest)中的 `Yeufonic-Setup-<version>.exe`（[详情](#on-windows-without-docker)） | 运行较新的安装程序。有新版本时应用会提示 | 再次运行安装程序并做出不同的选择 |
| **原生 Linux** | 运行[最新版本](https://github.com/yeufonic/yeufonic/releases/latest)中的 `yeufonic-<version>-linux-x86_64.run`（[详情](app/static/guides/zh-CN.md#native-linux)） | 运行较新的 `.run` | `yeufonic setup` |
| **Mac** | 把磁盘映像中的 `Yeufonic.app` 拖到“应用程序”中（[详情](https://yeufonic.com/macos/)） | 把较新的应用拖过去覆盖它 | 退出 Yeufonic，然后运行 `bash /Applications/Yeufonic.app/Contents/Resources/setup.sh` 并加上要更改的内容，例如 `--engine yue2cpp` |
| **Docker** | `git clone`、`sh scripts/fetch-models.sh`、`docker compose up -d --build`（[详情](#quick-start)） | `git pull && docker compose up -d --build` | 运行 `sh scripts/fetch-models.sh` 并加上要更改的内容，例如 `--cpp` 或 `--low-vram`，然后运行 `docker compose up -d --build` |

更新会保留你的资料库、设置、LoRA、模型和各项选择，并且只下载有变化的部分。

如果你喜欢这个应用，请给它一个 ⭐️；如果你想请我喝杯咖啡，请使用 [Buy Me a Coffee](https://buymeacoffee.com/dynamohum)。

<a id="what-it-looks-like"></a>
## 界面一览

翻唱一段录音：编辑器窗口的“乐谱”页，显示转录出的乐谱及其和弦
谱：

[![翻唱一段录音](docs/screenshots/cover-a-recording.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/cover-a-recording.png)

资料库占满整个窗口宽度，使用宽松卡片，左侧的版本面板显示所选版本
是如何做出来的。卡片更宽，能显示更多标题和提示词；把鼠标悬停在卡片的标题、设置或
提示词上即可阅读全文。一开始使用的是紧凑卡片，面板旁边的箭头
可以把面板收起：

[![宽松布局](docs/screenshots/comfy-layout.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/comfy-layout.png)

同样的界面在**浅色**主题下，这是“设置 → 主题”中五种主题之一：

[![浅色主题](docs/screenshots/light-theme.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/light-theme.png)

在编辑器的三栏中，根据提示词写一首歌：

[![写歌曲](docs/screenshots/write-a-song.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/write-a-song.png)

写一首纯音乐，逐段搭建结构：

[![纯音乐](docs/screenshots/instrumental.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/instrumental.png)

为一个版本做母带：

[![为一个版本做母带](docs/screenshots/mastering-take.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/mastering-take.png)

在你选择的词上加人声和声：副歌的大部分加高三度，只在每句的
句尾加低三度：

[![在所选词上的人声和声](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

整理播放列表和喜欢的歌曲：把最爱的版本收进自定义合集，浏览加了星标的曲目，点击列标题排序，并直接跳到任一曲目在资料库中所在的空间：

[![播放列表](docs/screenshots/playlists.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/playlists.png)

想听听它能做出什么，可以看 **[examples](examples/)** 中的示例歌曲，它们使用在应用中训练的
风格 LoRA 制作。可以直接在那个页面上播放，MP3 也可以下载。

<a id="what-it-does"></a>
## 功能

- **翻唱一段录音。**上传一首歌，转录一次，编辑旋律与和弦，渲染。
  或者从你的某个语料库中选一首歌：它的分析已经包含乐谱和歌词。
  或者选你自己的某个版本（保存 → **用作录音**），连同它的乐谱和歌词，不占额外空间。
  视频文件也可以：它的声音会作为录音保留下来。
  转录结果按录音缓存，所以重新渲染会直接跳到音乐生成。
- **听出录音唱了什么。**翻唱需要歌词。**提取歌词**会分离出人声，
  聆听它，并把歌词行放到乐谱的各个段落下面。它只在你要求时进行，而不是
  每次都做。引擎有 Demucs 和 Whisper 时，人声分离和歌词识别在 GPU 上进行，否则在 CPU 上进行。
  为 Yeufonic 配置外部 LLM 可以获得更高的准确度。
- **从提示词写歌。**根据风格和歌词写出乐谱方案，阅读它，修正它，渲染它。
  一个新方案只需几秒钟，所以不好的旋律可以随手丢弃。
- **Jam。**不停下音乐，尝试一首完成的歌的其他版本：改变它的声音、氛围、速度或
  歌手，生成保留旋律与和弦的短片段，留下你喜欢的那一段。见 [Jam](#jam)。
- **同样的旋律，新的歌词。**修改你喜欢的某个版本的歌词，保持勾选**保留此旋律**，
  它的乐谱就会配上新歌词演唱，作为一个使用相同种子的新版本。新方案意味着新旋律。
- **或者完全不用乐谱。***模式*中的*无乐谱*不经方案直接演唱歌词：YuE2 一边唱一边写旋律与和弦，
  就像最初的 YuE 那样，得到一首与规划好的歌走向不同的歌。
- **人声和声。**YuE2 只唱一条旋律线。为你想要的段落选择和声声部（比如副歌
  加高三度，再加低六度），设置每个声部的音量和左右位置，在保留之前先试听一个段落，
  并在完成的版本上精确选择每个声部唱哪些词。*叠唱*是主唱的双轨叠录，就像
  磁带复制那样，一个段落可以把两者分开，主唱在左、叠唱在右；主唱本身也可以
  调低或调高音量，并向左或向右移动。新歌或翻唱在渲染时
  就会加上和声；完成的版本则会得到一个带和声的新版本。和声
  由版本自己的嗓音演唱；如果版本使用录制的音色，则由 YuE2 的嗓音演唱。也可以在
  钢琴卷帘的和声轨道中逐个音符写和声，只写在你想要的词上。每个和声声部都可以作为单独的分轨，
  用于 DAW。见指南中的*人声和声*。
- **选择和弦有多大胆。**YuE2 倾向于整首歌只写一个四和弦循环。
  和声滑块从“熟悉”到“调外”，推动规划器选择它刚才没有
  用过的和弦，同时不破坏歌曲结构。
- **纯音乐。**第三种模式：输入风格和结构，输出一首没有人声的歌。逐段搭建
  结构，为每段设定时长，或者交给 YuE2 决定。配合 Mothersuperior 的
  LoRA ar_lora_inst_v3abc_comfyui.safetensors 使用。或者选择一段录音，它的
  乐谱会被演奏出来，连同所有段落，任何演唱的旋律都由一件乐器演奏。
- **用 LLM 起草歌词和风格。**说说这首歌讲什么、选好结构后使用**写歌词**，
  或者在风格框中输入简短想法并按**写风格**，将其扩展为丰富细致的音乐风格提示词
  （子流派、乐器、节奏、速度、制作、情绪和人声）。两者都使用本地的 Gemma 4，
  或你在设置中配置的外部 LLM。
- **选择演绎方式。**同一份乐谱有六种渲染方式，从“紧凑”到“宽广”，
  **变奏**会把一个版本按其余方式各渲染一遍，方便你用耳朵比较。
- **选择嗓音。**标签可以设定女声、男声或对唱，以及嗓音特点。YuE2 没有人声
  参数，所以这些标签会写进风格文本，版本也会记住这个选择。
- **微调一个版本。**编辑器中的**高级**面板可以按版本设定方案要移到的调和
  速度、渲染的扩散步数、规划器的和弦习惯，以及成品文件的响度和
  淡出。**恢复默认**会把它们复原。
- **用你自己的歌训练 LoRA。**用一个歌曲文件夹准备一个语料库，可以是同一位艺人、
  同一种风格，或几位相似的艺人，然后用它训练一个风格 LoRA。它在
  从提示词写歌时效果最好，因为那时由 LoRA 来写旋律。见下文“训练 LoRA”。
- **用录制的音色演唱一个版本。**用某人唱歌的录音训练一个音色——你的录音（对着
  内置录音器唱），或某个语料库的歌手——使用它的版本会照常渲染，然后把人声
  分离出来，用那个音色在其余部分之上重新演唱。可选：它在自己的容器中运行（见下文“录制的
  音色”）。
- **听到 LoRA 训练的每一步。**一次训练每 50 步保留一个检查点。
  **检查点**会用同一个种子，在每个检查点上把同一首歌各渲染一次，生成以
  步数命名的版本。每个检查点在旋律和结构上都有自己的偏好，同时保留 LoRA
  训练所得的风格和声音。
- **借助风格 LoRA。**把别人训练好的文件放进 `models/loras/`，然后从列表中
  选一个，乐谱和音色各有独立的强度。见下文“风格 LoRA”。
- **用三种方式阅读乐谱。**“展开”会打开一个全尺寸编辑器，旁边是和弦查找替换，
  下面有三种视图：和弦谱、真正的五线谱，以及标出每段和弦的
  歌词。和弦符号写在双引号中。可以用查找替换一次改掉所有地方的某个和弦，
  也可以在乐谱中手动编辑任何一个和弦。
- **试听方案并导出。**乐谱窗口的**五线谱**标签页会按你编辑后的样子播放方案，
  高亮当前音符，并且每条声部都用风格中提到的乐器
  演奏——吉他、钢琴、弦乐、合成器——风格需要时还会加上鼓。**下载
  MIDI** 会把乐谱保存给 DAW 使用，每个声部一条音轨：人声和乐器线条、
  带贝斯的和弦，以及风格需要时的鼓，每条都配有各自的 General MIDI 乐器。
- **录一段你自己的旋律。**对着麦克风唱或哼（可选自动修音），或者用吉他等乐器
  通过声卡弹奏一段旋律，带节拍器、预备拍和
  耳机监听（想要最低延迟，请改用声卡自带的零延迟
  监听）。**扩展为完整歌曲**会让 YuE2 围绕这几个小节写出一整首歌，
  你的旋律出现在每段副歌中，由你选择的嗓音演唱，歌词由你写或起草。
- **MIDI 导入和试听。**把一个标准 MIDI 文件（`.mid`、`.midi`）拖进翻唱
  模式，为原创旋律生成各不相同、常常出人意料的版本。应用会把音轨解析为
  人声旋律、伴奏和和弦，提取嵌入的歌词，并通过 FluidSynth 和内置的 General MIDI
  SoundFont（`.sf2`）提供高保真试听。
- **分轨。**提取人声、鼓、贝斯、其他，以及可选的吉他和钢琴；引擎有 Demucs 时
  在引擎队列中用 GPU 处理，否则在 CPU 上处理。也可以只拆分为人声和
  乐器，作为伴奏。
  可以单独下载，也可以打包成 zip 下载。
- **空间。**按项目把版本分开：每首歌、每张专辑一个空间，或者一个放草稿的空间。可以创建、
  重命名和删除空间，并把版本从一个空间移到另一个空间。
- **用数字设定采样值。**方案多样性和演绎方式会替你设定模型的采样；高级+ →
  采样可以为任一阶段手动设定 temperature、top_p、top_k 和 repetition_penalty，一次一个值。
- **版本备注。**在任何版本上写几句自己的话：它是做什么用的、要保留哪部分、要剪掉什么。
  搜索可以按备注找到版本，版本的配方文件也会带上它的备注。
- **把版本的配方存成文件。**把一个版本的歌词、乐谱、种子和设置保存为一个小文件，可以单独保存，也可以连同
  音频以及（翻唱时的）录音一起保存，然后在任一引擎上把它导入为同一个版本：用来保存配方，或者
  分享给其他 Yeufonic 用户。连同录音保存的翻唱会完整导入，并关联到那段录音，
  版本的人声和声也会一起带过来。
- **把版本保存为视频。**有图片的版本可以保存为 MP4，在整首歌的时长内
  显示这张图片，WhatsApp 等聊天应用会把它当作视频发送和播放，而不是当作文件。
- **为 DAW 保存版本。**一个 zip，包含 24 位 WAV 格式的版本、它的分轨、MIDI 和 ABC 格式的乐谱、
  带速度和调性的和弦谱，以及配方，方便在 DAW 中继续制作。
- **节拍追踪的节拍音轨（C）。**切换播放器旁的 **C**（或按 **C**）即可听到跟随该版本实际节奏的
  实时木鱼声节拍（重音强拍），或在**保存**中勾选**包含节拍音轨**，将一条从 0:00 对齐的 MP3
  随下载一起打包（与 FLAC、WAV、MP3 或视频一起打包进 zip，直接加入**给 DAW 用**的 zip，
  或在未选择任何格式时单独保存）。它在 CPU 上通过 Beat This!（MIT）运行，乐谱中存在 `Q:` 标头时
  会自动消除 2× / ½× 速度歧义，并将节拍结果缓存在音频文件旁边。可在**设置 → 音频、版本和分轨**下
  调整其音量（20%–200%）。
- **再试几个，以及对比。**用一组新种子把一个版本再渲染一遍，或使用其他 LoRA 规划器
  强度渲染，然后从歌曲中的同一位置开始，把你勾选的几个相互对比播放，
  响度已匹配，还可以选择盲听。
- **版本收在它的来源版本里。**变奏、再试几个和检查点生成的版本
  会收在生成它们的那个版本里，所以空间里列出的是歌曲，而不是每首歌的
  每次渲染。一旦版本里收有其他版本，卡片上就会出现一个按钮，点击后在卡片下方的
  面板中打开它们；每一个都和其他版本一样，也可以拿出来单独存在。
- **每个版本一张图片。**每个新版本都会得到一张这首歌的图片，显示在版本卡片背后、
  版本面板顶部和编辑器背后（在本机上绘制时，它会等歌曲做完再画，所以永远不会
  拖慢歌曲）：先不经 LLM，根据标题、风格和开头的歌词生成描述，然后
  由 FLUX.2 klein、FLUX 3 klein 或 FIBO 2.0 在本机上几秒钟内画出来（通过安装选项或辅助命令；FLUX.2 klein 9B 和
  ComfyUI FLUX 3 klein 可以按照指南中的分步说明手动添加），或者由外部 LLM 的图像模型来画，然后去掉背景。编辑器的**图片**按钮会生成一张新图，或者回到
  纯色背景。两种绘图方式都没有时，就没有图片。
- **封面工作室（A）。**塑造版本的图片：引导式提示词（默认风格或你自己的风格、用作素材的标题、
  风格和歌词、由模型绘制的标题字样、唱片套磨损效果），或者按原样发送你自己的提示词；叠加在
  图片上的文字（标题、艺人名等），可选字体、颜色、唱片套边框，并可拖动放置，
  保存后仍可编辑，也可以用在同一空间的其他版本上；这张图片使用的提示词撰写者、图像生成器和
  种子；上传或下载封面，带或不带文字。以前的图片保留在
  **之前的封面**中，最多十二张，可以查看并恢复，连同文字一起。从版本保存的 FLAC 或 MP3
  会带上封面和艺人信息。
- **资料库。**每个版本都保留它的乐谱、风格、歌词、种子和设置，所以可以
  重现、重做、加星标或删除。可以按标题、风格、歌词或 LoRA 搜索，范围可以是一个空间或
  所有空间。勾选多张卡片，一个按钮就能把它们全部清除。单个按键可以作用于所选版本：
  母带、编辑、详情、标准化、变奏、再试几个、星标和删除。
- **在每个视图中常驻的播放器。**一个真实的波形，点击即可跳转；可以在资料库中（或在 Jam 的 Roll 历史各轮之间）上一个、下一个切换，十秒快进快退、重复、A–B 循环、速度和音量，还有为结尾突兀的版本准备的淡出（播放时可以听到，也会写进保存的文件），并支持键盘快捷键。打开或关闭 Jam 或编辑器时，底部播放器始终可见且不会中断；点击左下角正在播放的标题（播放音频时会跳动）总会直接跳到当前正在播放的版本——如果正在播放的是一轮 Jam，则会重新打开它的 Jam 页面。旁边的 **C**、**J** 和 **A** 按钮会开关节拍追踪的节拍音轨，或在 Jam、封面工作室中打开所选版本，在开启时或版本有 Jam 轮次、图片时按钮会亮起。
- **播放列表和喜欢的歌曲。**把版本分组到自定义播放列表中，并在专门的视图中浏览你加了星标的
  歌曲。可以按标题、时长或添加日期排序，点击任一歌曲标题直接跳到它在资料库中的
  空间，并通过悬停在封面上的控件直接播放曲目。
- **音频可视化和歌词显示。**一个可展开的可视化面板显示实时频谱
  柱、波形示波器或环形频谱，旁边是可滚动的歌词视图，
  可配置配色主题——或者是随音乐呼吸的 Yeufonic 标志本身。**无**
  只显示版本的图片，静止不动，适合吃不消动态画面的电脑。
- **有新版本时会通知你。**应用每四小时询问一次自己的网站是否有更新的版本
  ——只有这一个请求，其他什么都不会离开电脑。有新版本时，版本号旁边会出现一个低调的
  提示标签，菜单中的**检查更新**会提供安装程序（Windows）或更新 Docker 副本的
  两条命令。两者都可以在设置中关闭。

<a id="jam"></a>
## Jam

Jam 用来在不停下音乐的情况下，尝试一首你已有的歌的其他版本。从一个版本打开它（版本面板上的
**Jam**，或按 **J**），这个版本就是**种子**。Jam 共用底部的常驻播放器——打开或关闭 Jam 都不会打断播放，在应用的任何地方点击左下角正在播放的那一轮的跳动标题，都能直接回到它的 Jam 页面。改变声音（流派、乐器、制作和节奏，
每项都有自己的强度，或者一个已保存的风格或 LoRA）、在“深色到明亮”和“平静到充满活力”的面板上改变氛围、
速度、歌手（人声一行中有一个**歌词**按钮，用于逐轮微调歌词，或用**写歌词**写新歌词），然后按 **Roll**，或按旁边的骰子，在保留所有设置的同时换一个新种子。一个短片段会保留歌曲的旋律与和弦，并用新的
声音演奏，在上一轮循环播放时切换过去。**Plan & Roll** 则会写一个新的编曲，用于比
声音更大的改动。**Roll 历史**上的**同步**（一旦有两条音轨就默认开启）会在种子和任何一轮之间、在播放的完全相同的位置瞬间切换（使用每张卡片的**播放**按钮、播放器的**上一个 / 下一个**按钮、**Shift+左 / Shift+右**，或按 **0** 切换到种子、**1–9** 切换到**第 1–9 轮**、**Shift+0–9** 切换到**第 10–19 轮**——再配合播放器的 **A–B** 循环来比较单个段落）。点击任一轮即可在它的基础上生成下一轮，在编辑器中打开某一轮把它调整成一个独立的版本，并把你喜欢的那一轮渲染成你空间中的一首完整歌曲：

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

[用户指南](app/static/guides/zh-CN.md#jam-jam)中有详细说明。

<a id="music-videos"></a>
## 音乐视频

把一个版本变成音乐视频。说明由谁来唱，选择一种风格，应用就会为歌曲写一个故事，绘制其中的场景，并逐个镜头拍摄，歌手的嘴唇跟随歌词。你可以阅读故事，在拍摄之前查看每个场景，也可以只重做某一个镜头而不动其他部分。示例见 [yeufonic.com/videos](https://yeufonic.com/videos/) 和 [YouTube](https://www.youtube.com/playlist?list=PLFbuXKGrUf8M)。

它需要 ComfyUI 引擎和 NVIDIA 显卡，可在 Windows、Linux 或 Docker 上使用，并需要大约 60 GB 的可用磁盘空间。已在配备 16 GB 显存的 RTX 4070 Ti SUPER 和 64 GB 内存的电脑上测试。视频模型比那张显卡的显存大，因此 ComfyUI 会把一部分放在电脑内存中。更小的显卡也能运行，但会慢得多：有用户在配备 8 GB 显存的 RTX 4060 和 32 GB 内存的电脑上制作了整首歌的视频。大致参考：为一首 3 分钟的歌曲制作视频，16 GB 显卡大约需要 30 到 40 分钟，而 8 GB 显卡每分钟歌曲大约用了 30 分钟。

视频模型是 Lightricks 的 LTX-2.5，可选下载，共 40 GB，由安装程序添加：在 Windows 上勾选 **Music videos (LTX-2.5)**，在 Linux 上于 `yeufonic setup` 中选择它，使用 Docker 则运行 `sh scripts/fetch-models.sh --videos`。指南逐步说明了这一过程，并带你做出第一个视频：[音乐视频](app/static/guides/zh-CN.md#%E9%9F%B3%E4%B9%90%E8%A7%86%E9%A2%91-music-videos)。

<a id="style-loras"></a>
## 风格 LoRA

LoRA 是一个小文件，能把 YuE2 引向某种声音：一种流派、一种传统、一种制作风格。
把它放进 `models/loras/` 然后按**重新扫描**，或者使用**安装**，它就会出现在编辑器音色设置中的**风格
LoRA** 列表里，三种模式都可用。**下载**可以把它交给别人。
这是它在编辑器中被选中的样子，带有它的强度，风格中也加上了它的触发词：

[![风格 LoRA](docs/screenshots/style-lora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/style-lora.png)

这些通常是别人发布的文件，例如在 Hugging Face 上，
应用的任务是让它们无需了解其内部构造就能使用：

- **两个强度，因为 LoRA 有两半。***规划器*决定演奏什么：乐谱
  方案——曲式、和声、乐句——以及渲染据此写出的音乐。*音色*决定音频。只包含
  其中一半的文件，另一个强度会变灰；这个引擎无法加载的文件会在列表中
  如实标明，而不是在渲染中悄无声息地失败。
- **触发词会替你处理好。**这些文件大多数只有在风格文本
  以它们训练时用的词开头时才有明显作用。选择一个 LoRA 会把它的触发词放到
  风格的开头，切换时会替换它，选“无”则会把它去掉。
- **每个 LoRA 都会说明自己是什么。**列表按发布者分组，每个条目都带有
  作者自己的描述和建议强度，显示在选项上和提示框中。你自己的 LoRA
  只要在旁边写一个 `.txt` 就能得到同样的效果：第一行是名称，接着一行 `Trigger:`，然后是
  描述。

[用户指南](app/static/guides/zh-CN.md#%E9%A3%8E%E6%A0%BC-lora-style-loras)中有详细说明，包括可以导入 Yeufonic 的
第三方 LoRA 的链接。

<a id="recorded-voices"></a>
## 录制的音色

录制的音色是一位歌手的嗓音，用他唱歌的录音训练而成：你的录音，或某个语料库的歌手。从菜单打开
**音色**来制作一个，然后在编辑器的**录制的音色**字段中选择它，三种模式都可用。
使用它的版本会照常渲染；然后把它的人声从伴奏中分离出来，用这个音色重新演唱，再
混回去。下面是一个用某人自己的录音训练好的音色，显示了它的设置和训练素材：

[![录制的音色](docs/screenshots/voices.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/voices.png)

这是可选的。使用 Docker 时，它在引擎旁边自己的容器中运行：

```sh
sh scripts/fetch-models.sh --voice      # about 1.1 GB into models/voice/
echo COMPOSE_PROFILES=voice >> .env
docker compose up --build
```

- **你自己的嗓音，或某个语料库的歌手。****新建音色**可以用录音制作音色，也可以用某个
  语料库的歌曲训练音色。用录音制作的音色会在它的页面上收集录音：**录制…**会打开内置录音器，把
  每一次演唱作为一条录音加入，绝不自动修音；**上传…**接收音频文件；**从库中…**添加
  你已有的录音，比如你为翻唱录的人声，而不复制它们。覆盖你音域的
  大约十分钟演唱就足够了，页面会帮你统计时长。
- **只分离需要分离的部分。**每段录音都会注明它是单独的人声，还是带
  伴奏的歌曲。单独的人声（例如对着录音器唱的）会按原样使用，这样更快，也能得到
  更干净的音色；歌曲则先用 BS-Roformer 分离。
- **属于音色的设置，以及属于版本的设置。****八度**会把音色升高或降低，适合音域
  与版本相差很远的歌手；**人声音量**和**乐器音量**设定重新混音的平衡；
  **相似度**决定它多大程度上贴近歌手自己的声音（越高越像本人，但也可能听起来更
  像经过处理；在 100% 时，歌手从未唱过的词可能会含糊不清，下方会有一行提示说明这一点）。
  **尾音门限**会在乐句结尾柔和地淡出安静的混响尾音和串音，**发声阈值**设定音高
  跟踪器要多有把握才会把一帧唱成有音高的音符，**最低音高**把低于歌手
  最低音的频率标记为清音——调高**尾音门限**（*适中* / *紧凑*）和**发声阈值**（*严格* / *非常严格*）可以去除
  演唱句尾那种低沉的呻吟般的杂音。它们是音色页面上的默认值；编辑器和
  **Jam** 都会在所选音色下显示全部十三项设置，可以只为一个版本修改，版本文件也会带上它们。
- **在生成版本之前先听一听。****共振峰**会让音色更大更低沉，或更小更明亮，同时
  保持音高；**混合**把它与生成它的渲染人声混合。在编辑器中，所选音色旁边的**设置**
  会打开所有这些选项，**试听**会播放这个音色演唱的一段短循环（男声或女声，用
  Yeufonic 制作），在你调整设置时一遍遍循环播放。**另存为新音色…**会把你听到的效果保存为一个独立的
  音色，与原音色共用模型。Docker 安装需要为此重建音色服务（`docker compose up -d --build`）。
  你自己的循环也可以加入这两段：一段单人清唱、干声、15 到 30 秒的短录音，放进
  资料库的 `voice-loops` 文件夹（这里是 `data/voice-loops`；在 Windows 安装中，位于它的 `data` 文件夹内，除非
  `data_dir` 指定了别的文件夹），就会按文件名列出（FLAC、WAV、MP3、M4A、OGG 或 Opus）。
- **训练会在 GPU 上排队等候**，和 LoRA 训练一样，并在任务提示标签中显示进度。设置 →
  *音色训练*设定一个音色从多少演唱中学习、训练多少轮，以及训练器架构（默认为 **RefineGAN**，
  若安装时跳过则在下载权重前会先询问，或 **HiFi-GAN**）；批大小取决于 GPU 的
  显存。**下载音色**会保存训练好的音色以便送给别人，**导入音色…**会添加一个音色，或者来自别处的 RVC/Applio
  模型（它的 zip，或者一起选中它的 `.pth` 和 `.index`）。没有索引就导入的音色
  之后可以用**添加索引…**补上，因为相似度要用到它。
- **现成的音色。**示例 AI 音色，也就是别人制作的 RVC 模型，可以从
  [voice-models.com](https://voice-models.com/) 等网站获取。**导入音色…**可以直接接收下载下来的 zip。

结果是分离出的伴奏上叠加一条转换后的人声，所以听起来不如 YuE2 自己唱的
人声那样浑然一体；干净的干声录音能得到最干净的音色。在 Windows 安装中，它是安装程序的一个组件，
**Recorded voices**，而不是一个容器；在 Mac 上则是安装脚本的一个选项（`setup.sh --voices`），
音色会在 Mac 的 GPU 上训练和演唱。

<a id="training-a-lora"></a>
## 训练 LoRA

从菜单打开**语料库**。应用会准备一个**语料库**：一个歌曲文件夹。通常这
会是你训练 LoRA 时想用的某位艺人或某种流派。每首曲目都会分离出人声，
找出调性、速度和段落，并起草歌词。然后你把它导出为
训练集，再用它训练一个风格 LoRA。**全部运行**会把这三步依次完成，适合
你不想守着等待的大型语料库。训练会一直占用 GPU 直到完成，然后
LoRA 会出现在风格 LoRA 列表中，它学习过的每首歌都有一个风格标签。训练
还会每 50 步保存一个检查点，在列表中折叠在对应 LoRA 下面；语料库的**编辑**
表单会按训练批次列出它们及其大小，方便删除你不需要的。每个检查点对风格都有
自己的诠释。选中 LoRA 后，**删除 LoRA** 旁边的**检查点**会用同一个种子，在每个检查点上
各生成一次面板本来会生成的内容，方便你用耳朵比较。为了节省
空间，设置中的**训练检查点**可以在训练结束时删除它们。要分享 LoRA，请按选择器下方的**下载**：zip 会带上
它的标签，对方用**安装**添加它。

你的语料库，每位艺人或每种流派一个语料库：

[![语料库](docs/screenshots/corpora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpora.png)

一个已分析、已导出并已训练的语料库，显示每首歌的调性和速度：

[![一个语料库](docs/screenshots/corpus.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpus.png)

它在从提示词写歌时作用最大，因为那时由 LoRA 来写旋律。通常规划器和音色设到
约 0.70 以内效果最好，但请多试试找到最佳点，并把它们保存为这个 LoRA 的默认值。在翻唱中，旋律由你的录音决定，所以
你可以把音色保持在 0.50 附近。[用户指南](app/static/guides/zh-CN.md#%E8%AF%AD%E6%96%99%E5%BA%93%E4%B8%8E%E8%AE%AD%E7%BB%83-lora-corpora-and-training-a-lora)会
带你走完整个过程。

语料库中每首已分析的歌都可以直接翻唱：从录音列表中选中它，选择一个
LoRA，然后渲染，无需等待转录或歌词提取。风格会自动填入
这首歌被学习时所用的风格。见
[翻唱语料库中的歌曲](app/static/guides/zh-CN.md#%E7%BF%BB%E5%94%B1%E8%AF%AD%E6%96%99%E5%BA%93%E4%B8%AD%E7%9A%84%E6%AD%8C-covering-a-song-from-a-corpus)。

用推荐的全质量（BF16）模型训练需要约 12.5 GB 显存，大部分
用在准备歌曲的阶段（低显存的 INT8 模型训练约需 6 GB），可用显存不足时“训练”窗口
会发出警告。

一次训练跑多少步、能学到多少，都可以修改：见
[环境变量](#training)。

它默认开启。在应用上设置 `TRAINING_ENABLED: "0"` 会把它关掉，`WITH_TRAINER=0` 则会
让引擎镜像不包含训练器。

<a id="on-windows-without-docker"></a>
## 在 Windows 上，无需 Docker

一个小巧的安装程序会在 Windows 上原生地安装 Yeufonic。
它不需要 Docker、不需要 WSL，也不需要管理员权限。运行较新的安装程序会自动更新已有的
安装；再次运行它也是更改模型大小的方式（见下文）。

**你需要：**

- Windows 10 22H2 或 Windows 11，64 位。
- 一块 NVIDIA 显卡，RTX 30 系列或更新，并装有较新的驱动。推荐 12 GB 显存，
  8 GB 也能用来做歌。显存 6 GB 或更少时，请选择较小的模型：ComfyUI 的低显存
  模式，或 yue2.cpp 的 Compact 或 Low-VRAM 大小，它们能在 4 GB 显卡上运行（见
  [选择模型大小](#choosing-a-model-size)）。训练 LoRA 可能
  需要更多显存：准备歌曲时需要约 12.5 GB 可用，所以使用推荐的 BF16 模型时
  16 GB 是实际的最低要求。如果安装时选择 INT8 模型，8 GB 显卡也可以
  用来训练。不支持 AMD 和 Intel 显卡。
- 16 GB 内存和约 30 GB 可用磁盘空间，资料库变大后需要更多。
- 网络连接，用于下载约 27 GB 的内容（使用较小的低显存模型时为 23 GB，见
  [选择模型大小](#choosing-a-model-size)），其中大部分是模型。乐谱预览
  会在播放时获取自己的音符采样，每种乐器约 7 MB。

安装程序会在下载任何东西之前检查这一切。

**安装：**

| | |
|---|---|
| [![Welcome：显卡和许可条款](docs/screenshots/installer-welcome.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-welcome.png) | [![Setup：引擎、模型大小和附加组件](docs/screenshots/installer-setup.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-setup.png) |
| [![Install：进度和安装日志](docs/screenshots/installer-install.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-install.png) | [![完成](docs/screenshots/installer-done.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-done.png) |

1. 从[最新版本](https://github.com/yeufonic/yeufonic/releases/latest)**下载**
   `Yeufonic-Setup-<version>.exe`。
2. **运行它。**安装程序目前还没有签名，所以 Windows 可能会显示 *Windows 已保护你的电脑*。
   选择*更多信息*，然后选择*仍要运行*。
3. **选择你的选项。**安装程序打开时显示 **Welcome** 页，它会列出你的显卡，并为它推荐
   引擎和模型大小。然后：
   - 接受条款，按 **Next** 进入 **Setup**。
   - 选择**引擎**：*ComfyUI*（默认）什么都能做，包括 LoRA 训练；*yue2.cpp*
     更小，适合显存较少的显卡，不能训练 LoRA（它的“语料库”会列出已安装的
     LoRA，可以导入、浏览和删除）。
     [选择引擎](#choosing-an-engine)说明了如何决定。之后想切换，再次运行安装程序
     并选择另一个即可：你的资料库、设置和 LoRA 都会保留。
   - 选择 **YuE2 模型大小**：*Full quality*（默认，也是我们推荐的）或 *Low
     memory*，一个适合显存较少的显卡的较小模型。之后想改变主意，
     再次运行安装程序并在这一页选择另一个即可；它会下载新的模型并保留
     旧的，所以换回来时什么都不用下载。ComfyUI 还有 *Low-VRAM mode*，适合 6 到 8 GB 的
     显卡。使用 yue2.cpp 时，同样的选择对应 yue2.cpp 自己的大小：*Standard*（Q8），默认勾选，
     *Full quality*（BF16，7.2 GB，显存约为两倍），以及两个适合较小显卡的 *Compact*（Q6）
     和 *Low-VRAM*（Q5），它们能容纳的歌曲较短。[选择模型大小](#choosing-a-model-size)说明了如何决定。
   - 选择是否包含 **Lyric drafts (Gemma 4)**。如果你会配置
     外部 LLM，就不要选它；这样可以省下 8 GB 的下载（使用 yue2.cpp 时为 6 GB）。
   - 选择是否包含 **FLUX.2 [klein]**，默认不勾选。它会在本机上为每个版本
     画一张图片，需下载约 8 GB。如果你的外部 LLM 能
     画图（Gemini 可以），或者你不想要图片，就不要选它。
   - 选择是否包含 **FIBO 2.0 (take pictures)**，默认不勾选：使用其 turbo 附加组件生成
     摄影风格的版本图片（仅限 ComfyUI，推荐 16 GB 显卡，CC BY-NC 4.0，
     仅限非商业使用，需下载约 15.6 GB）。
   - 选择是否包含 **Style LoRAs**，默认不勾选：41 个由各自作者制作的风格 LoRA
     （香颂、意大利歌谣、保加利亚人声、卡瓦利、激进雷鬼、J-pop、梦幻流行、老派
     嘻哈、阿拉伯器乐、阿拉伯马卡姆摇滚和 16 个概念滑块），每个都带有触发词和建议强度，需下载 4.2 GB。
     它们采用 CC BY-NC 4.0 许可；[它们的仓库](https://huggingface.co/pshields/yue2-style-loras)
     注明了每位作者。
   - 选择是否包含 **Music videos (LTX-2.5)**，默认不勾选：拍摄[音乐视频](#music-videos)的模型（仅限 ComfyUI，LTX-2.x Community License，需下载约 40 GB）。勾选它也会勾选 Gemma 和 FLUX.2 klein，它们负责编写故事和绘制场景。
   - 选择是否包含 **Recorded voices**，默认勾选：用录音训练一位歌手的
     音色，可以是你自己的录音或某个语料库的歌曲，并让版本用它来演唱（见[录制的音色](#recorded-voices)）。
     需下载约 4 GB；不打算使用就取消勾选。
   - 保留或更改文件夹。默认是 `%LOCALAPPDATA%\Programs\Yeufonic`。每个部分都会标明它是否
     已经安装，页面底部会显示将要下载的内容。
4. **等待安装完成。****Install Now** 会在安装程序窗口内运行安装，显示进度，
   并在 **Show install log** 下显示它所做的一切：它会检查电脑，然后从各自的
   发布者处下载每个部分，并用其公布的校验和进行核对。如果下载中断，再次运行安装程序即可：
   它会从中断的地方继续。**Cancel** 会停止全部操作。
5. 从 **Done** 页（勾选 *Launch Yeufonic when I click Finish*）、开始菜单或桌面**启动 Yeufonic**。几秒钟内它会在
   自己的窗口中打开，同时引擎完成启动。它的图标位于时钟旁边：单击打开
   窗口，右键单击退出。关闭窗口后 Yeufonic 仍会在那里运行，所以
   渲染或训练会继续进行。开始菜单中的 *Yeufonic (with console)* 会带着一个
   实时报告运行情况的窗口启动它，便于诊断问题。

**端口和文件夹：**安装文件夹中的 `settings.ini` 可以更改它们。创建这个文件，写入
`[yue2]` 段落和你需要的那几行，然后重新启动 Yeufonic：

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

`engine_args` 会给启动引擎（ComfyUI）的命令添加开关，用于它在某台电脑上表现异常的情况；
它自己的 `--help` 会列出这些开关。除非需要，否则不要设置它。`cpp_engine_args` 对 yue2.cpp 起同样的作用，后者的
开关不同：从 ComfyUI 切换过来的安装会保留它的 `engine_args` 以便切换回去，yue2.cpp
不会读取它们。

`unload_when_idle` 决定何时要求引擎释放显卡显存。`auto`（默认）
在生成版本图片后释放，这样 FLUX.2 klein 就不会一直占着显存，影响你的歌曲和其他程序；
`1` 还会在引擎每次没有任务时释放，代价是下一个版本需要重新加载
歌曲模型；`0` 从不释放。

`data_dir` 是资料库所在的位置（默认是安装文件夹中的 `data`）。`import_roots`
是可以用来建立语料库的文件夹，用逗号分隔（默认是你的用户文件夹）。
如果你的默认浏览器有应用模式（Chrome、Edge、Brave 或 Vivaldi），窗口会使用它，
否则使用 Windows 自带的 Microsoft Edge 的应用模式。无论哪种，它都使用自己独立的配置文件，
所以你的浏览数据不会混进来。`window = browser` 会改为在默认浏览器中以普通标签页
打开 Yeufonic。
其他设置是环境变量：见[环境变量](#environment-variables)。

**更新：**运行较新的安装程序。有新版本时应用会告诉你：版本号旁边的提示标签会替你
下载它。你的资料库、设置和模型都会保留，只下载有变化的部分。

**更改引擎、模型大小或附加组件：**再次运行安装程序（你现有的那个，或较新的那个），并在它的 Setup 页上
做出不同的选择。

**卸载：**使用*设置 → 应用*。它会问两件事：
- **保留你的资料库吗？**你的歌曲、版本、语料库和 LoRA。除非你另行选择，否则保留。
- **也保留已下载的模型吗？**它会显示模型的大小。除非你另行选择，否则不保留，以便
  释放空间。

保留的内容都留在安装文件夹中，再次安装时会在那里找到它们，所以保留的模型
不会被重新下载。删除那个文件夹就会把它们删掉。

**如果出了问题：**
- **日志：**安装文件夹中的 `logs` 文件夹存放着 `install.log`、`engine.log` 和
  `app.log`，使用 yue2.cpp 时还有其附加组件的 `gemma.log` 和 `pictures.log`。
- **修复：**开始菜单中的 *Repair Yeufonic* 会重新运行安装。
- **同时使用 Docker：**Yeufonic 的 Docker 副本使用相同的端口和相同的 GPU，
  所以启动其中一个之前请先停止另一个。

<a id="requirements"></a>
## 系统要求

- 在 Windows 或 Linux 上，推荐使用显存 12 GB 或以上的 NVIDIA GPU，以及 16 GB 系统内存。8 GB 显卡
  值得一试：ComfyUI 会把放不下的部分移到系统内存，所以仍然可以工作，不过
  较小的显卡通常芯片也较慢，渲染需要更长时间。在本地训练 LoRA 需要
  更多：使用 BF16 时，准备歌曲期间需要约 12.5 GB 可用显存，所以 16 GB GPU
  显存加 32 GB 系统内存是实际的最低要求（引擎会把 11.5 GB 的 YuE2 权重
  和数据集缓存暂存在主机内存中；在 WSL2 上，请在 `.wslconfig` 中设置 `memory=32GB`）。如果使用 INT8 模型，
  8 GB 显卡也可以用来训练 LoRA。无论如何，你都可以使用
  在别处训练好的 LoRA。这些数字针对 ComfyUI：显存更少的显卡，
  应该选择 yue2.cpp 引擎（见[选择引擎](#choosing-an-engine)）；它的 Low-VRAM 大小
  能在 4 GB 显卡上运行，歌曲较短（见[选择模型大小](#choosing-a-model-size)）。
- 带 NVIDIA container toolkit 的 Docker，让容器能看到 GPU。
- 支持 CUDA 13.0 的 NVIDIA 驱动：`nvidia-smi` 的第一行显示 `CUDA Version: 13.0` 或更高。
  驱动较旧时，请在构建引擎之前把 `TORCH_CUDA=cu128` 写进 `.env`。这样一切都能用，
  但低显存模型会慢很多（见[选择模型大小](#choosing-a-model-size)）。这针对的是
  ComfyUI：yue2.cpp 的现成镜像需要 CUDA 13.0。
- 使用 ComfyUI 时约 30 GB 磁盘空间（yue2.cpp 更少），资料库变大后需要更多。
- Linux，或带 WSL2 或 Docker Desktop 的 Windows。本项目是在 WSL2 上开发的；带
  Docker Desktop 的 Windows 需要做一些设置，见下文。另外，在 Windows 上，[安装程序](#on-windows-without-docker)完全不需要这些。
- 显示分辨率至少 1920x1080，不过 Yeufonic 在更高分辨率的显示器上效果最好
- macOS 版已在一台配备 M4 和 24 GB 内存的 Mac mini 上测试过，也在一台配备 M4 Pro 和 48 GB 内存的 Mac mini 上测试过，后者渲染速度约快一倍。

<a id="choosing-a-model-size"></a>
## 选择模型大小

YuE2 在 ComfyUI 上有两种大小（yue2.cpp 有自己的大小，见
[docs/ENGINES.md](docs/ENGINES.md)）。一次安装使用其中之一：**全质量**（BF16，7.8 GB），这是
我们推荐的；或**低显存**（INT8，4.0 GB），一个适合显存较少的显卡的较小
副本。Windows 安装程序会在它的 Setup 页上询问；使用 Docker 时，`sh scripts/fetch-models.sh`
下载全质量版，`sh scripts/fetch-models.sh --int8` 下载低显存版；应用使用 `models/checkpoints` 中
现有的那个，选择就这么简单。两个文件都在时，它使用全质量版，
在 `.env` 中设置 `YUE2_CHECKPOINT=int8` 则选择另一个，所以 Docker 安装可以同时保留两者并切换（用
`docker compose up -d` 重启）。在 Windows 上，之后想更改，就再次运行安装程序并做出不同的选择
（你不用的那个会保留，所以换回来什么都不用下载）。设置页面不能切换它，**关于**会显示正在使用哪一个。

| | 全质量（BF16） | 低显存（INT8） |
|---|---|---|
| 下载 | 7.8 GB | 4.0 GB |
| 渲染额外占用的显存 | 约 8 GB | 约 5 GB |
| LoRA 训练 | 支持（推荐） | 支持（使用 INT8 模型） |
| 声音 | 原版发布的模型 | 一个压缩副本；在我们的试听中听起来不错，无论是否使用制作润色解码器 |

**预期表现。**我们在一台电脑上为一首短歌计时：RTX 4070 Ti SUPER（16 GB），PCIe 3.0 x16
链路，64 GB 内存，使用 Windows 安装的引擎（CUDA 13.0）。为了看看较小的显卡会
怎样，我们预留了显卡其余的显存，只让下面的容量可用。这些都是单次
运行的结果，所以请把它们当作两列之间的比较，而不是你电脑上的数字。

| 引擎可用的显存 | 全质量：写方案，然后渲染 | 低显存：写方案，然后渲染 |
|---|---|---|
| 充足（约 13 GB） | 10 秒，然后 32 秒 | 10 秒，然后 27 秒 |
| 约 6 GB，运行着 Windows 的 8 GB 显卡 | 10 秒，然后 32 秒 | 10 秒，然后 28 秒 |
| 约 5 GB，6 GB 显卡 | 182 秒，然后 305 秒 | 10 秒，然后 29 秒 |

- **8 GB 或以上的显卡**在这里以全速运行了全质量模型。引擎会把
  放不下的部分移到系统内存中，内存充足的电脑做这件事代价很小。内存较少或
  内存较慢的电脑可能会更早变慢。
- **可用显存约 5 到 6 GB 时**，全质量模型慢了十倍甚至更多，而低显存模型
  没有。这正是它的用途。
- **速度取决于模型周围的软件。**低显存模型需要为 CUDA 13.0 构建的
  PyTorch，Windows 安装和 Docker 引擎都使用它。在为 CUDA 12.8 构建的引擎上
  （`TORCH_CUDA=cu128`，用于较旧的驱动），在同一块显卡上的早先测试中，它的渲染比全质量版慢约
  四倍，**关于**也会这样提示。
- **LoRA**（纯音乐 LoRA、制作润色解码器和风格 LoRA）可以叠加在
  任一模型之上。风格 LoRA 和润色解码器在低显存模型上运行无误；
  我们还没有比较它们听起来如何。

我们的建议：如果显卡有足够空间，就用全质量版；如果渲染很慢或
显存不足，就试试低显存版。

**较小的显卡。**对于 6 到 8 GB 的显卡，ComfyUI 有一个**低显存模式**：低显存模型加上 ComfyUI 的
`--lowvram` 开关，队列为空时卸载模型，并在 CPU 上分离分轨。可以在
Windows 安装程序的 Setup 页上选择它，在 Linux 上使用 `--low-vram`，在 Docker 上使用 `sh scripts/fetch-models.sh --low-vram`
（`--no-low-vram` 会把它去掉）。再小的显卡，请使用 yue2.cpp，它的 **Compact**（Q6）和 **Low-VRAM**（Q5）
大小专为 6 GB 和 4 GB 显卡设计：它们能容纳的歌曲较短，方案太长时会告诉你其中多少
能放得下。[docs/ENGINES.md](docs/ENGINES.md) 中有详细说明。

**能在 4 GB 显卡上运行。**使用 yue2.cpp 引擎及其 Low-VRAM 大小（Q5）时，Yeufonic 能在 RTX 30 系列或更新的 4 GB 显卡上制作歌曲、翻唱和纯音乐：歌曲最长约两到三分钟，不能训练 LoRA，歌词草稿和图片来自外部 LLM。我们是在一块限制为可用显存不足 3 GB 的较大显卡上测试的；4 GB 显卡本身预计会更慢。

**与 Mac 对比。**同样的检查（一首完整长度的歌、一首纯音乐和一段 3 分钟录音的翻唱，使用
相同的输入和种子），分别在那台电脑和一台配备 M4 Pro（20 核 GPU，48 GB）的 Mac mini 上运行，每台都用两种引擎，以
实时倍数表示：大于 1 表示音乐生成得比播放还快。同样是单次运行，所以请当作比较来看。

| | RTX 4070 Ti SUPER，ComfyUI | RTX 4070 Ti SUPER，yue2.cpp | M4 Pro，ComfyUI | M4 Pro，yue2.cpp |
|---|---|---|---|---|
| 一首歌 | 1.35x | 2.4x | 0.51x | 0.46x |
| 一首纯音乐 | 0.86x | 1.0x | 0.43x | 0.53x |
| 一首翻唱 | 1.9x | 2.9x | 0.47x | 0.44x |

配备 24 GB 内存的基础款 M4 生成这首歌约为 0.2x。其余内容见 [yeufonic.com/macos](https://yeufonic.com/macos/)。

<a id="choosing-an-engine"></a>
## 选择引擎

YuE2 运行在两种引擎之一上，在安装时选择。**ComfyUI** 是默认引擎，能完成本页上的
所有事情。**yue2.cpp** 是一个较小的原生引擎，适合显存较少的显卡：它能制作歌曲、
翻唱和纯音乐，配合附加组件还能在你的电脑上起草歌词和绘制版本图片，但它不能
训练 LoRA。[docs/ENGINES.md](docs/ENGINES.md) 中有一张表格，说明每种引擎能做什么、
如何选择以及如何切换：在 Windows 安装程序的 Setup 页上，或使用 Docker
（`sh scripts/fetch-models.sh --cpp`）。

<a id="quick-start"></a>
## 快速开始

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
# sh scripts/fetch-models.sh --videos     # 另加音乐视频模型 LTX-2.5（40 GB，仅限 ComfyUI）
# sh scripts/fetch-models.sh --demos      # also the Starter Pack demo library (1.7 GB: takes, artwork, mastering, voice & LoRAs)
# sh scripts/fetch-models.sh --demos --reinstall   # the Starter Pack again: brings back demo takes deleted or in Trash
docker compose up -d --build
```

然后打开 <http://localhost:8090>。

使用 ComfyUI 时，引擎自己的 ComfyUI 页面位于 <http://localhost:8189>（在 Windows 上是 <http://localhost:8188>），
只能在本机访问，且没有登录。它和应用使用的是同一个引擎和 GPU：在那里运行的任务
会在应用的队列中显示为来自外部，并会挡住应用自己的任务；它的 History 显示
应用发送过的每一个图。指南中有更多说明。使用 yue2.cpp 时，同一个地址是 yue2.cpp 自己的测试页。

<a id="build-options"></a>
### 构建选项

这些需要重新构建，而不是改一个设置。

| 构建参数 | 默认值 | 作用 |
|---|---|---|
| `WITH_TRAINER` | `1` | 用于 **engine** 服务。构建时包含 LoRA 训练器；`0` 则不包含，并隐藏“语料库”。见上文“训练 LoRA” |
| `YUE2_TRAINER_REF` | 固定的提交 | 如果包含训练器，使用 ComfyUI-YuE2-Trainer 的哪个提交 |
| `COMFYUI_REF` | 固定的提交 | 引擎基于 ComfyUI 的哪个提交构建。它落后了多少，见“参与贡献” |
| `TORCH_CUDA` | `cu130` | 用于 **engine** 服务：PyTorch 的 CUDA 构建。`cu130` 需要支持 CUDA 13.0 的驱动；`cu128` 可在较旧的驱动上运行，但低显存模型和 Gemma 会慢很多。从 `.env` 读取（`TORCH_CUDA=cu128`），所以更新永远不会改变它 |
| `CUDA_ARCHITECTURES` | 所有近期显卡 | 仅当 yue2.cpp 的两个服务器在本地构建而不是下载现成的时（`YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp`）：为哪几代 NVIDIA GPU 构建。脚本会在 `.env` 中把 `YUE2CPP_CUDA_ARCH` 设为本机显卡（RTX 40 为 `89`），这比为所有显卡构建快得多 |
| `YUE2CPP_REF` | 固定的提交 | 用于在本地构建的 **engine-cpp** 镜像：构建 yue2.cpp 的哪个提交，并应用 `engine-cpp/patches` 中的补丁 |

它们在 `compose.yml` 的 `build: args:` 下设置，或在命令行中传入：

```sh
docker compose build --build-arg WITH_TRAINER=0 engine
```

下载脚本还会创建 `data/` 和 `engine-state/output/`。请让它来创建，而不是留给
Docker：Docker 为挂载创建的文件夹属于 root，应用就无法在那里写入
资料库。在 Linux 上，它还会把你的用户 ID 和组 ID 作为 `APP_UID` 和
`APP_GID` 写进 `.env`，应用会以它们的身份运行，所以它写入的文件归你所有。没有它们时，它以
1000:1000 运行。要手动设置，请把你的 `id -u` 和 `id -g` 写进 `.env`：

```sh
APP_UID=1000
APP_GID=1000
```

应用发布在 8090 端口。要使用其他端口，请在同一个 `.env` 中设置 `APP_PORT`，例如
`APP_PORT=8095`；引擎启动时显示的地址也会随之改变。

在有这些设置之前的安装是以 1000:1000 写入文件的。设置之后，把这些
文件交给你的用户和组，然后运行 `docker compose up -d`：

```sh
sudo chown -R "$(id -u):$(id -g)" data engine-state/output
```

这些模型是 YuE2（方案和渲染）、SheetSage2（转录）、Gemma 4 E4B（歌词草稿）、
YuE2 纯音乐 LoRA，以及 Realaudio 解码器 LoRA 和分词器头；使用 `--pictures` 时，
还有 FLUX.2 klein 4B 及其文本编码器和 VAE；使用 `--fibo` 时，还有 FIBO 2.0 及其 turbo 附加组件、
文本编码器和 VAE（仅限 ComfyUI，CC BY-NC 4.0）；使用 `--loras` 时，还有风格 LoRA。之后再下载的模型，引擎会立即识别：
无需重启。

只发布在 localhost 上，而且**没有登录**：任何能访问该端口的人都能使用
应用。要从其他机器访问，请把它放在需要身份验证的服务后面，并把你使用的
名称或地址加到 compose.yml 的 `ALLOWED_HOSTS` 中，否则应用会拒绝请求。见下文
“其他运行方式”。

<a id="windows-with-docker-desktop"></a>
### 带 Docker Desktop 的 Windows

Docker Desktop 在与 WSL 本身相同的 WSL2 Linux 系统中运行容器，所以应用的运行方式
相同。但周边的设置需要注意：

1. **使用 WSL 2 引擎。**在 Docker Desktop 中，*Settings → General → Use the WSL 2 based engine*
   必须开启。较旧的 Hyper-V 引擎无法访问 GPU。
2. **为你的发行版开启 WSL 集成**，在 *Settings → Resources → WSL
   Integration* 中，然后打开一个新终端。没有它，WSL 终端中的 `docker` 就看不到
   Desktop 的守护进程。如果 WSL 内也装了 Docker，`docker info --format
   '{{.OperatingSystem}}'` 会告诉你正在和哪一个通信：Docker Desktop 会显示自己的名称，
   另一个则显示发行版名称。
3. **安装最新的 Windows 版 NVIDIA 驱动。**它包含 WSL 支持；Linux 内部无需安装
   任何东西。用 `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` 检查，
   它应该会显示显卡，并在顶部显示 `CUDA Version: 13.0` 或更高（如果不是，请见“系统要求”）。
4. **给 WSL 足够的内存。**它的内存上限只是电脑内存的一部分：一次渲染需要约
   14 GB，而 **LoRA 训练需要 32 GB**（这样引擎才能把 11.5 GB 的 YuE2 权重
   和训练缓存暂存在主机内存中，而不会被 Linux 内核因内存不足杀掉容器）。创建
   `%UserProfile%\.wslconfig`，内容为：

   ```ini
   [wsl2]
   memory=32GB
   ```

   渲染至少设为 14 GB，LoRA 训练设为 32 GB（最多为你的内存减去 2 GB），
   然后运行 `wsl --shutdown` 并重新启动 Docker Desktop。
5. **在 WSL 内克隆，而不是在 C: 盘上。**打开一个 WSL 终端（通常是 Store 中的 Ubuntu），
   在那里执行快速开始的步骤。克隆在 `C:\` 上也能用，但 19 GB 的模型和资料库
   就要经过一座缓慢的桥进入 Linux，而且 SQLite 的锁在跨桥时也不那么可靠。
6. **在那个 WSL 终端中运行下载脚本**，或者在 Git Bash 中运行。PowerShell 和命令提示符
   无法运行 `sh`。

仓库强制使用 Unix 换行符，所以在 Windows 上克隆的脚本仍可运行。如果
`sh scripts/fetch-models.sh` 仍然报告 `$'\r': command not found`，说明克隆时用了
覆盖它的设置：请在 WSL 终端中重新克隆。

<a id="updating"></a>
## 更新

```sh
git pull
docker compose up -d --build
```

在 Docker Desktop（Windows）上，请在 WSL 终端中、Yeufonic 文件夹内运行。先确认
`docker info --format '{{.OperatingSystem}}'` 显示的是 *Docker Desktop*。如果它显示的是你的 Linux 发行版，
说明 `docker` 正在和另一个引擎通信，更新会在那里重新构建。

数据库会在第一次启动时自动迁移。请阅读发布说明，看看是否有需要手动
处理的事情，例如 `compose.yml` 中的新设置。

要更改引擎、模型大小或附加组件，请运行 `sh scripts/fetch-models.sh` 并加上要更改的内容（它的 `--help` 会列出
选项），然后运行 `docker compose up -d --build`。Windows、原生 Linux 和 Mac：见
[安装、更新、更改](#install-update-change)。

<a id="moving-from-yue2-studio"></a>
## 从 YuE2 Studio 迁移

Yeufonic 就是改了名的 YuE2 Studio，所以你的资料库、设置、LoRA 和模型都会原样
迁移过来。

**在 Windows 上，**运行 Yeufonic 安装程序。它会找到 YuE2 Studio 并就地更新，
保留在它自己的文件夹中，并把它的快捷方式和“应用”列表条目替换为 Yeufonic 的。除了有变化的部分，
什么都不会重新下载。

**使用 Docker 时，**把 Yeufonic 克隆到你的 YuE2 Studio 文件夹旁边，然后把你的东西移过去：

```sh
cd YuE2gen-studio && docker compose down && cd ..
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/migrate-from-yue2studio.sh ../YuE2gen-studio
docker compose up
```

脚本会移动 `data/`、`models/`、`engine-state/` 和你的 `compose.override.yml`。它会复用
引擎镜像，而不是重新构建。Yeufonic 带着你的资料库启动之后，
就可以删除 YuE2 Studio 文件夹了。

<a id="using-it"></a>
## 使用方法

**[用户指南](app/static/guides/zh-CN.md)**涵盖了应用的全部功能，按你想做的事情
来组织：写歌、翻唱录音、纯音乐、音色、风格
LoRA、分轨、资料库，以及出问题时该怎么办。

它也在应用内，位于左上角的菜单中，或者在
<http://localhost:8090/guide>——在那里它最有用，因为触发词和 LoRA
强度正是你在编辑器中工作时需要的东西。

它是如何构建的——两个容器、应用如何驱动 ComfyUI、YuE2 在其中做什么、
LLM 和 API，并附有图示——见 **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**。

<a id="settings"></a>
## 设置

按左上角的 **Yeufonic**。设置保存在服务器上，所以无论你用哪个浏览器
都会跟着你，重新构建后也不会丢失。

| 设置 | 作用 |
|---|---|
| 输出音频格式 | FLAC（默认）、WAV，或 320 kbps 的 MP3。这是分轨最初使用的格式；分轨可以在当时选择其他格式。版本的**保存**会从它上次保存的格式开始 |
| 语言 | 应用文字的语言：浏览器的语言（默认，取十五种中最接近的一种），或 English (US)、English (UK)、简体中文、繁體中文、日本語、한국어、Deutsch、Nederlands、Français、Italiano、Русский、Español (España)、Español (Latinoamérica)、Português (Brasil) 或 Português (Portugal) 之一。翻译由机器完成。你的标题、风格和歌词会保持你写的样子。指南在已翻译的语言中会跟随所选语言，同样是机器翻译。更改语言时页面会重新加载 |
| 主题 | 录音棚（暖色调深色，默认）、深色、浅色、跟随电脑（随系统为深色或浅色）或高对比度 |
| 界面风格 | 录音棚石板（默认）：编辑器的三栏各有自己的颜色，“语料库”和“音色”以卡片显示，带筛选框、显示每个语料库所含歌曲的条形图，并为每个音色标明来源。经典则保留以前的外观。两者都可以搭配任何主题 |
| 标准化到 | 标准化后的版本有多响：−16、−14（默认）或 −11 LUFS |
| MCP 服务器 | 默认关闭。打开后，这台电脑上的 AI 代理就可以使用 Yeufonic：见[从 AI 代理使用 Yeufonic](app/static/guides/zh-CN.md#%E4%BB%8E-ai-%E6%99%BA%E8%83%BD%E4%BD%93%E4%BD%BF%E7%94%A8-yeufonicmcp-using-yeufonic-from-an-ai-agent-mcp) |
| 分轨分离模型 | 每次运行最初使用哪个模型 |
| 用 GPU 处理分轨和歌词 | 默认开启。引擎有 Demucs 和 Whisper 时，人声分离和歌词识别会在引擎的 GPU 上进行，与渲染一起在队列中排队；关闭时或训练 LoRA 期间，由 CPU 处理。使用 yue2.cpp 时总是由 CPU 处理 |
| 分轨保存文件夹 | 分轨写入的位置。它必须位于数据文件夹内 |
| 版本图片 | 在有东西能绘制时默认开启：安装时选择的 FLUX.2 klein，或者其服务商提供图像模型的外部 LLM。**Drawn by** 在两者之间选择（优先本机，因为不花钱），**Described by** 选择由谁根据版本的标题、风格和歌词撰写图像提示词，包括**美术风格**，以及（如果你愿意）引导它的**你自己的提示词**（默认是安装了 Gemma 时本机上的 Gemma，否则是不经 LLM 由版本本身生成；或者外部 LLM），**Image model** 则选择绘图时由服务商的哪个模型来画。**Only when asked** 不会自动生成图片，但仍可以为任何版本生成一张；没有东西能绘图时显示 **No pictures**，并说明如何获得图片 |
| 外部 LLM 和歌词 | 选择使用 GPU 上的本地 Gemma，还是外部 OpenAI 兼容 API 来起草歌词、分析语料库和转录音频。可避免占用 GPU 显存。如果可以，推荐使用不计费的 API（例如 Google Gemini 的免费层级），以免产生使用费用 |
| 存储 | 打开“存储”窗口（见下文）。它还包含三项设置：**训练检查点**，默认保留，或在训练结束时删除；**语料库歌曲的工作副本**，默认在歌曲分析结束时删除；以及**训练集**，默认保留，或在训练结束时删除 |

设置表单由服务器上的规格生成，所以新增一项设置只需改动
服务器端。

<a id="storage"></a>
### 存储

语料库会占用大量空间，其中有些以后不再需要。**设置 → 存储**会显示空间
用在了哪里（版本、语料库、录音、分轨、音色、LoRA、模型、引擎的文件夹），以及每个语料库
包含什么。在这上面，它会列出可以**归还**的空间：Yeufonic 在过程中生成、之后还能重新生成的
文件。每一项都会说明它是什么、删除它有什么代价，在你勾选并
确认之前什么都不会删除。它能列出的有：

- **分析歌曲时生成的工作副本。**供引擎读取的副本（去掉标签的歌曲、
  给转录器用的加了静音填充的副本、用于风格分析的短片段）。删除它们没有任何代价；
  如果再次分析这首歌，它们会被重新生成。
- **已经上传到引擎的副本**，以及引擎中已完成训练集的副本。删除它们
  你同样不会察觉。
- **语料库的训练集。**它的歌曲重新写成无损 FLAC，比原始文件更大。
  用它训练出的 LoRA 不受影响，仍留在风格 LoRA 列表中；只有再次训练这个语料库时
  才需要训练集，所以你要先按**导出训练集**重新生成它，这需要几分钟。
- **语料库的训练检查点。**训练过程中保存的各个阶段。每一个都是
  风格 LoRA 列表中的一个条目，可以选来生成新版本。删除后，这些条目会从列表中消失，再也
  不能选择；完成的 LoRA 仍会保留并继续工作。
- **保存为 WAV 的分离人声。**现在分析的歌曲会把分离出的人声保存为 FLAC，同样的
  音频只占大约一半空间。**转换为 FLAC** 按钮会对你已有的 WAV 做同样的事：它
  逐个转换，检查 FLAC 解码后的音频是否完全相同，确认后才删除 WAV
  （检查不通过的保持原样）。它在后台运行，可以随时停止。
- <strong>音乐视频的工作文件。</strong>每个镜头都保留在已完成的视频旁边，以便单独重做。视频本身在下方有自己的列表<strong>音乐视频</strong>：所有版本的所有视频及其大小，可以一次移除多个，或只移除它们的镜头。完成的视频只有在你移除时才会消失。
- **音色学习过的素材。**每首歌分离出的人声，以及录制的音色训练所用的片段，保留下来
  以便在音色页面上收听。音色本身并不需要它们；它自己的录音不会被动到。

你的版本、你的歌曲、你的录音、完成的 LoRA 和模型永远不会被列为可删除项。正在训练、导出或分析的语料库会显示出来，但在
完成之前不能动它。这个窗口还可以让你选择**自动**清理哪些内容：工作
副本会在每首歌分析结束时删除（默认开启，因为之后不会再读取它们），你还可以
在训练结束时删除训练集、在训练结束时删除检查点，以及在音色训练完成后删除它
学习过的素材（默认都关闭）。使用资料库中录音的音色会指向那段录音，
而不是保留一份副本。

Docker 把自己的镜像和构建缓存保存在项目之外，所以“存储”窗口不包括它们；
`docker system df` 会显示它们占用了多少空间。

<a id="things-worth-knowing-about-yue2"></a>
## 关于 YuE2 值得了解的事

- **两个节点都必须处于 `full` 模式才能保留和弦进行。**SheetSage2 的 `melody` 模式
  会去掉和弦符号，然后 YuE2 会自己编和声。只有当你
  希望伴奏自由地跟随新风格时，`melody` 才更好。
- **歌词框中的方括号标签会引导模型，但不会被唱出来。**`[Genre: ...]` 和
  `[Chorus: bigger]` 会进入条件输入。实测：加上 `[Genre: Indie Folk, Chamber
  Pop]` 让一个方案从 E 小调变成了降 E 调，和弦也变了，而旋律并没有为标签的音节
  增加音符。
- **改一个词就会改变旋律。**规划器在写下一个音符之前会读完全部歌词，
  所以同一个种子只有在歌词相同时才会给出相同的方案。要保留旋律，请用新歌词演唱它的乐谱，
  而不是写一个新方案。
- **时长是上限，不是目标。**`max_duration` 会截断；它从不拉长。真正的
  长度来自乐谱：小节数 x 每小节拍数 x 60 / 速度，在六个版本中对成品渲染的预测
  误差约在 5% 以内。应用会在乐谱下方显示这个估计值。
- **乐谱生成器很乐意把四个小节循环一整首歌。**用*和声*调整和弦，
  用*方案多样性*调整旋律和结构，或者手动修正和声。
- **方案多样性主要就是重复惩罚。**它会压制每一个最近用过的 token，
  和弦和旋律音符都一样。temperature 在 0.55 到 1.0 之间影响不大。仅对
  方案进行测量（每档 8 个，两首虚构的歌）：
  - **从平静到大胆：**和弦词汇增加到约三倍，而旋律保持在两个
    八度以内。
  - **惩罚值为 1.08 时**，旋律跨度可达五个八度，并在段落之间跳换音区，因此*古怪*和*狂野*
    都使用更低的值。
  - **一道约束让更自由的档位仍然可以演唱**（使用 ComfyUI 时）：规划器会更少在歌曲中途更换拍号，更少写出超过两个八度
    或音区很低的人声，以及重升、重降记号。
  - **太多会破坏乐谱：**声部标题也是 token。旧版的*狂野*（temperature
    1.25，惩罚值 1.18）让 6 个测试方案全部损坏。

  确实生成了无法读取的方案时（没有人声声部、一行跨越好几个八度、
  拍号不停变化、整首歌没有任何演唱，或者方案长达好几分钟），会用新种子再写一次。如果仍然失败，就会被标记为
  失败并注明原因，而不会被保存和渲染。
- **模型有它们自己的许可**，与本代码分开。见下文“许可”。

<a id="layout"></a>
## 目录结构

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
## 文件存放位置

数据文件夹按内容来给东西命名，所以不借助数据库也能看懂。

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

文件夹名以版本的 ID 结尾，这样两个同名的版本不会混在一起。
`take.json` 保存着种子和卡片上显示的日期，所以从资料库中复制出来的文件夹
仍然能说明它的来历。

<a id="backups"></a>
## 备份

所有重要的东西都在 `data/` 下：上传的源文件、渲染出的版本、分轨
和数据库。复制这个文件夹，你就有了整个资料库。乐谱和设置保存在
数据库中，所以可以据此重现一个版本。

`data/tmp/` 和 `data/models/` 可以不备份：一个在启动时会被清空，另一个会重新
下载。`*.peaks.json` 文件也可以不备份，它们会在播放版本时重建；录音旁边的
`*.vocals.flac` 也一样，下次提取歌词时会重新分离。请在应用停止时
复制数据库，或者使用 `sqlite3 data/yue2.sqlite ".backup backup.sqlite"`，这样副本
才是一致的。

<a id="other-ways-to-run-it"></a>
## 其他运行方式

应用和引擎是通过 HTTP 和 WebSocket 通信的独立服务，所以它们不必
放在同一台机器上。唯一要紧的设置是 `ENGINE_URL`（yue2.cpp 还要加上 `ENGINE_KIND=yue2cpp`）。

- **单台机器**（本文件）：最简单，也是快速开始所用的方式。
- **应用在 NAS 上，引擎在 GPU 机器上**：让资料库和界面始终在线，即使
  渲染机器在休眠。应用使用 `compose.split.yml`。在 GPU 机器上，把引擎的端口
  发布到局域网而不是 127.0.0.1，并把 `ENGINE_URL` 指向它。把
  `ALLOWED_HOSTS` 设为你访问 NAS 时用的名称。
- **Windows 上的 Docker Desktop**：可以使用，需要上文*带 Docker Desktop 的 Windows*中的
  设置。它把端口发布到 Windows 主机上，所以只要 `ALLOWED_HOSTS` 中列出了其他设备，
  它们就能访问界面。
- **原生 Linux，不用容器**：`.run` 安装程序（见[安装、更新、更改](#install-update-change)）。
  或者从检出的代码手动运行：
  安装带 YuE2 节点的 ComfyUI，或者用 `engine-cpp/patches` 中的补丁构建 yue2.cpp 的服务器
  并设置 `ENGINE_KIND=yue2cpp`，然后把 `ENGINE_URL` 指向它。安装
  `requirements.txt`、ffmpeg 和 demucs，然后在仓库中用
  `DATA_DIR=./data VERSION_FILE=./VERSION uvicorn app.main:app --port 8090` 运行应用。没有这两个
  变量时，应用会去找 `/data`，并把版本显示为未知。

无论你选哪种，应用每两秒检查一次引擎，没有引擎也能启动。缺少的
节点或模型会显示在页眉中，而不是让渲染失败。

<a id="environment-variables"></a>
## 环境变量

这些设置不在应用的设置面板中。使用 Docker 时，把它们加到 `compose.override.yml` 中
**app** 服务的 `environment:` 下（更新永远不会覆盖这个文件），然后重启。
最简单的起点是示例文件，其中下面的每项设置都已注释掉，每项都有一行
说明，还有挂载你的音乐的示例：

```sh
cp compose.override.yml.example compose.override.yml
```

然后取消注释你需要的设置。单独一项设置看起来是这样的：

```yaml
services:
  app:
    environment:
      TRAIN_MIN_STEPS: "600"
```

这些值只在启动时读取一次。

**在 Windows 上，不用 Docker 时，**它们就是普通的 Windows 环境变量：

1. 退出 Yeufonic：右键单击时钟旁边的图标，选择 **Quit**。关闭窗口并不会让它停止运行。
2. 打开“开始”，输入 *环境变量*，然后选择**编辑账户的环境变量**。
3. 在*用户变量*下按**新建**。输入名称，例如 `TRAIN_MIN_STEPS`，以及
   值，例如 `600`，然后按两次**确定**。
4. 从开始菜单或桌面重新启动 Yeufonic。

或者在 PowerShell 中运行 `setx TRAIN_MIN_STEPS 600`，然后启动 Yeufonic。要恢复默认值，
删除这个变量即可。Windows 安装会自行设置资料库文件夹、可以用来建立语料库的
文件夹以及端口：请改在它的 `settings.ini` 中更改这些（见
[在 Windows 上，无需 Docker](#on-windows-without-docker)）。`ENGINE_URL`、`ENGINE_OUTPUT_DIR` 和
`TRAINING_ENABLED` 在那里是固定的。

<a id="the-app"></a>
### 应用

| 变量 | 默认值 | 作用 |
|---|---|---|
| `IMPORT_ROOTS` | `/import` | 可以用来建立语料库的文件夹，用逗号分隔，填写容器内的路径。每个都需要一个只读卷挂载；`compose.override.yml.example` 中有示例。`./data/corpus` 总是可用 |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,::1` | 可以用来访问页面的主机名。发布端口时，请加上局域网名称或地址；`*` 会关闭这项检查 |
| `ENGINE_URL` | `http://127.0.0.1:8188` | 引擎的应答地址。引擎运行在另一台机器上时请修改它 |
| `ENGINE_KIND` | `comfyui` | 那是哪种引擎：`comfyui`，或者 yue2.cpp 服务器对应的 `yue2cpp`（`compose.cpp.yml` 会设置它）。见“选择引擎” |
| `PICTURES_URL` | 未设置 | 使用 yue2.cpp 时，stable-diffusion.cpp 服务器的应答地址（`compose.cpp.yml` 会设置它）。未设置时，不会在本机上绘制图片 |
| `GEMMA_URL`, `GEMMA_MODEL` | 未设置，`gemma4:e4b-it-qat` | 使用 yue2.cpp 时，提供 Gemma 的 Ollama 的应答地址，以及使用哪个模型（`compose.cpp.yml` 会设置地址）。未设置时，Gemma 的功能关闭 |
| `ENGINE_OUTPUT_DIR` | 未设置 | 引擎的输出文件夹，挂载到应用中。应用取得副本后，渲染结果会从中删除 |
| `MAX_UPLOAD_MB` | `2048` | 可上传录音的最大大小，单位为 MB。引擎有自己的上限，即 engine 服务上的 `ENGINE_MAX_UPLOAD_MB`，设为相同的数值：两者要一起调高 |
| `STEMS_ON_GPU` | `1` | `0` 会让分轨、人声分离和歌词识别始终在 CPU 上进行，无论设置中怎么选 |
| `STEMS_THREADS` | CPU 数量的一半 | CPU 上分离时使用的 torch 线程数 |
| `STEMS_JOBS` | 4，或 CPU 数量的四分之一 | 同时处理的 demucs 片段数。一个约占用 1.8 GB，速度为 2.5 倍实时；四个占用 3.7 GB，速度为 3.6 倍。拆分部署的 2 GB 上限需要把它设为 1，或者调高上限 |
| `WEAK_RENDER_DB` | `-24` | 平均电平（dB），低于它的版本会被标记为 *Weak render* |
| `DEFAULT_CAP` | `360` | 新版本初始使用的时长上限，单位为秒（10 到 900），直到设置中的**新版本的时长上限**被修改为止。规划好的版本，其上限仍会提高以容纳更长的方案 |
| `PEAK_GUARD` | `1` | 引擎带有峰值保护时，峰值会削波的渲染会在保存前把那些峰值附近的音量调低。`0` 不使用它 |
| `PEAK_CEILING_DB` | `-0.5` | 开启保护时峰值允许达到的最高电平，以低于满刻度的 dB 表示 |
| `YUE2_CHECKPOINT` | 未设置 | 应用向引擎请求哪个 YuE2 模型：`bf16`、`int8` 或一个文件名。未设置时，如果安装了全质量模型就使用它，否则使用低显存模型。写进 `.env`（`YUE2_CHECKPOINT=int8`）或 `compose.override.yml`。见“选择模型大小” |
| `UNLOAD_WHEN_IDLE` | `auto` | 没有更多 GPU 任务等待时，是否要求引擎卸载模型。`auto` 在任何 GPU 上生成版本图片后都会卸载（除非接下来还有图片），这样 FLUX.2 klein 就不会一直占着显存，影响歌曲、应用的分轨和其他程序；在 GPU 与电脑共用内存的 Mac 上，则在 GPU 任务全部完成时卸载。`1` 表示任务全部完成时都卸载，`0` 表示从不卸载，生成图片后也不卸载。下一个任务会重新加载模型。写进 `.env`（`UNLOAD_WHEN_IDLE=1`） |
| `VOICE_URL` | `compose.yml` 中为 `http://voice:8190` | 音色服务的应答地址，用于录制的音色。它只在 `.env` 中有 `COMPOSE_PROFILES=voice` 时运行；它没有应答时，应用会隐藏录制的音色。见“录制的音色” |
| `VOICE_WARM` | `1`（音色服务自己的设置） | 音色服务在自己的进程中分离并演唱版本的人声，该进程在版本之间保持加载。`0` 会像 0.0.73 之前那样，把每次都作为独立脚本运行：更慢，而且版本之间不会有任何音色服务的内容留在内存中 |
| `VOICE_KEEP_PARTS` | `1` | 把用音色演唱的版本混音时的两半（用该音色演唱的人声和它下面的伴奏）保存在版本音频旁边的 `voice` 文件夹中（`vocal.flac`、`backing.flac`；24 位，两者合起来就是完成的版本），以便母带机架的人声总线可以实时塑形人声并平衡音量。设为 `0` 可在混音后丢弃它们，或在设置 → 存储中清理现有文件夹 |
| `TRAINING_ENABLED` | `1` | 语料库和 LoRA 训练；`0` 会把它们从应用中去掉。训练还需要引擎上的 `WITH_TRAINER`。见“训练 LoRA” |
| `DATA_DIR` | `/data` | 资料库。只有在不用容器运行时才需要 |

<a id="training"></a>
### 训练

一次训练跑多久、能学到多少。一**步**用两首歌训练；一**轮**表示
语料库中的每首歌都被看过一次。训练越久，越贴近语料库，过了某个点就会
照抄它，而不是学习它的风格。检查点会被保留，所以训练过头的运行可以用
**检查点**回听较早的步数。

| 变量 | 默认值 | 作用 |
|---|---|---|
| `TRAIN_MIN_STEPS` | `500` | 一次训练最少的步数。小语料库需要这个下限：14 首歌跑十轮只有 150 步 |
| `TRAIN_PASSES` | `10` | 每首歌的训练轮数。语料库大到步数超过下限时会使用它：60 首歌得到 600 步 |
| `TRAIN_STEPS` | 未设置 | 每次训练固定的步数，取代上面两项 |
| `TRAIN_CHECKPOINT_EVERY` | `50` | 一次训练保存检查点的间隔步数 |
| `TRAIN_MAX_MINUTES` | `auto` | 每首歌从开头起用于训练的长度，单位为分钟。`auto` 会在导出语料库和开始训练时根据显卡的可用显存算出这个值，并且永远不低于 3.5、不高于 6、不超过最长的歌：在 16 GB 显卡上约为 5.5。准备训练用的歌曲时会把整首歌放在 GPU 上，所以如果显存不足，请设一个更小的数（例如 `3.5`）。“日志”窗口会显示选择的值 |
| `TRAIN_MAX_TOKENS` | `auto` | 规划器的上下文：它把每首歌作为一个序列完整地学习，并跳过任何太长的歌。`auto` 会按截断后最长的歌来确定大小（至少 8192，最多 16384）；填一个数字则固定它。它本身代价不大：时间和显存取决于歌曲的实际长度 |
| `TRAIN_RANK_PLANNER` | `64` | 决定旋律和结构的规划器那一半能容纳多少内容。越高能捕捉越多，但文件更大，也更容易过拟合 |
| `TRAIN_RANK_DECODER` | `32` | 音色那一半的同类设置 |
| `TRAIN_DECODER_STEPS` | `1000` | 音色那一半的步数，与语料库大小无关 |

<a id="troubleshooting"></a>
## 故障排除

| 症状 | 原因 | 解决方法 |
|---|---|---|
| 页眉显示*引擎离线* | 引擎容器没有运行 | `docker compose up -d engine`，然后查看 `docker compose logs engine`（使用 yue2.cpp 时服务名是 `engine-cpp`） |
| 页眉显示 *Engine can't start: driver too old* | NVIDIA 驱动不支持引擎所需的 CUDA 13.0 | 更新驱动，或把 `TORCH_CUDA=cu128` 写进 `.env` 并运行 `docker compose up -d --build` |
| 页眉显示缺少某个节点 | ComfyUI 更新后某个节点改了名（仅限 ComfyUI） | 对照 `/object_info` 检查 `app/templates/*.json` |
| torchaudio 无法加载其扩展 | torch、torchvision 和 torchaudio 的版本不匹配 | 在两个 Dockerfile 中它们是一起固定版本的；请保持这样 |
| `docker compose build` 卡住且没有输出 | 缺少 buildx 插件 | 为你的 Docker 安装 `docker-buildx` |
| 引擎在运行但看不到 GPU | 容器没有 GPU 访问权限 | `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` 应该会显示显卡 |
| 任务失败，提示 *the GPU ran out of memory* | 有其他程序在使用 GPU、显卡太小，或者歌曲太长 | 关闭其他 GPU 任务、调低时长上限，或者训练时去掉最长的歌；见“系统要求” |
| 任务失败，提示 *the engine stopped during this job* | 引擎崩溃并重启了 | `docker compose logs engine` 会说明原因 |
| 纯音乐模式中**写乐谱方案**是灰色的 | LoRA 不在 `models/loras` 中 | `sh scripts/fetch-models.sh`，然后 `docker compose restart engine`（yue2.cpp 无需重启就能识别） |
| **写歌词**是灰色的 | Gemma 不在 `models/text_encoders` 中；使用 yue2.cpp 时，是它的 Gemma 附加组件没有设置 | `sh scripts/fetch-models.sh`，然后 `docker compose restart engine`；使用 yue2.cpp 时，`sh scripts/fetch-models.sh --cpp --gemma`，然后 `docker compose up -d` |
| **语料库**只列出 LoRA，没有“新建语料库”和训练 | `TRAINING_ENABLED` 为 `0`，或引擎构建时用了 `WITH_TRAINER=0`，或引擎是不能训练的 yue2.cpp：这时“语料库”会列出已安装的风格 LoRA，可以导入、浏览、下载或删除 | 把两者都改回 `1`，如果是第二种情况就重新构建引擎；见上文“训练 LoRA”。要训练，请切换到 ComfyUI |
| 页眉显示缺少检查点 | `models/checkpoints` 中既没有 `yue2_3b_bf16.safetensors` 也没有 `yue2_3b_int8_convrot.safetensors`（ComfyUI；yue2.cpp 没有模型时不会启动，它的日志会说明） | `sh scripts/fetch-models.sh`（使用 yue2.cpp 时加 `--cpp`），然后 `docker compose restart engine` |
| **渲染此乐谱**和**写新方案**是灰色的 | 编辑器中没有任何版本的乐谱 | 在资料库中某个版本上按**乐谱**，或者写一个方案 |
| 应用不断重启，日志显示无法打开数据库 | `data/` 属于 root，因为它是 Docker 创建的 | `sudo chown -R "$(id -u):$(id -g)" data engine-state/output`，并把你的 ID 作为 `APP_UID` 和 `APP_GID` 写进 `.env` |
| 页面显示 *This host name is not allowed* | 你用的名称不在 `ALLOWED_HOSTS` 中 | 把那个名称或地址加到 compose.yml 的 `ALLOWED_HOSTS` 中 |
| 和声滑块是灰色的 | 引擎镜像比应用旧，没有 `yue2_harmony` 节点（使用 yue2.cpp 时，是没有和声补丁） | `docker compose up -d --build` |
| 安装程序停止并提示 *Cannot reach https://pypi.org* | 从你的网络访问 Python 的软件包网站被阻断或非常慢 | 按 **Retry**；如果一直失败，请在运行安装程序之前把环境变量 `PIP_INDEX_URL` 设为一个 PyPI 镜像（在 Windows 上，在*编辑系统环境变量*中设置），原生安装程序就会从它获取 Python 软件包 |
| 中文、日文或韩文显示为空方框 | 浏览器没有相应字体：在 Linux 桌面上很常见 | 安装 Noto CJK 字体（Debian 和 Ubuntu 上是 `fonts-noto-cjk`，Fedora 上是 `google-noto-sans-cjk-fonts`），然后重新加载页面 |

<a id="contributing"></a>
## 参与贡献

想参与开发代码，而不只是运行它？[CONTRIBUTING.md](CONTRIBUTING.md) 中有
分支和测试实例的工作流程、需要运行的检查、引擎版本固定以及如何发布
新版本。

<a id="credits"></a>
## 致谢

- YuE2 由 HKUST M-A-P 开发。权重采用 CC BY-NC 4.0。
- SheetSage2 和 MERT2 由同一团队开发，用于转录。
- [YuE2 纯音乐 LoRA](https://huggingface.co/Mothersuperior/YuE2-instrumental-cot-full-loras)、realaudio
  LoRA 和分词器头，以及训练正则化包，由 Mothersuperior 制作。CC BY-NC 4.0。安装程序从一个未经修改的副本
  [pshields/yue2-mothersuperior-copies](https://huggingface.co/pshields/yue2-mothersuperior-copies) 获取它们，
  并以作者的仓库作为备用。
- Google 的 [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4)，用于歌词草稿（使用 yue2.cpp 时，来自
  [Ollama 的模型库](https://ollama.com/library/gemma4)）。Apache 2.0。
- Black Forest Labs 的 [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8)，以
  Qwen3 4B 作为文本编码器，在选择时用于版本图片。Apache 2.0。
- Lightricks 的 [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5)，用于音乐视频，由你自行添加。LTX-2.x Community License。
- 安装时提供的风格 LoRA，由 becausereasons、storagejuju、atomtanstudio 和 ntc-ai 制作，未经修改地汇集在
  [pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras) 中，其 README 注明了每一个的作者。
  CC BY-NC 4.0。
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) 作为引擎。GPL-3.0。
- ServeurpersoCom 的 [yue2.cpp](https://github.com/ServeurpersoCom/yue2.cpp) 作为另一个引擎，并加上我们的补丁。
  MIT。它的 [YuE2 GGUF 模型](https://huggingface.co/Serveurperso/YuE2-GGUF) 由 Serveurperso 制作，CC BY-NC 4.0，优先
  从一个未经修改的副本 [pshields/yue2-gguf-copies](https://huggingface.co/pshields/yue2-gguf-copies) 获取。
- [Ollama](https://github.com/ollama/ollama)，用于在 yue2.cpp 旁边运行 Gemma。MIT。
- leejet 的 [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp)，用于在 yue2.cpp 旁边绘制版本图片，
  以 Unsloth 的 [GGUF 格式的 Qwen3 4B](https://huggingface.co/unsloth/Qwen3-4B-GGUF) 作为文本编码器。
  MIT；编码器为 Apache 2.0。
- Meta 的 [Demucs](https://github.com/facebookresearch/demucs)，用于分轨。MIT。
- [Applio](https://github.com/IAHispano/Applio)（以及 RVC 架构、Spin-v2/ContentVec/HuBERT 内容编码器、RMVPE 音高跟踪器和 HiFi-GAN/RefineGAN 预训练权重），用于录制音色的训练与转换，原样镜像于 [pshields/yeufonic-voice-models](https://huggingface.co/pshields/yeufonic-voice-models)。MIT。
- KitsuneX07 的 [pymss](https://github.com/KitsuneX07/pymss)，与 RVC 捆绑，以及 viperx 的 BS-Roformer 人声模型
  和 aufr33/viperx 的 Mel-Band RoFormer Karaoke 模型，用于人声分离和卡拉 OK 分轨。MIT。
- Meta AI 的 [MMS-FA](https://github.com/facebookresearch/fairseq/tree/main/examples/mms)（CC BY-NC 4.0），搭配
  Ulf Hermjakob / USC ISI 的 [uroman](https://github.com/isi-nlp/uroman)（Apache 2.0），用于多语言波形歌词对齐。
- [Discogs-EffNet](https://essentia.upf.edu/models.html) 及其分类器，来自 Universitat Pompeu Fabra 的 Music Technology Group，用于听出录音的风格。CC BY-NC-SA 4.0。
- Paul Rosen 和 Gregory Dyke 的 [abcjs](https://github.com/paulrosen/abcjs)，用于五线谱。
  MIT，内置在 `app/static/` 中，因此可以离线使用。

<a id="license--copyright"></a>
## 许可与版权

Copyright (c) 2026 Paul Shields. All rights reserved.

本仓库中的代码依据 [Yeufonic 软件许可协议](LICENSE.md)授权免费用于个人非商业用途。如需商业许可，请联系 yeufonic@paulshields.com。

本软件运行的 AI 模型不属于本仓库；它们直接从各自的创作者处下载，并受各自的许可和使用条款约束（摘要见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)）。你有责任查阅上游模型的条款，并确保对它们的使用以及对生成音频的任何分发或商业化都符合这些许可。
