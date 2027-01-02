#!/usr/bin/env python3
"""Single-source-of-truth validator and README renderer for viettel-router-hub."""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
import re
import sys
import tempfile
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
COUNTS_START = "<!-- CATALOG_COUNTS_START -->"
COUNTS_END = "<!-- CATALOG_COUNTS_END -->"
BUILDS_START = "<!-- BUILDS_TABLE_START -->"
BUILDS_END = "<!-- BUILDS_TABLE_END -->"

SCHEMA_VERSION = 2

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
    "evidence",
    "verified_at",
)
REQUIRED_REPO_FIELDS = (
    "full_name",
    "url",
    "category",
    "models",
    "device_ids",
    "stars",
    "forks",
    "language",
    "pushed_at",
    "archived",
    "summary",
)
REQUIRED_BUILD_FIELDS = ("label", "repo", "ref", "profile", "artifact", "url")
EVIDENCE_LEVELS = ("dts", "bootlog", "vendor", "estimate")
EVIDENCE_LABELS = {
    "dts": "DTS",
    "bootlog": "Bootlog",
    "vendor": "Nguồn công khai",
    "estimate": "Ước lượng",
}

GITHUB_URL_RE = re.compile(r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
HTTPS_URL_RE = re.compile(r"^https://[^\s\"'<>]+$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FRAGMENT_RE = re.compile(r"^[a-z0-9-]+$")
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
UNCERTAINTY_RE = re.compile(
    r"tùy|tham khảo|ước|chưa rõ|đời cũ|thay đổi|xác minh|kiểm tra|hoặc|\+|~|–|—|\s-\s|\d+\s*-\s*\d+",
    re.IGNORECASE,
)


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def escape_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def is_valid_utc_timestamp(ts: str) -> bool:
    if not ISO_DATE_RE.match(ts):
        return False
    try:
        datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
        return True
    except ValueError:
        return False


def is_valid_day(day: str) -> bool:
    if not DAY_RE.match(day):
        return False
    try:
        datetime.strptime(day, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def split_doc_ref(doc_rel: str) -> tuple[str, str | None]:
    if doc_rel.count("#") > 1:
        raise ValueError("multiple fragments")
    if "#" not in doc_rel:
        return doc_rel, None
    path, fragment = doc_rel.split("#", 1)
    return path, fragment


def atomic_write_text(path: Path, text: str) -> None:
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp_path, path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def _known_repo_names(repos_doc: dict[str, Any]) -> set[str]:
    names: set[str] = set()
    repos = repos_doc.get("repos")
    if not isinstance(repos, list):
        return names
    for repo in repos:
        if isinstance(repo, dict) and isinstance(repo.get("full_name"), str):
            names.add(repo["full_name"])
    return names


def _build_url_matches_repo(url: str, repo_name: str) -> bool:
    if not isinstance(url, str) or "\\" in url or "/" not in repo_name:
        return False
    from urllib.parse import urlsplit
    import posixpath
    try:
        parsed = urlsplit(url.strip())
    except ValueError:
        return False
    if parsed.scheme.lower() != "https" or parsed.username is not None or parsed.password is not None:
        return False
    host = (parsed.hostname or "").lower().rstrip(".")
    norm_path = posixpath.normpath(parsed.path or "/").lower()
    if ".." in parsed.path.split("/"):
        return False
    owner, name = (p.lower() for p in repo_name.split("/", 1))
    if host == "github.com":
        prefix = f"/{owner}/{name}"
        return norm_path == prefix or norm_path.startswith(prefix + "/")
    if host == f"{owner}.github.io":
        prefix = f"/{name}"
        return norm_path == prefix or norm_path.startswith(prefix + "/")
    return False


def _spec_has_uncertainty(rev: dict[str, Any]) -> bool:
    blob = " ".join(str(rev.get(field) or "") for field in ("soc", "ram", "flash"))
    return UNCERTAINTY_RE.search(blob) is not None


def validate_data(
    devices_doc: dict[str, Any], repos_doc: dict[str, Any], root: Path = ROOT
) -> list[str]:
    errors: list[str] = []

    if devices_doc.get("schema_version") != SCHEMA_VERSION:
        errors.append(
            f"data/devices.json: unsupported schema_version '{devices_doc.get('schema_version')}'"
        )
    if repos_doc.get("schema_version") != SCHEMA_VERSION:
        errors.append(
            f"data/repos.json: unsupported schema_version '{repos_doc.get('schema_version')}'"
        )

    known_repos = _known_repo_names(repos_doc)
    devices = devices_doc.get("devices")
    if not isinstance(devices, list) or not devices:
        errors.append("data/devices.json: 'devices' must be a non-empty list")
        return errors

    seen_device_ids: set[str] = set()
    docs_by_path: dict[str, list[tuple[str, str | None]]] = {}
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
        fragment: str | None = None
        if isinstance(doc_rel, str) and doc_rel.strip():
            if doc_rel.count("#") > 1:
                errors.append(f"{prefix} doc has more than one fragment: {doc_rel}")
            else:
                doc_path_rel, fragment = split_doc_ref(doc_rel)
                if fragment is not None and not FRAGMENT_RE.match(fragment):
                    errors.append(f"{prefix} doc fragment must match {FRAGMENT_RE.pattern}")
                root_resolved = root.resolve()
                doc_path = (root / doc_path_rel).resolve()
                if not doc_path.is_relative_to(root_resolved):
                    errors.append(f"{prefix} doc path escapes repository root: {doc_rel}")
                elif not doc_path.is_file():
                    errors.append(f"{prefix} referenced doc not found: {doc_rel}")
                elif fragment and f'id="{fragment}"' not in doc_path.read_text(encoding="utf-8"):
                    errors.append(f"{prefix} doc fragment not found in file: #{fragment}")
                else:
                    docs_by_path.setdefault(doc_path_rel, []).append((str(dev_id), fragment))

        dts_urls = dev.get("dts_urls")
        dts_ok = (
            isinstance(dts_urls, list)
            and bool(dts_urls)
            and all(isinstance(u, str) and HTTPS_URL_RE.match(u) for u in dts_urls)
        )
        if dts_urls is not None and not dts_ok:
            errors.append(f"{prefix} 'dts_urls' must be a non-empty list of https URLs")

        needs_dts = False
        revisions = dev.get("revisions")
        if not isinstance(revisions, list) or not revisions:
            errors.append(f"{prefix} 'revisions' must be a non-empty list")
        else:
            for ridx, rev in enumerate(revisions):
                rprefix = f"{prefix}.revisions[{ridx}]"
                if not isinstance(rev, dict):
                    errors.append(f"{rprefix} must be an object")
                    continue
                for rfield in REQUIRED_REVISION_FIELDS:
                    if rfield not in rev or not isinstance(rev[rfield], str) or not rev[rfield].strip():
                        errors.append(f"{rprefix} missing/empty '{rfield}'")
                evidence = rev.get("evidence")
                if evidence not in EVIDENCE_LEVELS:
                    if evidence is not None:
                        errors.append(f"{rprefix} unknown evidence '{evidence}'")
                elif evidence == "dts":
                    needs_dts = True
                elif evidence in ("vendor", "bootlog"):
                    source = rev.get("source_url")
                    if not isinstance(source, str) or not HTTPS_URL_RE.match(source):
                        errors.append(f"{rprefix} evidence '{evidence}' requires an https source_url")
                elif evidence == "estimate" and not _spec_has_uncertainty(rev):
                    errors.append(
                        f"{rprefix} evidence 'estimate' requires an uncertainty marker "
                        "in soc, ram, or flash"
                    )
                verified_at = rev.get("verified_at")
                if isinstance(verified_at, str) and verified_at.strip() and not is_valid_day(verified_at):
                    errors.append(f"{rprefix} invalid verified_at '{verified_at}'")

        if needs_dts and not dts_ok:
            errors.append(f"{prefix} evidence 'dts' requires a non-empty https dts_urls list")

        builds = dev.get("builds")
        if builds is not None:
            if not isinstance(builds, list) or not builds:
                errors.append(f"{prefix} 'builds' must be a non-empty list when present")
            else:
                for bidx, build in enumerate(builds):
                    bprefix = f"{prefix}.builds[{bidx}]"
                    if not isinstance(build, dict):
                        errors.append(f"{bprefix} must be an object")
                        continue
                    for bfield in REQUIRED_BUILD_FIELDS:
                        val = build.get(bfield)
                        if not isinstance(val, str) or not val.strip():
                            errors.append(f"{bprefix} missing/empty '{bfield}'")
                    repo_name = build.get("repo")
                    if isinstance(repo_name, str) and repo_name not in known_repos:
                        errors.append(f"{bprefix} repo '{repo_name}' is not listed in data/repos.json")
                    url = build.get("url")
                    if isinstance(url, str) and url.strip() and not HTTPS_URL_RE.match(url):
                        errors.append(f"{bprefix} url must be https")
                    elif (
                        isinstance(url, str)
                        and isinstance(repo_name, str)
                        and not _build_url_matches_repo(url, repo_name)
                    ):
                        errors.append(f"{bprefix} url must point at repo '{repo_name}'")
                    sha = build.get("sha256")
                    if sha is not None and (not isinstance(sha, str) or not SHA256_RE.match(sha)):
                        errors.append(f"{bprefix} sha256 must be 64 lowercase hex characters")

    for doc_path_rel, items in docs_by_path.items():
        if len(items) < 2:
            continue
        fragments = [fragment for _, fragment in items]
        if any(fragment is None for fragment in fragments):
            errors.append(
                f"{doc_path_rel} is shared by multiple devices; each doc must use a #fragment"
            )
        if len(fragments) != len(set(fragments)):
            errors.append(f"{doc_path_rel} has duplicate doc fragments")

    categories = repos_doc.get("categories")
    if not isinstance(categories, list) or not categories:
        errors.append("data/repos.json: 'categories' must be a non-empty list")
        return errors

    valid_cat_ids: set[str] = set()
    for cidx, cat in enumerate(categories):
        if (
            not isinstance(cat, dict)
            or not isinstance(cat.get("id"), str)
            or not cat["id"].strip()
            or not isinstance(cat.get("title"), str)
            or not cat["title"].strip()
        ):
            errors.append(f"data/repos.json: categories[{cidx}] requires non-empty string 'id' and 'title'")
        else:
            cid = cat["id"]
            if cid in valid_cat_ids:
                errors.append(f"data/repos.json: categories[{cidx}] duplicate category id '{cid}'")
            valid_cat_ids.add(cid)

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

        for str_field in ("full_name", "url", "category", "language", "pushed_at", "summary"):
            val = repo.get(str_field)
            if val is not None and (not isinstance(val, str) or not val.strip()):
                errors.append(f"{prefix} '{str_field}' must be a non-empty string")

        full_name = repo.get("full_name") if isinstance(repo.get("full_name"), str) else ""
        url = repo.get("url") if isinstance(repo.get("url"), str) else ""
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

        cat_val = repo.get("category")
        if not isinstance(cat_val, str) or cat_val not in valid_cat_ids:
            errors.append(f"{prefix} unknown category '{cat_val}'")

        models = repo.get("models")
        if not isinstance(models, list) or not models or not all(isinstance(m, str) and m.strip() for m in models):
            errors.append(f"{prefix} 'models' must be a non-empty list of strings")

        device_ids = repo.get("device_ids")
        if device_ids is not None and not isinstance(device_ids, list):
            errors.append(f"{prefix} 'device_ids' must be a list of device ids")
        elif isinstance(device_ids, list):
            seen_links: set[str] = set()
            for didx, device_id in enumerate(device_ids):
                if not isinstance(device_id, str) or not device_id.strip():
                    errors.append(f"{prefix}.device_ids[{didx}] must be a non-empty string")
                    continue
                if device_id not in seen_device_ids:
                    errors.append(f"{prefix} unknown device_id '{device_id}'")
                if device_id in seen_links:
                    errors.append(f"{prefix} duplicate device_id '{device_id}'")
                seen_links.add(device_id)

        for int_field in ("stars", "forks"):
            val = repo.get(int_field)
            if not isinstance(val, int) or isinstance(val, bool) or val < 0:
                errors.append(f"{prefix} '{int_field}' must be a non-negative integer")

        if not isinstance(repo.get("archived"), bool):
            errors.append(f"{prefix} 'archived' must be a boolean")

        if "unavailable" in repo and not isinstance(repo.get("unavailable"), bool):
            errors.append(f"{prefix} 'unavailable' must be a boolean")

        pushed_at = repo.get("pushed_at") if isinstance(repo.get("pushed_at"), str) else ""
        if not is_valid_utc_timestamp(pushed_at):
            errors.append(f"{prefix} invalid ISO-8601 UTC pushed_at '{pushed_at}'")

    return errors


def evidence_cell(rev: dict[str, Any]) -> str:
    label = EVIDENCE_LABELS.get(rev["evidence"], rev["evidence"])
    return f"{label} · {rev['verified_at']}"


def render_counts(devices_doc: dict[str, Any], repos_doc: dict[str, Any]) -> str:
    n_devices = len(devices_doc["devices"])
    n_revisions = sum(len(dev["revisions"]) for dev in devices_doc["devices"])
    n_repos = len(repos_doc["repos"])
    return f"{n_devices} dòng thiết bị ({n_revisions} revision) và {n_repos} kho GitHub"


def render_devices_table(devices_doc: dict[str, Any]) -> str:
    lines = [
        "| Thiết bị | Phiên bản phần cứng (Revision) | Bằng chứng | SoC / Chipset | RAM / Flash | Wi-Fi & Cổng | Trạng thái OpenWrt / Unlock | Mức rủi ro |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for dev in devices_doc["devices"]:
        dev_link = f"[**{escape_cell(dev['name'])}**]({dev['doc']})"
        dts_urls = dev.get("dts_urls") or []
        dts_links = " · ".join(f"[DTS {i + 1}]({u})" for i, u in enumerate(dts_urls))
        for rev in dev["revisions"]:
            ram_flash = f"{escape_cell(rev['ram'])} / {escape_cell(rev['flash'])}"
            wifi_ports = f"{escape_cell(rev['wifi'])}; {escape_cell(rev['ports'])}"
            status = (
                f"**OpenWrt:** {escape_cell(rev['openwrt_status'])}<br>"
                f"**Unlock:** {escape_cell(rev['unlock_status'])}"
            )
            if dts_links:
                status += f"<br>**DTS:** {dts_links}"
            lines.append(
                f"| {dev_link} | {escape_cell(rev['rev'])} | {escape_cell(evidence_cell(rev))} | "
                f"{escape_cell(rev['soc'])} | {ram_flash} | {wifi_ports} | {status} | "
                f"{escape_cell(rev['risk_level'])} |"
            )
    return "\n".join(lines)


def render_builds_table(devices_doc: dict[str, Any]) -> str:
    lines = [
        "| Thiết bị | Bản build | Profile | Artifact | Ref | Checksum |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    found = False
    for dev in devices_doc["devices"]:
        builds = dev.get("builds") or []
        if not builds:
            continue
        dev_link = f"[{escape_cell(dev['name'])}]({dev['doc']})"
        for build in builds:
            found = True
            checksum = build.get("sha256") or "chưa gắn trong hub"
            lines.append(
                f"| {dev_link} | [{escape_cell(build['label'])}]({build['url']}) | "
                f"`{escape_cell(build['profile'])}` | `{escape_cell(build['artifact'])}` | "
                f"`{escape_cell(build['ref'])}` | {escape_cell(checksum)} |"
            )
    if not found:
        return "_Chưa có bản build nào được gắn profile._"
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
            "| Kho lưu trữ | Dòng máy hỗ trợ | Sao / Fork | Ngôn ngữ | Cập nhật | Mô tả kỹ thuật |",
            "| :--- | :--- | :-: | :--- | :--- | :--- |",
        ]
        for repo in cat_repos:
            archived_tag = " *(Archived)*" if repo["archived"] else ""
            if repo.get("unavailable") is True:
                archived_tag += " *(Nguồn tạm ẩn/404)*"
            repo_link = f"[`{escape_cell(repo['full_name'])}`]({repo['url']}){archived_tag}"
            models_str = ", ".join(escape_cell(m) for m in repo["models"])
            updated_date = repo["pushed_at"][:10]
            lines.append(
                f"| {repo_link} | {models_str} | {repo['stars']} / {repo['forks']} | "
                f"{escape_cell(repo['language'])} | {updated_date} | {escape_cell(repo['summary'])} |"
            )
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def replace_block(content: str, start_marker: str, end_marker: str, body: str) -> str:
    if content.count(start_marker) != 1 or content.count(end_marker) != 1:
        raise ValueError(f"Expected exactly one marker pair: {start_marker} .. {end_marker}")
    start_idx = content.find(start_marker)
    end_idx = content.find(end_marker)
    if end_idx < start_idx:
        raise ValueError(f"Malformed marker order: {start_marker} .. {end_marker}")
    before = content[: start_idx + len(start_marker)]
    after = content[end_idx:]
    return f"{before}\n{body}\n{after}"


def build_readme(readme_text: str, devices_doc: dict[str, Any], repos_doc: dict[str, Any]) -> str:
    rendered = replace_block(
        readme_text, COUNTS_START, COUNTS_END, render_counts(devices_doc, repos_doc)
    )
    rendered = replace_block(
        rendered, DEVICES_START, DEVICES_END, render_devices_table(devices_doc)
    )
    rendered = replace_block(
        rendered, BUILDS_START, BUILDS_END, render_builds_table(devices_doc)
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

    try:
        devices_doc = load_json(DEVICES_PATH)
        repos_doc = load_json(REPOS_PATH)
    except (OSError, ValueError) as exc:
        print(f"[ERROR] Failed to load catalog JSON: {exc}", file=sys.stderr)
        return 1

    errors = validate_data(devices_doc, repos_doc, ROOT)
    if errors:
        for err in errors:
            print(f"[ERROR] {err}", file=sys.stderr)
        return 1

    try:
        current_readme = README_PATH.read_text(encoding="utf-8")
        expected_readme = build_readme(current_readme, devices_doc, repos_doc)
    except (OSError, ValueError) as exc:
        print(f"[ERROR] README marker/read error: {exc}", file=sys.stderr)
        return 1

    if mode == "render":
        atomic_write_text(README_PATH, expected_readme)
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
