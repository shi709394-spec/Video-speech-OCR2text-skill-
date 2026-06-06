# Openclaw 视频语音OCR提取skill 打包说明

## 这是什么

这是一个可直接打包交给 Openclaw 的 `视频语音OCR提取skill` 目录。

这个 skill 的核心能力是：

- `语音转文字`
- `画面文字 OCR`
- `合并整理输出`

现在这个目录还额外包含一个可执行的 skill 模版：

- `skills/video-speech-ocr-extractor`

---

## 目录内容

### 1. `docs/`

这里面有完整方案说明：

- `视频语音OCR提取skill.md`

这份文档定义了：

- 输入是什么
- 输出要生成哪些文件
- 语音与 OCR 怎么分层
- 最终结果怎么整理

---

### 2. `models/fw_tiny_model/`

这是本地 Whisper 小模型。

用途：

- 语音转文字
- 速度更快
- 精度一般
- 适合快速预转写

---

### 3. `models/fw_base_model/`

这是本地 Whisper 中等级别模型。

---

### 4. `skills/video-speech-ocr-extractor/`

这是 `视频语音OCR提取skill`。

里面包含：

- `SKILL.md`
- `references/`
- `scripts/run_b_plan.py`
- `scripts/requirements.txt`

用途：

- 作为统一入口让 Openclaw 读取和调用
- 在具备 Python 环境时，可直接用脚本执行

用途：

- 语音转文字
- 比 tiny 更准
- 速度比 tiny 慢一些
- 更适合正式转写

---

## 重要说明

这两个 `fw_*_model` 目录，`是模型，不是完整工具`。

也就是说，只有模型文件还不够，还需要有能调用这些模型的程序或 AI 环境，例如：

- `faster-whisper`
- `openai-whisper`
- 其他兼容 Whisper 的运行环境

---

## 完整 skill 还需要什么

除了语音模型，完整 skill 还至少需要下面二选一或组合：

### A. OCR 工具

用于提取画面中的文字，例如：

- `PaddleOCR`
- `Tesseract`
- 云 OCR

### B. 具备视觉能力的多模态 AI

如果 Openclaw 侧已经能看图/看视频帧，也可以直接承担 OCR 这一步。

---

## 最稳妥的理解

这个打包目录已经包含：

- `skill 规范文档`
- `本地语音模型`

但不保证已经包含：

- OCR 引擎二进制
- 所有 Python 依赖
- 现成的一键执行脚本

所以把这个目录交给 Openclaw 时，最好明确告诉它：

- 优先使用本目录下的本地 Whisper 模型做语音转写
- OCR 部分若本地无现成工具，可使用其自身的视觉能力或自行补 OCR 环境

---

## 建议给 Openclaw 的一句话

请先阅读 `docs/视频语音OCR提取skill.md`，再优先使用 `models/fw_base_model` 或 `models/fw_tiny_model` 作为本地语音模型执行 `视频语音OCR提取skill`；如果 OCR 环境缺失，请明确说明并补齐画面文字提取步骤。
