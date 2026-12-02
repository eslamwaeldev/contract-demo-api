#!/usr/bin/env python3
"""Export the FastAPI OpenAPI schema deterministically.

  python scripts/export_openapi.py                        # write openapi.json
  python scripts/export_openapi.py --check                # exit 1 if stale (warning)
  python scripts/export_openapi.py --check --strict       # same, as an error (ENFORCE_DRIFT)
  python scripts/export_openapi.py --root ../dev-worktree --out /tmp/base.json
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
from pathlib import Path

APP_IMPORT = "app.main:app"  # a factory works too: "app.main:create_app()"


def load_app(root: Path):
    # Put the chosen checkout first on sys.path so `app` is imported from it.
    sys.path.insert(0, str(root))
    os.chdir(root)
    os.environ.setdefault("APP_ENV", "contract-export")  # dummy settings, no DB
    module_name, attr = APP_IMPORT.split(":")
    module = importlib.import_module(module_name)
    if attr.endswith("()"):
        return getattr(module, attr[:-2])()
    return getattr(module, attr)


def render(app) -> str:
    spec = app.openapi()
    spec.pop("servers", None)
    return json.dumps(spec, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--out")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    out = Path(args.out).resolve() if args.out else root / "openapi.json"
    text = render(load_app(root))

    if args.check:
        current = out.read_text(encoding="utf-8") if out.exists() else ""
        if current != text:
            level = "error" if args.strict else "warning"
            print(f"::{level} file=openapi.json::openapi.json is out of date. "
                  "Run `python scripts/export_openapi.py` and commit it.")
            return 1
        print("openapi.json is up to date.")
        return 0

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
