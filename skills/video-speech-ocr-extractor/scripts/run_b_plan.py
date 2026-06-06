#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class SpeechSegment:
    start: float
    end: float
    text: str


def has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def package_root() -> Path:
    return Path(__file__).resolve().parents[3]


def default_model_dir(model_name: str) -> Path:
    root = package_root()
    if model_name == "tiny":
        return root / "models" / "fw_tiny_model"
    return root / "models" / "fw_base_model"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="视频语音OCR提取skill 执行脚本：提取视频语音、尝试 OCR，并生成合并结果。"
    )
    parser.add_argument("--video", required=True, help="本地视频文件路径")
    parser.add_argument(
        "--output-dir",
        help="输出目录，默认在视频同级生成 output_视频名",
    )
    parser.add_argument(
        "--model",
        choices=["base", "tiny"],
        default="base",
        help="优先使用的本地 Whisper 模型目录",
    )
    parser.add_argument(
        "--timestamps",
        action="store_true",
        help="在语音结果中保留时间戳",
    )
    parser.add_argument(
        "--ocr-interval-sec",
        type=float,
        default=2.0,
        help="OCR 抽帧间隔秒数，默认 2 秒",
    )
    return parser.parse_args()


def ensure_output_dir(video_path: Path, output_dir_arg: Optional[str]) -> Path:
    if output_dir_arg:
        output_dir = Path(output_dir_arg)
    else:
        output_dir = video_path.parent / f"output_{video_path.stem}"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def transcribe_speech(
    video_path: Path, model_dir: Path, with_timestamps: bool
) -> tuple[str, List[SpeechSegment], List[str]]:
    limitations: List[str] = []
    if not has_module("faster_whisper"):
        limitations.append("缺少 Python 依赖 faster_whisper，未执行语音转写。")
        return "", [], limitations

    try:
        os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
        from faster_whisper import WhisperModel  # type: ignore

        model = WhisperModel(str(model_dir), device="cpu", compute_type="int8")
        segments, _info = model.transcribe(
            str(video_path),
            beam_size=5,
            vad_filter=True,
            language="zh",
        )
        collected: List[SpeechSegment] = []
        lines: List[str] = []
        for seg in segments:
            text = (seg.text or "").strip()
            if not text:
                continue
            item = SpeechSegment(start=float(seg.start), end=float(seg.end), text=text)
            collected.append(item)
            if with_timestamps:
                lines.append(f"[{item.start:.2f}-{item.end:.2f}] {item.text}")
            else:
                lines.append(item.text)
        return "\n".join(lines).strip(), collected, limitations
    except Exception as exc:  # pragma: no cover - defensive fallback
        limitations.append(f"语音转写失败：{exc}")
        return "", [], limitations


