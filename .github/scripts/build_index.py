#!/usr/bin/env python3
"""Validates OpenAnima-Hub PRs and builds index.json from packs/."""

import datetime
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / "packs"
RAW_BASE = "https://raw.githubusercontent.com/fobakic/OpenAnima-Hub/main"

ALLOWED_EXTS = {
    "png": {".png"},
    "jpg": {".jpg", ".jpeg"},
    "gif": {".gif"},
    "apng": {".apng", ".png"},
    "pets": {".opanim"},
    "packages": {".zip", ".oppkg"},
}

MAX_COMMUNITY_BYTES = 25 * 1024 * 1024


def validate_pr() -> int:
    pr_author = os.environ.get("PR_AUTHOR", "").strip().lower()
    repo_owner = os.environ.get("REPO_OWNER", "fobakic").strip().lower()
    base_sha = os.environ["BASE_SHA"]
    head_sha = os.environ["HEAD_SHA"]

    diff = subprocess.check_output(
        ["git", "diff", "--name-status", f"{base_sha}...{head_sha}"],
        cwd=ROOT,
        text=True,
    )
    for line in diff.splitlines():
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        status, rel_str = parts[0], parts[1].replace("\\", "/")
        if rel_str == "index.json":
            continue
        if rel_str.startswith("packs/packages/"):
            if pr_author != repo_owner:
                print(
                    f"ERROR: Only repository owner '{repo_owner}' may add or modify official packages ({rel_str}), got '{pr_author}'.",
                    file=sys.stderr,
                )
                return 1
        if status.startswith("D"):
            continue
        if rel_str.startswith("packs/"):
            segs = rel_str.split("/")
            if len(segs) < 3 or segs[1] not in ALLOWED_EXTS:
                print(f"ERROR: Invalid pack path '{rel_str}'", file=sys.stderr)
                return 1
            cat = segs[1]
            fname = Path(rel_str).name
            if fname in {".gitkeep"} or fname.endswith(".meta.json") or "/previews/" in rel_str:
                continue
            ext = Path(rel_str).suffix.lower()
            if ext not in ALLOWED_EXTS[cat]:
                print(f"ERROR: Extension '{ext}' not allowed in category '{cat}' ({rel_str})", file=sys.stderr)
                return 1
            fpath = ROOT / rel_str
            if fpath.is_file():
                if cat != "packages" and fpath.stat().st_size > MAX_COMMUNITY_BYTES:
                    print(f"ERROR: Community pack '{rel_str}' exceeds 25 MB limit", file=sys.stderr)
                    return 1
                if cat == "pets":
                    try:
                        with zipfile.ZipFile(fpath, "r") as zf:
                            if "manifest.json" not in zf.namelist():
                                print(f"ERROR: '{rel_str}' missing manifest.json", file=sys.stderr)
                                return 1
                            json.loads(zf.read("manifest.json"))
                    except Exception as exc:
                        print(f"ERROR: Invalid .opanim '{rel_str}': {exc}", file=sys.stderr)
                        return 1
    print("PR validation passed.")
    return 0


def build_index() -> dict:
    items = []
    for cat, exts in ALLOWED_EXTS.items():
        cat_dir = PACKS / cat
        if not cat_dir.is_dir():
            continue
        for fpath in sorted(cat_dir.iterdir()):
            if not fpath.is_file():
                continue
            if fpath.name in {".gitkeep"} or fpath.name.endswith(".meta.json"):
                continue
            if fpath.suffix.lower() not in exts:
                continue

            item_id = fpath.stem
            name = item_id.replace("_", " ").replace("-", " ").title()
            author = "fobakic"
            version = "1.0.0"
            description = ""
            has_unique = False
            official_only = cat == "packages"
            preview_url = None

            meta_path = cat_dir / f"{fpath.stem}.meta.json"
            if meta_path.is_file():
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                item_id = meta.get("id", item_id)
                name = meta.get("name", name)
                author = meta.get("author", author)
                version = meta.get("version", version)
                description = meta.get("description", description)
                has_unique = bool(meta.get("has_unique", has_unique))
                official_only = bool(meta.get("official_only", official_only))
                if meta.get("preview_file"):
                    preview_url = f"{RAW_BASE}/packs/{cat}/{meta['preview_file']}"

            if cat == "pets":
                try:
                    with zipfile.ZipFile(fpath, "r") as zf:
                        manifest = json.loads(zf.read("manifest.json"))
                        item_id = manifest.get("id", item_id)
                        name = manifest.get("name", name)
                        author = manifest.get("author", author)
                        version = manifest.get("version", version)
                        description = manifest.get("description", description)
                        events = manifest.get("events", {}) or {}
                        has_unique = bool(
                            manifest.get("unique_effects")
                            or events.get("flee_cursor")
                            or events.get("perch_active_window")
                            or manifest.get("behavior_trees")
                            or (manifest.get("blueprint", {}) or {}).get("enabled")
                        )
                except Exception:
                    pass
                prev_png = cat_dir / "previews" / f"{fpath.stem}.png"
                if prev_png.is_file():
                    preview_url = f"{RAW_BASE}/packs/pets/previews/{fpath.stem}.png"
            elif cat in {"png", "jpg", "gif", "apng"} and preview_url is None:
                preview_url = f"{RAW_BASE}/packs/{cat}/{fpath.name}"

            items.append(
                {
                    "id": item_id,
                    "name": name,
                    "author": author,
                    "category": cat,
                    "version": version,
                    "description": description,
                    "file_name": fpath.name,
                    "file_url": f"{RAW_BASE}/packs/{cat}/{fpath.name}",
                    "preview_url": preview_url,
                    "size_bytes": fpath.stat().st_size,
                    "has_unique": has_unique,
                    "official_only": official_only,
                }
            )

    return {
        "version": 1,
        "updated_at": datetime.date.today().isoformat(),
        "items": items,
    }


def main() -> int:
    if "--validate-pr" in sys.argv:
        return validate_pr()
    catalog = build_index()
    out = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
    if "--write" in sys.argv:
        (ROOT / "index.json").write_text(out, encoding="utf-8")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
