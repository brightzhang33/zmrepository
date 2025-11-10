import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple, Union

import click
import requests
from dotenv import load_dotenv

try:
    import replicate  # type: ignore
except Exception:  # pragma: no cover - optional import for type checkers
    replicate = None  # type: ignore


DEFAULT_MODEL = os.environ.get("T2V_MODEL", "tencent/hunyuan-video")
DEFAULT_SECONDS = int(os.environ.get("T2V_SECONDS", "10"))
DEFAULT_NEGATIVE = (
    "nsfw, nude, naked, watermark, text, logo, low quality, blurry, artifacts, "
    "deformed, extra limbs, bad hands, bad anatomy, distorted, glitch"
)

# A bilingual default prompt to improve cross-model effect
DEFAULT_PROMPT_ZH = (
    "一个美女在秋天的树林里沿着蜿蜒的小路慢跑，金色落叶飞舞，阳光穿过树梢，"
    "电影质感，高清真实，浅景深，动态跟拍，唯美，温暖的色调"
)
DEFAULT_PROMPT_EN = (
    "A beautiful woman jogging along a winding path in an autumn forest, golden leaves "
    "fluttering, sunbeams through the trees, cinematic, high quality, shallow depth of field, "
    "dynamic tracking shot, warm tone, gorgeous"
)
DEFAULT_PROMPT = f"{DEFAULT_PROMPT_ZH}. {DEFAULT_PROMPT_EN}."


def ensure_replicate() -> Any:
    if replicate is None:
        raise RuntimeError(
            "The 'replicate' package is not available. Please install dependencies first."
        )
    return replicate


def parse_extra_kv(extra: Tuple[str, ...]) -> Dict[str, Any]:
    params: Dict[str, Any] = {}
    for item in extra:
        if "=" not in item:
            continue
        key, value = item.split("=", 1)
        key = key.strip()
        value = value.strip()
        # try to coerce JSON values when possible
        try:
            value_coerced = json.loads(value)
        except Exception:
            # handle simple ints/floats/bools without quotes
            lowered = value.lower()
            if lowered in {"true", "false"}:
                value_coerced = lowered == "true"
            else:
                # try numeric
                try:
                    if "." in value:
                        value_coerced = float(value)
                    else:
                        value_coerced = int(value)
                except Exception:
                    value_coerced = value
        params[key] = value_coerced
    return params


def is_video_url(s: str) -> bool:
    return bool(
        isinstance(s, str)
        and s.startswith("http")
        and re.search(r"\.(mp4|webm|mov|gif|avi)(\?|$)", s, re.IGNORECASE)
    )


def pick_video_from_output(output: Any) -> Optional[str]:
    # Replicate can return a URL string, a list of URLs, or more complex structures.
    if isinstance(output, str) and output.startswith("http"):
        if is_video_url(output):
            return output
        return output  # try anyway
    if isinstance(output, list):
        for item in output:
            if isinstance(item, str) and item.startswith("http"):
                if is_video_url(item):
                    return item
        # fallback: return first http string
        for item in output:
            if isinstance(item, str) and item.startswith("http"):
                return item
    if isinstance(output, dict):
        # common patterns
        for key in ("video", "file", "url"):
            val = output.get(key)
            if isinstance(val, str) and val.startswith("http"):
                return val
        # nested
        for val in output.values():
            if isinstance(val, str) and val.startswith("http"):
                if is_video_url(val):
                    return val
    return None


def download_file(url: str, dest_path: Path) -> None:
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        chunk = 8192
        downloaded = 0
        with open(dest_path, "wb") as f:
            for data in r.iter_content(chunk):
                if data:
                    f.write(data)
                    downloaded += len(data)
                    # simple progress in-place
                    if total:
                        pct = downloaded * 100 // total
                        sys.stdout.write(f"\rDownloading: {pct}%")
                        sys.stdout.flush()
    sys.stdout.write("\n")