def _resolve_tesseract_cmd() -> Optional[str]:
    candidates = [
        shutil.which("tesseract"),
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return str(candidate)
    return None


def run_ocr(video_path: Path, interval_sec: float) -> tuple[str, List[str]]:
    limitations: List[str] = []
    if not has_module("cv2"):
        limitations.append("缺少 Python 依赖 cv2，未执行 OCR 抽帧。")
        return "", limitations
    if not has_module("pytesseract"):
        limitations.append("缺少 Python 依赖 pytesseract，未执行 OCR。")
        return "", limitations

    tesseract_cmd = _resolve_tesseract_cmd()
    if not tesseract_cmd:
        limitations.append("未找到 tesseract 可执行程序，未执行 OCR。")
        return "", limitations

    try:
        import cv2  # type: ignore
        import pytesseract  # type: ignore

        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            limitations.append("视频无法打开，未执行 OCR。")
            return "", limitations

        fps = cap.get(cv2.CAP_PROP_FPS) or 0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if fps <= 0 or frame_count <= 0:
            cap.release()
            limitations.append("无法读取视频帧信息，未执行 OCR。")
            return "", limitations

        step = max(int(fps * max(interval_sec, 0.5)), 1)
        results: List[str] = []
        seen: set[str] = set()
        index = 0
        while index < frame_count:
            cap.set(cv2.CAP_PROP_POS_FRAMES, index)
            ok, frame = cap.read()
            if not ok:
                index += step
                continue
            text = pytesseract.image_to_string(frame, lang="chi_sim+eng").strip()
            normalized = " ".join(text.split())
            if normalized and normalized not in seen:
                seen.add(normalized)
                ts = index / fps
                results.append(f"[{ts:.2f}s] {normalized}")
            index += step
        cap.release()
        return "\n".join(results).strip(), limitations
    except Exception as exc:  # pragma: no cover - defensive fallback
        limitations.append(f"OCR 执行失败：{exc}")
        return "", limitations


def build_merged_markdown(
    video_path: Path,
    model_dir: Path,
    speech_text: str,
    ocr_text: str,
    limitations: List[str],
) -> str:
    speech_lines = speech_text if speech_text else "未提取到语音内容。"
    ocr_lines = ocr_text if ocr_text else "未提取到画面文字。"
    limitation_lines = "\n".join(f"- {item}" for item in limitations) if limitations else "- 无明显限制。"
    return "\n".join(
        [
            "# 视频文字提取结果",
            "",
            "## 基本信息",
            f"- 视频文件：`{video_path}`",
            "- 处理方案：视频语音OCR提取skill（语音 + OCR）",
            f"- 语音模型：`{model_dir}`",
            "",
            "## 一、语音转写",
            speech_lines,
            "",
            "## 二、画面文字",
            ocr_lines,
            "",
            "## 三、合并整理版",
            "- 先以语音转写为主线理解视频内容。",
            "- 再用画面文字补充标题、字幕、角标、图表标签等信息。",
            "- 如语音与画面存在冲突，优先标记为存疑而不是强行合并。",
            "",
            "## 四、存疑内容",
            limitation_lines,
            "",
        ]
    ).strip() + "\n"


def write_outputs(
    output_dir: Path,
    speech_text: str,
    ocr_text: str,
    merged_md: str,
    segments: List[SpeechSegment],
    limitations: List[str],
) -> None:
    (output_dir / "speech_transcript.txt").write_text(
        (speech_text.strip() + "\n") if speech_text else "",
        encoding="utf-8",
    )
    (output_dir / "ocr_text.txt").write_text(
        (ocr_text.strip() + "\n") if ocr_text else "",
        encoding="utf-8",
    )
    (output_dir / "merged_result.md").write_text(merged_md, encoding="utf-8")
    raw = {
        "speech_segments": [asdict(item) for item in segments],
        "limitations": limitations,
    }
    (output_dir / "raw_segments.json").write_text(
        json.dumps(raw, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def main() -> int:
    args = parse_args()
    video_path = Path(args.video).expanduser()
    if not video_path.exists():
        print(f"视频文件不存在：{video_path}", file=sys.stderr)
        return 1

    model_dir = default_model_dir(args.model)
    if not model_dir.exists():
        print(f"模型目录不存在：{model_dir}", file=sys.stderr)
        return 1

    output_dir = ensure_output_dir(video_path, args.output_dir)
    speech_text, segments, speech_limits = transcribe_speech(
        video_path, model_dir, args.timestamps
    )
    ocr_text, ocr_limits = run_ocr(video_path, args.ocr_interval_sec)
    limitations = speech_limits + ocr_limits
    merged_md = build_merged_markdown(
        video_path, model_dir, speech_text, ocr_text, limitations
    )
    write_outputs(output_dir, speech_text, ocr_text, merged_md, segments, limitations)

    print(f"输出目录：{output_dir}")
    print("已生成：speech_transcript.txt, ocr_text.txt, merged_result.md, raw_segments.json")
    if limitations:
        print("限制说明：")
        for item in limitations:
            print(f"- {item}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
