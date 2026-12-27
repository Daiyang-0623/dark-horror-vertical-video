# dark-horror-vertical-video

Antigravity Plugin & Agent Skill for producing vertical (`9:16`, `<= 5 min`) **Dark Cinematic Realism (A24 mood)** horror story videos with English multi-voice narration, synced English + Simplified Chinese bilingual subtitles, pixel-locked A/B differential Codex/GPT visual prompts, fast `uint8` OpenCV SIMD screen VFX, mandatory visual QA, and optional Google Drive archival.

---

## 安装方法 / Installation

### 1. Antigravity CLI（一行命令安装）
```bash
agy plugin install https://github.com/Daiyang-0623/dark-horror-vertical-video
```
安装完成后会自动同步到 Antigravity App 和 CLI，在对话中直接输入 `/dark-horror-vertical-video` 或发送恐怖故事链接即可触发。

### 2. Antigravity App / Web（云端对话）
任选其一：
- **在对话中直接安装**：给你的 Agent 发送：
  > 帮我克隆 `https://github.com/Daiyang-0623/dark-horror-vertical-video` 并把里面的 `skills/dark-horror-vertical-video` 保存为我的 skill
- **手动上传**：下载仓库后，打开左侧 **Plugins > Skills > `+ (Add Skill)`** 上传 `skills/dark-horror-vertical-video/` 文件夹。

---

## 两步工作流 / Two-Step Workflow

1. **第一阶段（给故事 → 拿生图提示词）**
   - 发送 Reddit `r/nosleep` 链接或故事文本，并调用 `/dark-horror-vertical-video`。
   - Agent 会输出完整分镜卡表（**单镜严格 ≤ 20 秒**、总时长 `< 5 分钟`，标出所有同机位 A/B 差分镜头）以及一段**可直接复制给 Codex / GPT 的英文生图提示词**。
2. **第二阶段（回传素材 → 全自动成片）**
   - 分批上传 Codex 生成的 `1080×1920` PNG 素材（保持文件名一致）。
   - Agent 自动完成：素材对齐校验 → 多角色英文配音（`edge-tts`）与环境音效混音 → 高速 `uint8` 渲染与沉浸式屏幕动效 → 关键帧视觉 QA → 输出 MP4、双语 `.srt` 字幕与可选 Google Drive 归档。

---

## 运行环境依赖 / Prerequisites

渲染阶段需要以下工具（Antigravity 云端 Linux 环境已预装大部分，缺失时 Agent 会自动安装）：
- `ffmpeg` / `ffprobe`
- Python 3.10+：`edge-tts`, `opencv-python-headless` (或 `opencv-python`), `pillow`, `numpy`, `scipy`
- 字体：Liberation Serif / Sans / Mono、Noto Serif CJK Bold（`fonts-liberation`, `fonts-noto-cjk`）
- （可选）若需自动归档至 Google Drive，请在 Antigravity 中连接 `gdrive` 插件并指定目标文件夹。

---

## 目录结构 / Structure

```text
.
├── plugin.json
├── README.md
└── skills/
    └── dark-horror-vertical-video/
        ├── SKILL.md
        ├── references/
        │   ├── codex-prompt-template.md
        │   └── render-vfx-specs.md
        └── scripts/
            └── horror_video_lib.py
```

## License

MIT
