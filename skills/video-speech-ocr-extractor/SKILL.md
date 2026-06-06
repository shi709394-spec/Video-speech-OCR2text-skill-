---
name: video-speech-ocr-extractor
description: This skill should be used when the task is to extract spoken content and on-screen text from local video files, generate speech transcripts, OCR text, and a merged markdown result, especially when a local Whisper model package is available in the working directory.
---

# 视频语音OCR提取skill

## Purpose

对本地视频执行 `视频语音OCR提取skill` 方案：

- 提取语音内容
- 提取画面文字
- 合并整理为标准结果文件

优先复用当前打包目录内的本地模型与方案文档，避免每次重复确认流程。

## When To Use

在出现以下意图时使用本 skill：

- 提取视频语音
- 提取视频字幕
- 提取视频里的所有文字
- 同时做语音转写和 OCR
- 输出 `speech_transcript.txt`、`ocr_text.txt`、`merged_result.md`
- 用户提供了本地视频路径，希望整理成可继续交给其他 AI 使用的文本结果

## Required Inputs

至少收集以下信息：

- 本地视频文件路径

可选信息：

- 输出目录
- 是否保留时间戳
- 是否保留原始片段
- 优先使用 `fw_base_model` 还是 `fw_tiny_model`

## Package Awareness

如果当前 skill 位于本打包目录中，优先识别并使用以下资源：

- 方案文档：`../../docs/视频语音OCR提取skill.md`
- base 模型：`../../models/fw_base_model`
- tiny 模型：`../../models/fw_tiny_model`
- 交付提示词：`../../prompt_直接发给Openclaw.txt`
- 打包说明：`../../README_先看这个.md`

先读取方案文档，再执行处理。

如果需要直接执行脚本，优先使用：

- `scripts/run_b_plan.py`
- `scripts/requirements.txt`

## Workflow

### 1. Validate Inputs

确认：

- 视频文件存在
- 输出目录可写
- 当前环境是否具备语音转写能力
- 当前环境是否具备 OCR 或视觉识别能力

如果缺少关键能力，先明确缺什么，再给出最可行补齐方案。

### 2. Run Speech Transcription

优先顺序：

1. 使用 `../../models/fw_base_model`
2. 若追求速度或资源受限，改用 `../../models/fw_tiny_model`
3. 若当前目录没有本地模型，再退回环境内已有 Whisper 方案

输出目标：

- `speech_transcript.txt`

建议：

- 尽量保留自然断句
- 如可行，保留时间戳或片段边界
- 对明显识别错误可做轻度修正，但不得伪造内容
- 如需快速落地，直接调用 `python scripts/run_b_plan.py --video <视频路径>`

### 3. Run OCR / Visual Text Extraction

提取视频画面中的可见文字，包括：

- 字幕
- 标题
- 封面字
- 角标
- 水印
- 图表标签
- 数字标注

优先策略：

1. 使用当前环境已有 OCR 工具
2. 若无传统 OCR，但有多模态视觉能力，则使用视觉能力完成
3. 若两者都无，则明确说明 OCR 环节无法完成

输出目标：

- `ocr_text.txt`

建议：

- 对重复字幕去重
- 对明显乱码单独标记
- 区分连续字幕与静态页面文字

### 4. Merge Results

将语音转写与 OCR 结果合并成：

- `merged_result.md`

建议结构：

```md
# 视频文字提取结果

## 基本信息
- 视频文件：
- 处理方案：视频语音OCR提取skill（语音 + OCR）

## 一、语音转写
- ...

## 二、画面文字
- ...

## 三、合并整理版
- ...

## 四、存疑内容
- ...
```

### 5. Report Limitations

如果结果不完整，必须明确指出原因，例如：

- 视频无音轨
- 语音噪声太大
- OCR 环境缺失
- 图表文字过小
- 部分内容只能基于推断

## Script Entry

推荐执行方式：

```bash
python scripts/run_b_plan.py --video "D:\path\to\video.mp4"
```

常用参数：

- `--output-dir <目录>`
- `--model base`
- `--model tiny`
- `--timestamps`
- `--ocr-interval-sec 2.0`

脚本默认行为：

- 优先使用本包内的 `fw_base_model`
- 如果 OCR 环境不完整，仍会生成三份结果文件，并在结果里写明限制
- 默认同时输出 `raw_segments.json`

## Output Contract

默认输出以下文件：

- `speech_transcript.txt`
- `ocr_text.txt`
- `merged_result.md`

如果用户要求更强可追溯性，再补：

- `raw_segments.json`

## Quality Rules

始终遵守：

- 明确区分 `口播内容` 与 `画面文字`
- 不把猜测内容当作确定事实
- 保留存疑项
- 优先生成可复用、可继续交给其他 AI 的结果

## Notes

如果需要更详细规范，读取：

- `references/output-spec.md`
- `references/runtime-notes.md`
