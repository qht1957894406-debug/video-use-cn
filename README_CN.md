# video-use-cn - 中文本地方案

## 📢 项目说明

本项目基于 **[browser-use/video-use](https://github.com/browser-use/video-use)** 修改，是其非官方的中文本地化增强版本。

原始项目是一个非常强大的 AI 视频剪辑工具，本项目在其基础上增加了对中文用户更友好的本地部署方案。

## ✨ 本版本新增改进

| 功能 | 官方版 | 本版本 |
|------|--------|--------|
| 语音转录 | 需要 ElevenLabs API Key（付费） | ✅ 本地 OpenAI Whisper，完全免费 |
| 中文支持 | 需要付费 API | ✅ 原生支持 99 种语言，包括中文 |
| 网络依赖 | 需要访问外部 API | ✅ 完全离线可用 |
| 成本 | 按 Token 计费 | ✅ 0 成本 |

## 🚀 核心功能

和官方版完全一致，只是把转录部分本地化了：

- **✂️ 智能剪辑**：自动剪掉填充词、口误、重复、死寂片段
- **🎨 自动调色**：暖色调电影感、中性增强，或自定义 ffmpeg 滤镜链
- **🔊 音频淡入淡出**：每个剪辑点自动加 30ms 过渡，消除爆音
- **📝 自动字幕**：双词大写样式，完全可自定义字体、颜色、位置
- **✨ 动画叠加**：支持 HyperFrames、Remotion、Manim 等
- **🧠 会话记忆**：剪辑进度保存在 project.md，下次可以继续
- **✅ 自我检查**：渲染完成后自动检查每个剪切点

## 🛠️ 快速开始

### 1. 安装依赖

```bash
# 克隆本项目
git clone <你的仓库地址>
cd video-use

# 安装 Python 依赖
uv sync

# 安装 ffmpeg
# Windows: scoop install ffmpeg
# Mac: brew install ffmpeg
# Linux: apt install ffmpeg
```

### 2. 本地转录（无需 API Key）

```bash
# 转录视频（中文）
python helpers/transcribe_whisper.py 你的视频.mp4 --language zh

# 转录视频（自动检测语言）
python helpers/transcribe_whisper.py 你的视频.mp4
```

### 3. 运行测试

```bash
python test_demo.py
```

## 📦 新增文件说明

| 文件 | 说明 |
|------|------|
| `helpers/transcribe_whisper.py` | 本地 Whisper 转录脚本 |
| `test_demo.py` | 本地环境测试和演示脚本 |
| `uv.lock` | Python 依赖锁定文件 |

## 🔗 相关链接

- **官方原版仓库**：[browser-use/video-use](https://github.com/browser-use/video-use)
- **官方网站**：[browser-use.com](https://browser-use.com)

## 📄 许可证

和原项目保持一致，遵循原项目的开源许可证。

## 💡 贡献

欢迎提交 Issue 和 PR 来改进本项目！

---

**本项目仅用于学习和交流，请支持原作者的官方版本 💕**