def run_replicate_job(
    model: str,
    prompt: str,
    seconds: Optional[int] = None,
    negative_prompt: Optional[str] = None,
    extras: Optional[Dict[str, Any]] = None,
) -> Any:
    rep = ensure_replicate()
    token = os.getenv("REPLICATE_API_TOKEN")
    if not token:
        raise RuntimeError(
            "REPLICATE_API_TOKEN is not set. Export it or create a .env file."
        )

    client = rep.Client(api_token=token)

    # Minimal input: prompt only, then merge optional fields.
    model_input: Dict[str, Any] = {"prompt": prompt}
    if negative_prompt:
        model_input["negative_prompt"] = negative_prompt
    if seconds:
        # Many models accept 'duration' or 'num_frames'; leave flexible via extras too
        model_input.setdefault("duration", seconds)

    if extras:
        model_input.update(extras)

    prediction = client.predictions.create(model=model, input=model_input)

    while prediction.status in {"starting", "processing", "queued"}:
        time.sleep(2)
        prediction.reload()

    if prediction.status != "succeeded":
        raise RuntimeError(f"Prediction failed: status={prediction.status}, error={prediction.error}")

    return prediction.output


@click.command()
@click.option(
    "--model",
    default=DEFAULT_MODEL,
    show_default=True,
    help="Replicate 模型 slug（例如 tencent/hunyuan-video 或带版本的完整标识）",
)
@click.option(
    "--prompt",
    default=DEFAULT_PROMPT,
    show_default=False,
    help="生成视频的提示词（支持中文）。默认内置双语提示词以提升跨模型效果。",
)
@click.option(
    "--seconds",
    type=int,
    default=DEFAULT_SECONDS,
    show_default=True,
    help="期望视频时长（部分模型使用 duration 或自动推断）。",
)
@click.option(
    "--outfile",
    type=click.Path(dir_okay=False, writable=True, path_type=Path),
    default=None,
    help="输出文件路径（默认保存到 outputs/ 目录，自动命名）。",
)
@click.option(
    "--negative",
    default=DEFAULT_NEGATIVE,
    show_default=False,
    help="反向提示词，用于降低低质或不当元素出现概率。",
)
@click.option(
    "--extra",
    multiple=True,
    help="以 key=value 形式传入额外模型参数，可多次传入。如 --extra seed=42 --extra aspect_ratio=16:9",
)
@click.option(
    "--open",
    "open_after",
    is_flag=True,
    help="下载完成后尝试用系统默认播放器打开（仅桌面环境有效）",
)
def main(
    model: str,
    prompt: str,
    seconds: int,
    outfile: Optional[Path],
    negative: str,
    extra: Tuple[str, ...],
    open_after: bool,
) -> None:
    """调用文本生成视频模型，生成“秋日树林跑步女孩”的短片并下载保存。"""

    load_dotenv(override=False)

    extras = parse_extra_kv(extra)

    # Prepare output path
    if outfile is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_dir = Path("outputs")
        out_dir.mkdir(parents=True, exist_ok=True)
        outfile = out_dir / f"autumn_runner_{ts}.mp4"

    click.echo(f"Using model: {model}")
    click.echo(f"Prompt: {prompt}")
    if negative:
        click.echo(f"Negative prompt: {negative}")
    if extras:
        click.echo(f"Extras: {extras}")

    output = run_replicate_job(
        model=model,
        prompt=prompt,
        seconds=seconds,
        negative_prompt=negative,
        extras=extras,
    )

    video_url = pick_video_from_output(output)
    if not video_url:
        # Fallback: try stringify for debugging
        raise RuntimeError(
            f"No downloadable video URL found in prediction output: {output!r}"
        )

    click.echo(f"Downloading video from: {video_url}")
    assert outfile is not None
    download_file(video_url, outfile)
    click.echo(f"Saved to: {outfile}")

    if open_after:
        try:
            if sys.platform.startswith("darwin"):
                os.system(f"open '{outfile}'")
            elif os.name == "nt":
                os.startfile(str(outfile))  # type: ignore[attr-defined]
            else:
                os.system(f"xdg-open '{outfile}' >/dev/null 2>&1 &")
        except Exception:
            pass


if __name__ == "__main__":
    main()
