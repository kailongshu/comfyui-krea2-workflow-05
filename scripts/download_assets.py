#!/usr/bin/env python3
"""Zero-dependency resume-capable downloader for Krea 2 Workflow 05 LoRAs & upscaler.

Reads manifest/assets_manifest.json, downloads assets from GitHub Releases into
your ComfyUI models/ directory with exact target filenames (including preserving
parentheses like `si_(wooupp)_000001000.safetensors` that GitHub Release URLs
sanitize), verifies byte size and SHA-256 checksums.

Examples:
    # Download everything (13 LoRAs + 4x-UltraSharp.pth, ~3.31 GiB)
    python scripts/download_assets.py --models-dir D:/ComfyUI/models

    # Download only the 5 LoRAs needed by v1 (classic 17-node workflow, ~1.43 GiB)
    python scripts/download_assets.py --models-dir D:/ComfyUI/models --version v1

    # Download assets needed by the latest v5 (50-node preset workflow, ~2.87 GiB)
    python scripts/download_assets.py --models-dir D:/ComfyUI/models --version v5

    # Optional mirror prefix for mainland China networks (e.g., https://gh-proxy.com/)
    python scripts/download_assets.py --models-dir D:/ComfyUI/models --mirror-prefix https://gh-proxy.com/
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (compatible; comfyui-krea2-workflow-05-downloader/1.0)"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(4 * 1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def human(n: int) -> str:
    if n >= 1024**3:
        return f"{n / 1024**3:.2f} GiB"
    return f"{n / 1024**2:.1f} MiB"


def download_one(url: str, dest: Path, expected_size: int, expected_sha: str, retries: int = 5) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size == expected_size:
        actual = sha256_file(dest)
        if not expected_sha or actual == expected_sha:
            print(f"[SKIP] {dest.name} (already verified, {human(expected_size)})", flush=True)
            return
        print(f"[WARN] {dest.name} checksum mismatch, re-downloading...", flush=True)
        dest.unlink()

    part = dest.with_name(dest.name + ".part")
    for attempt in range(1, retries + 1):
        try:
            pos = part.stat().st_size if part.exists() else 0
            if pos > expected_size:
                part.unlink()
                pos = 0
            headers = dict(UA)
            if pos > 0:
                headers["Range"] = f"bytes={pos}-"
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=60) as resp:
                if pos > 0 and resp.status == 200:
                    pos = 0
                    mode = "wb"
                else:
                    mode = "ab" if pos > 0 else "wb"
                t0 = time.time()
                started = pos
                last_log = t0
                with part.open(mode) as fh:
                    while True:
                        buf = resp.read(1024 * 1024)
                        if not buf:
                            break
                        fh.write(buf)
                        pos += len(buf)
                        now = time.time()
                        if now - last_log >= 5:
                            speed = (pos - started) / max(now - t0, 0.01) / (1024 * 1024)
                            pct = pos * 100.0 / expected_size if expected_size else 0.0
                            print(
                                f"  [DL] {dest.name}: {human(pos)}/{human(expected_size)} "
                                f"({pct:.1f}%) {speed:.2f} MB/s",
                                flush=True,
                            )
                            last_log = now
            if expected_size and part.stat().st_size != expected_size:
                raise IOError(f"incomplete size {part.stat().st_size} != {expected_size}")
            if expected_sha:
                actual = sha256_file(part)
                if actual != expected_sha:
                    part.unlink(missing_ok=True)
                    raise IOError(f"sha256 mismatch: {actual} != {expected_sha}")
            part.replace(dest)
            print(f"[OK]   {dest.relative_to(dest.parent.parent)} ({human(expected_size)})", flush=True)
            return
        except Exception as exc:  # noqa: BLE001
            print(f"[RETRY {attempt}/{retries}] {dest.name}: {exc}", flush=True)
            if attempt == retries:
                raise
            time.sleep(min(3 * attempt, 15))


def main() -> int:
    parser = argparse.ArgumentParser(description="Download Krea 2 Workflow 05 LoRAs & upscaler from GitHub Releases.")
    parser.add_argument(
        "--models-dir",
        required=True,
        help="Path to your ComfyUI models/ folder (files are placed into loras/ and upscale_models/).",
    )
    parser.add_argument(
        "--version",
        choices=["all", "v1", "v2", "v3", "v4", "v5"],
        default="all",
        help="Which workflow version's assets to download (default: all).",
    )
    parser.add_argument(
        "--mirror-prefix",
        default="",
        help="Optional GitHub proxy prefix, e.g. https://gh-proxy.com/",
    )
    parser.add_argument(
        "--manifest",
        default=str(Path(__file__).resolve().parent.parent / "manifest" / "assets_manifest.json"),
        help="Path to assets_manifest.json",
    )
    args = parser.parse_args()

    with open(args.manifest, "r", encoding="utf-8") as f:
        data = json.load(f)

    models_dir = Path(args.models_dir)
    selected = [
        a for a in data["assets"]
        if args.version == "all" or args.version in a.get("versions", [])
    ]
    total = sum(a["size"] for a in selected)
    print(f"Selected {len(selected)} files ({human(total)}) for version={args.version}", flush=True)

    prefix = args.mirror_prefix.rstrip("/") + "/" if args.mirror_prefix else ""
    for item in selected:
        url = item["url"]
        if not url:
            print(f"[ERROR] Missing URL for {item['filename']} in manifest!", file=sys.stderr)
            return 1
        full_url = f"{prefix}{url}" if prefix else url
        dest = models_dir / item["subdir"] / item["filename"]
        download_one(full_url, dest, item["size"], item.get("sha256", ""))

    print("\nAll selected assets downloaded and verified!", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
