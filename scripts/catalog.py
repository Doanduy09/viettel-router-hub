#!/usr/bin/env python3
# [VERIFIED-GOLDEN: catalog-ssot-engine | 2026-12-04 | DO NOT MODIFY UNLESS TARGETED]
"""Single-source-of-truth validator and README renderer for viettel-router-hub."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEVICES_PATH = ROOT / "data" / "devices.json"
REPOS_PATH = ROOT / "data" / "repos.json"
README_PATH = ROOT / "README.md"

DEVICES_START = "<!-- DEVICES_TABLE_START -->"
DEVICES_END = "<!-- DEVICES_TABLE_END -->"
REPOS_START = "<!-- REPOS_TABLE_START -->"
REPOS_END = "<!-- REPOS_TABLE_END -->"

REQUIRED_DEVICE_FIELDS = ("id", "name", "vendor", "type", "doc", "revisions")
REQUIRED_REVISION_FIELDS = (
    "rev",
    "soc",
    "ram",
    "flash",
    "wifi",
    "ports",
    "openwrt_status",
    "unlock_status",
    "risk_level",
)
REQUIRED_REPO_FIELDS = (
    "full_name",
    "url",
    "category",
    "models",
    "stars",
    "forks",
    "language",
    "pushed_at",
    "archived",
    "summary",
)
GITHUB_URL_RE = re.compile(r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
HTTPS_URL_RE = re.compile(r"^https://[^\s\"'<>]+$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def escape_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def validate_data(
    devices_doc: dict[str, Any], repos_doc: dict[str, Any], root: Path = ROOT
) -> list[str]:
    errors: list[str] = []

    devices = devices_doc.get("devices")
    if not isinstance(devices, list) or not devices:
        errors.append("data/devices.json: 'devices' must be a non-empty list")
        return errors

    seen_device_ids: set[str] = set()
    for idx, dev in enumerate(devices):
        prefix = f"data/devices.json: devices[{idx}]"
        if not isinstance(dev, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for field in REQUIRED_DEVICE_FIELDS:
            if field not in dev or dev[field] in (None, ""):
                errors.append(f"{prefix} missing required field '{field}'")
        for str_field in ("id", "name", "vendor", "type", "doc"):
            val = dev.get(str_field)
            if val is not None and (not isinstance(val, str) or not val.strip()):
                errors.append(f"{prefix} '{str_field}' must be a non-empty string")
        dev_id = dev.get("id")
        if isinstance(dev_id, str):
            if dev_id in seen_device_ids:
                errors.append(f"{prefix} duplicate device id '{dev_id}'")
            seen_device_ids.add(dev_id)

        doc_rel = dev.get("doc")
        if isinstance(doc_rel, str) and doc_rel.strip():
            root_resolved = root.resolve()
            doc_path = (root / doc_rel).resolve()
            if not doc_path.is_relative_to(root_resolved):
                errors.append(f"{prefix} doc path escapes repository root: {doc_rel}")
            elif not doc_path.is_file():
                errors.append(f"{prefix} referenced doc not found: {doc_rel}")

        dts_urls = dev.get("dts_urls")
        if dts_urls is not None:
            if not isinstance(dts_urls, list) or not dts_urls or not all(
                isinstance(u, str) and HTTPS_URL_RE.match(u) for u in dts_urls
            ):
                errors.append(f"{prefix} 'dts_urls' must be a non-empty list of https URLs")

        revisions = dev.get("revisions")
        if not isinstance(revisions, list) or not revisions:
            errors.append(f"{prefix} 'revisions' must be a non-empty list")
        else:
            for ridx, rev in enumerate(revisions):
                if not isinstance(rev, dict):
                    errors.append(f"{prefix}.revisions[{ridx}] must be an object")
                    continue
                for rfield in REQUIRED_REVISION_FIELDS:
                    if rfield not in rev or not isinstance(rev[rfield], str) or not rev[rfield].strip():
                        errors.append(f"{prefix}.revisions[{ridx}] missing/empty '{rfield}'")

    categories = repos_doc.get("categories")
    if not isinstance(categories, list) or not categories:
        errors.append("data/repos.json: 'categories' must be a non-empty list")
        return errors

    valid_cat_ids: set[str] = set()
    for cidx, cat in enumerate(categories):
        if not isinstance(cat, dict) or not cat.get("id") or not cat.get("title"):
            errors.append(f"data/repos.json: categories[{cidx}] requires 'id' and 'title'")
        else:
            valid_cat_ids.add(str(cat["id"]))

    repos = repos_doc.get("repos")
    if not isinstance(repos, list) or not repos:
        errors.append("data/repos.json: 'repos' must be a non-empty list")
        return errors

    seen_names: set[str] = set()
    seen_urls: set[str] = set()
    for idx, repo in enumerate(repos):
        prefix = f"data/repos.json: repos[{idx}]"
        if not isinstance(repo, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for field in REQUIRED_REPO_FIELDS:
            if field not in repo or repo[field] is None:
                errors.append(f"{prefix} missing required field '{field}'")

        full_name = str(repo.get("full_name", ""))
        url = str(repo.get("url", ""))
        name_key = full_name.lower()
        if name_key in seen_names:
            errors.append(f"{prefix} duplicate full_name '{full_name}'")
        seen_names.add(name_key)

        url_key = url.lower()
        if url_key in seen_urls:
            errors.append(f"{prefix} duplicate url '{url}'")
        seen_urls.add(url_key)

        if not GITHUB_URL_RE.match(url):
            errors.append(f"{prefix} invalid GitHub url '{url}'")
        elif url.lower() != f"https://github.com/{full_name}".lower():
            errors.append(f"{prefix} url '{url}' does not match full_name '{full_name}'")

        if repo.get("category") not in valid_cat_ids:
            errors.append(f"{prefix} unknown category '{repo.get('category')}'")

        models = repo.get("models")
        if not isinstance(models, list) or not models or not all(isinstance(m, str) and m.strip() for m in models):
            errors.append(f"{prefix} 'models' must be a non-empty list of strings")

        for int_field in ("stars", "forks"):
            val = repo.get(int_field)
            if not isinstance(val, int) or isinstance(val, bool) or val < 0:
                errors.append(f"{prefix} '{int_field}' must be a non-negative integer")

        if not isinstance(repo.get("archived"), bool):
            errors.append(f"{prefix} 'archived' must be a boolean")

        pushed_at = str(repo.get("pushed_at", ""))
        if not ISO_DATE_RE.match(pushed_at):
            errors.append(f"{prefix} invalid ISO-8601 UTC pushed_at '{pushed_at}'")

    return errors


def render_devices_table(devices_doc: dict[str, Any]) -> str:
    lines = [
        "| Thiết bị | Phiên bản phần cứng (Revision) | SoC / Chipset | RAM / Flash | Wi-Fi & Cổng | Trạng thái OpenWrt / Unlock | Mức rủi ro |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for dev in devices_doc["devices"]:
        dev_link = f"[**{escape_cell(dev['name'])}**]({dev['doc']})"
        dts_urls = dev.get("dts_urls") or []
        dts_links = " · ".join(
            f"[DTS {i + 1}]({u})" for i, u in enumerate(dts_urls)
        )
        for rev in dev["revisions"]:
            ram_flash = f"{escape_cell(rev['ram'])} / {escape_cell(rev['flash'])}"
            wifi_ports = f"{escape_cell(rev['wifi'])}; {escape_cell(rev['ports'])}"
            status = f"**OpenWrt:** {escape_cell(rev['openwrt_status'])}<br>**Unlock:** {escape_cell(rev['unlock_status'])}"
            if dts_links:
                status += f"<br>**DTS:** {dts_links}"
            lines.append(
                f"| {dev_link} | {escape_cell(rev['rev'])} | {escape_cell(rev['soc'])} | "
                f"{ram_flash} | {wifi_ports} | {status} | {escape_cell(rev['risk_level'])} |"
            )
    return "\n".join(lines)


def render_repos_sections(repos_doc: dict[str, Any]) -> str:
    sections: list[str] = []
    for cat in repos_doc["categories"]:
        cat_id = cat["id"]
        cat_repos = [r for r in repos_doc["repos"] if r["category"] == cat_id]
        cat_repos.sort(key=lambda r: r["full_name"].lower())
        cat_repos.sort(key=lambda r: r["pushed_at"], reverse=True)
        cat_repos.sort(key=lambda r: r["stars"], reverse=True)
        cat_repos.sort(key=lambda r: 0 if r["full_name"].lower().startswith("doanduy09/") else 1)

        lines = [
            f"### {escape_cell(cat['title'])}",
            "",
            "| Kho lưu trữ | Dòng máy hỗ trợ | Sao | Ngôn ngữ | Cập nhật | Mô tả kỹ thuật |",
            "| :--- | :--- | :-: | :--- | :--- | :--- |",
        ]
        for r in cat_repos:
            archived_tag = " *(Archived)*" if r["archived"] else ""
            repo_link = f"[`{escape_cell(r['full_name'])}`]({r['url']}){archived_tag}"
            models_str = ", ".join(escape_cell(m) for m in r["models"])
            updated_date = r["pushed_at"][:10]
            lines.append(
                f"| {repo_link} | {models_str} | {r['stars']} | {escape_cell(r['language'])} | "
                f"{updated_date} | {escape_cell(r['summary'])} |"
            )
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def replace_block(content: str, start_marker: str, end_marker: str, body: str) -> str:
    start_idx = content.find(start_marker)
    end_idx = content.find(end_marker)
    if start_idx == -1 or end_idx == -1 or end_idx < start_idx:
        raise ValueError(f"Missing or malformed markers: {start_marker} .. {end_marker}")
    before = content[: start_idx + len(start_marker)]
    after = content[end_idx:]
    return f"{before}\n{body}\n{after}"


def build_readme(readme_text: str, devices_doc: dict[str, Any], repos_doc: dict[str, Any]) -> str:
    rendered = replace_block(
        readme_text, DEVICES_START, DEVICES_END, render_devices_table(devices_doc)
    )
    rendered = replace_block(
        rendered, REPOS_START, REPOS_END, render_repos_sections(repos_doc)
    )
    return rendered


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate & render Viettel Router Hub catalog")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="Validate JSON and verify README is in sync")
    group.add_argument("--render", action="store_true", help="Validate JSON and update README tables")
    args = parser.parse_args(argv)
    mode = "render" if args.render else "check"

    devices_doc = load_json(DEVICES_PATH)
    repos_doc = load_json(REPOS_PATH)

    errors = validate_data(devices_doc, repos_doc, ROOT)
    if errors:
        for err in errors:
            print(f"[ERROR] {err}", file=sys.stderr)
        return 1

    current_readme = README_PATH.read_text(encoding="utf-8")
    expected_readme = build_readme(current_readme, devices_doc, repos_doc)

    if mode == "render":
        README_PATH.write_text(expected_readme, encoding="utf-8", newline="\n")
        print(
            f"[OK] Rendered README.md ({len(devices_doc['devices'])} devices, "
            f"{len(repos_doc['repos'])} repositories)."
        )
        return 0

    if current_readme.replace("\r\n", "\n") != expected_readme.replace("\r\n", "\n"):
        print(
            "[ERROR] README.md is out of sync with data/devices.json or data/repos.json. "
            "Run: python3 scripts/catalog.py --render",
            file=sys.stderr,
        )
        return 1

    print(
        f"[OK] Catalog valid & README.md in sync ({len(devices_doc['devices'])} devices, "
        f"{len(repos_doc['repos'])} repositories)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
# [/VERIFIED-GOLDEN]
