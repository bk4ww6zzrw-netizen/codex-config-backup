#!/usr/bin/env python3
"""Seedance / Volcengine image generation CLI.

Uses Volcengine Visual Service SDK to call Seedance image generation models.
Authentication via VOLC_ACCESS_KEY and VOLC_SECRET_KEY environment variables.
"""

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.request import urlretrieve

DEFAULT_REQ_KEY = "high_aes_general_v20_L"
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 1024
DEFAULT_OUTPUT = "output/seedance/output.png"

ALLOWED_REQ_KEYS = {
    "high_aes_general_v20_L": "通用文生图 V2.0 高美感",
    "high_aes_general_v15_L": "通用文生图 V1.5 高美感",
    "general_v20_L": "通用文生图 V2.0",
    "seedance_img2img": "Seedance 图生图",
    "seedance_t2i": "Seedance 文生图",
}

def die(message: str, code: int = 1) -> None:
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(code)

def ensure_credentials() -> tuple:
    ak = os.getenv("VOLC_ACCESS_KEY")
    sk = os.getenv("VOLC_SECRET_KEY")
    if not ak or not sk:
        die(
            "VOLC_ACCESS_KEY and VOLC_SECRET_KEY must be set.\n"
            "Get them from: https://console.volcengine.com/iam/keymanage/"
        )
    return ak, sk

def main():
    parser = argparse.ArgumentParser(
        description="Generate images via Seedance / Volcengine Visual Service"
    )
    parser.add_argument("--prompt", required=True, help="Image generation prompt")
    parser.add_argument("--negative-prompt", help="Negative prompt")
    parser.add_argument("--req-key", default=DEFAULT_REQ_KEY,
                        help=f"Model req_key (default: {DEFAULT_REQ_KEY})")
    parser.add_argument("--width", type=int, default=DEFAULT_WIDTH)
    parser.add_argument("--height", type=int, default=DEFAULT_HEIGHT)
    parser.add_argument("--seed", type=int, default=-1, help="Random seed (-1 for random)")
    parser.add_argument("--steps", type=int, default=20, help="Sampling steps")
    parser.add_argument("--scale", type=float, default=7.0, help="CFG scale")
    parser.add_argument("--n", type=int, default=1, help="Number of images (1-4)")
    parser.add_argument("--out", default=DEFAULT_OUTPUT, help="Output path")
    parser.add_argument("--list-models", action="store_true",
                        help="List available req_keys and exit")
    parser.add_argument("--no-save", action="store_true",
                        help="Print URLs only, do not download")

    args = parser.parse_args()

    if args.list_models:
        print("Available req_keys:")
        for key, desc in ALLOWED_REQ_KEYS.items():
            print(f"  {key}: {desc}")
        return 0

    if args.req_key not in ALLOWED_REQ_KEYS:
        die(f"Unknown req_key: {args.req_key}. Use --list-models to see options.")

    if args.n < 1 or args.n > 4:
        die("--n must be between 1 and 4")

    ak, sk = ensure_credentials()

    try:
        from volcengine.visual.VisualService import VisualService
    except ImportError:
        die(
            "volcengine-python-sdk not installed.\n"
            "Install: pip install volcengine-python-sdk"
        )

    visual_service = VisualService()
    visual_service.set_ak(ak)
    visual_service.set_sk(sk)

    form = {
        "req_key": args.req_key,
        "prompt": args.prompt,
        "width": args.width,
        "height": args.height,
        "seed": args.seed,
        "steps": args.steps,
        "scale": args.scale,
        "return_url": True,
    }

    if args.negative_prompt:
        form["negative_prompt"] = args.negative_prompt

    print(f"Calling: {args.req_key}", file=sys.stderr)
    print(f"Prompt: {args.prompt}", file=sys.stderr)

    try:
        resp = visual_service.cv_process(form)
    except Exception as e:
        die(f"API call failed: {e}")

    if isinstance(resp, str):
        resp = json.loads(resp)

    code = resp.get("code", -1)
    if code != 10000:
        die(f"API error (code={code}): {resp.get('message', 'unknown')}")

    data = resp.get("data", {})
    image_urls = data.get("image_urls", [])

    if not image_urls:
        die("No images returned from API")

    print(f"Generated {len(image_urls)} image(s)", file=sys.stderr)

    if args.no_save:
        for i, url in enumerate(image_urls):
            print(f"[{i+1}] {url}")
        return 0

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    for i, url in enumerate(image_urls):
        if len(image_urls) == 1:
            save_path = out_path
        else:
            stem = out_path.stem
            suffix = out_path.suffix
            save_path = out_path.parent / f"{stem}_{i+1}{suffix}"

        print(f"Downloading [{i+1}/{len(image_urls)}] -> {save_path}", file=sys.stderr)
        urlretrieve(url, save_path)
        print(f"Saved: {save_path}")

    return 0

if __name__ == "__main__":
    sys.exit(main())
