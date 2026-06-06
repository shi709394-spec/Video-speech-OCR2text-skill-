# 运行说明

## 本包内可直接复用的资源

默认相对路径：

- `../../docs/视频语音OCR提取skill.md`
- `../../models/fw_base_model`
- `../../models/fw_tiny_model`
- `../../README_先看这个.md`
- `../../prompt_直接发给Openclaw.txt`

## 模型选择建议

### `fw_base_model`

适合：

- 正式转写
- 更重视准确率

### `fw_tiny_model`

适合：

- 快速预览
- 机器资源有限

## 依赖认知

这两个模型目录是 `Whisper` 模型文件，不是完整程序。

通常仍需要：

- `faster-whisper` 或兼容 Whisper 的运行环境
- 音频解码能力
- OCR 工具或视觉模型

## 环境不足时的处理原则

如果缺少以下任一能力，必须明确说明：

- 本地 Whisper 运行库
- OCR 工具
- 视觉识别能力
- 视频解码能力

然后再给出最可行的替代方案，而不是直接假设已经成功执行。
