#!/usr/bin/env python3
"""Check environment dependencies for the svg-music-mv skill."""

import importlib.util
import json
import shutil
import subprocess
import sys


def check_cmd(name: str, args: list[str]) -> dict:
    path = shutil.which(name)
    if not path:
        return {"available": False, "path": None, "version": None}
    try:
        proc = subprocess.run(
            [path, *args],
            capture_output=True,
            text=True,
            timeout=5,
        )
        first_line = (proc.stdout or proc.stderr or "").strip().splitlines()[0:1]
        return {
            "available": True,
            "path": path,
            "version": first_line[0] if first_line else "unknown",
        }
    except Exception as exc:
        return {"available": False, "path": path, "error": str(exc)}


def check_py_pkg(pkg: str) -> bool:
    return importlib.util.find_spec(pkg) is not None


def main() -> int:
    playwright_ok = check_py_pkg("playwright")
    chromium_ok = False
    if playwright_ok:
        try:
            from playwright.sync_api import sync_playwright

            with sync_playwright() as p:
                exe = p.chromium.executable_path
                import os

                chromium_ok = bool(exe and os.path.exists(exe))
        except Exception:
            chromium_ok = False

    report = {
        "python": sys.version.split()[0],
        "ffmpeg": check_cmd("ffmpeg", ["-version"]),
        "ffprobe": check_cmd("ffprobe", ["-version"]),
        "python_packages": {
            "numpy": check_py_pkg("numpy"),
            "playwright": playwright_ok,
            "playwright_chromium_installed": chromium_ok,
        },
        "capabilities": {
            "audio_analysis": False,
            "interactive_preview": True,
            "mp4_export": False,
        },
        "install_hints": [],
    }

    report["capabilities"]["audio_analysis"] = (
        report["ffmpeg"]["available"] and report["ffprobe"]["available"]
    )
    report["capabilities"]["mp4_export"] = (
        report["ffmpeg"]["available"] and playwright_ok and chromium_ok
    )

    if not report["ffmpeg"]["available"]:
        report["install_hints"].append(
            "Install FFmpeg and ensure `ffmpeg` & `ffprobe` are on PATH."
        )
    if not playwright_ok:
        report["install_hints"].append("pip install playwright")
    if playwright_ok and not chromium_ok:
        report["install_hints"].append("python -m playwright install chromium")

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
