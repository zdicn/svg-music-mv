#!/usr/bin/env python3
"""Validate an SVG MV HTML file for JS errors, renderFrame(t) availability, and SVG rendering."""

import argparse
import functools
import http.server
import re
import socketserver
import sys
import threading
from pathlib import Path


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002
        pass


def start_local_server(root_dir: Path):
    handler = functools.partial(QuietHandler, directory=str(root_dir))
    server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def static_checks(html_path: Path) -> list[str]:
    errors: list[str] = []
    text = html_path.read_text(encoding="utf-8", errors="replace")
    if 'id="mv-svg"' not in text and "id='mv-svg'" not in text:
        errors.append("Missing <svg id=\"mv-svg\"> element.")
    if "renderFrame" not in text:
        errors.append("Missing window.renderFrame(t) function.")

    audio_match = re.search(r'<audio[^>]+src=["\']([^"\']+)["\']', text)
    if audio_match:
        src = audio_match.group(1)
        if src != "AUDIO_SRC" and not src.startswith(("http://", "https://", "data:")):
            audio_file = (html_path.parent / src).resolve()
            if not audio_file.exists():
                errors.append(f"Referenced audio file not found: {audio_file}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke-test an SVG MV HTML file.")
    parser.add_argument("html", type=Path, help="Path to mv.html")
    parser.add_argument("--duration", type=float, default=30.0, help="Duration in seconds for sample probes")
    args = parser.parse_args()

    if not args.html.exists():
        print(f"Error: HTML file not found: {args.html}", file=sys.stderr)
        return 1

    static_errs = static_checks(args.html)
    if static_errs:
        for err in static_errs:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("[PASS - Static Only] HTML structure & renderFrame found (install playwright for full browser runtime check).")
        return 0

    server, port = start_local_server(args.html.resolve().parent)
    url = f"http://127.0.0.1:{port}/{args.html.name}?export=1"
    runtime_errors: list[str] = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            page.on("pageerror", lambda exc: runtime_errors.append(f"pageerror: {exc}"))
            page.on(
                "console",
                lambda msg: runtime_errors.append(f"console.error: {msg.text}")
                if msg.type == "error"
                else None,
            )

            page.goto(url, wait_until="networkidle")
            has_fn = page.evaluate("typeof window.renderFrame === 'function'")
            if not has_fn:
                runtime_errors.append("window.renderFrame is not a function at runtime.")

            bbox = page.evaluate("document.getElementById('mv-svg')?.getBoundingClientRect()")
            if not bbox or bbox.get("width", 0) <= 0 or bbox.get("height", 0) <= 0:
                runtime_errors.append("SVG #mv-svg has zero bounding box.")

            if has_fn:
                sample_times = [round(args.duration * r, 3) for r in (0.0, 0.25, 0.5, 0.75, 0.95)]
                for t in sample_times:
                    page.evaluate(f"window.renderFrame({t})")

            browser.close()
    finally:
        server.shutdown()

    if runtime_errors:
        for err in runtime_errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print(f"[PASS] {args.html.name} validated cleanly across 5 timestamps with 0 JS errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
