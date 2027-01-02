#!/usr/bin/env python3
"""Sync live GitHub repository metadata (stars, forks, pushed_at, archived)
into data/repos.json using a single batched GitHub GraphQL API request.

Single responsibility: only updates data/repos.json (run scripts/catalog.py --render afterwards).
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
REPOS_PATH = ROOT / "data" / "repos.json"
GRAPHQL_URL = "https://api.github.com/graphql"
HTTP_TIMEOUT_SECONDS = 15


def build_graphql_query(repo_names: list[str]) -> str:
    fields: list[str] = []
    for idx, full_name in enumerate(repo_names):
        if "/" not in full_name:
            raise ValueError(f"Invalid repo full_name: {full_name}")
        owner, name = full_name.split("/", 1)
        if not (re.fullmatch(r"[A-Za-z0-9_.-]+", owner) and re.fullmatch(r"[A-Za-z0-9_.-]+", name)):
            raise ValueError(f"Unsafe repo full_name: {full_name}")
        fields.append(
            f'  r{idx}: repository(owner: "{owner}", name: "{name}") {{ '
            "nameWithOwner stargazerCount forkCount pushedAt isArchived primaryLanguage { name } }"
        )
    return "query {\n" + "\n".join(fields) + "\n}"


def fetch_graphql(query: str, token: str, timeout: int = HTTP_TIMEOUT_SECONDS) -> dict[str, Any]:
    payload = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "User-Agent": "Doanduy09-viettel-router-hub-sync/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
    return json.loads(raw)


def apply_graphql_results(
    repos_doc: dict[str, Any], gql_response: dict[str, Any]
) -> tuple[int, bool, list[str]]:
    data = gql_response.get("data") or {}
    errors = gql_response.get("errors") or []
    error_by_alias: dict[str, str] = {}
    for err in errors:
        if isinstance(err, dict):
            path = err.get("path")
            if isinstance(path, list) and path and isinstance(path[0], str):
                error_by_alias[path[0]] = str(err.get("type") or "ERROR")
    updated = 0
    changed = False
    missing: list[str] = []
    for idx, repo in enumerate(repos_doc.get("repos", [])):
        alias = f"r{idx}"
        node = data.get(alias)
        full_name = repo.get("full_name") if isinstance(repo.get("full_name"), str) else f"repos[{idx}]"
        is_unavailable = repo.get("unavailable") is True
        if not isinstance(node, dict):
            # Never wipe existing stats on NOT_FOUND or transient GraphQL/token errors
            if error_by_alias.get(alias) == "NOT_FOUND" and not is_unavailable:
                missing.append(full_name)
            elif not is_unavailable:
                missing.append(full_name)
            continue
        got_name = node.get("nameWithOwner")
        if isinstance(got_name, str) and got_name.lower() != full_name.lower():
            missing.append(full_name)
            continue
        if is_unavailable:
            repo["unavailable"] = False
            changed = True
        if isinstance(node.get("stargazerCount"), int) and repo.get("stars") != node["stargazerCount"]:
            repo["stars"] = node["stargazerCount"]
            changed = True
        if isinstance(node.get("forkCount"), int) and repo.get("forks") != node["forkCount"]:
            repo["forks"] = node["forkCount"]
            changed = True
        if isinstance(node.get("pushedAt"), str) and node["pushedAt"] and repo.get("pushed_at") != node["pushedAt"]:
            repo["pushed_at"] = node["pushedAt"]
            changed = True
        if isinstance(node.get("isArchived"), bool) and repo.get("archived") != node["isArchived"]:
            repo["archived"] = node["isArchived"]
            changed = True
        if "primaryLanguage" in node:
            lang_obj = node.get("primaryLanguage")
            new_lang = str(lang_obj["name"]) if isinstance(lang_obj, dict) and lang_obj.get("name") else "N/A"
            if repo.get("language") != new_lang:
                repo["language"] = new_lang
                changed = True
        updated += 1
    if updated > 0 and changed and not missing:
        repos_doc["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return updated, changed, missing


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("[ERROR] GITHUB_TOKEN environment variable is required.", file=sys.stderr)
        return 1

    repos_doc = json.loads(REPOS_PATH.read_text(encoding="utf-8"))
    repo_names = [r["full_name"] for r in repos_doc.get("repos", [])]
    if not repo_names:
        print("[ERROR] No repositories found in data/repos.json", file=sys.stderr)
        return 1

    query = build_graphql_query(repo_names)
    try:
        response = fetch_graphql(query, token)
    except urllib.error.HTTPError as exc:
        print(f"[ERROR] GitHub GraphQL HTTP {exc.code}: {exc.reason}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f"[ERROR] Network/timeout error querying GitHub GraphQL: {exc}", file=sys.stderr)
        return 1

    if response.get("errors"):
        print(
            f"[WARN] GraphQL returned partial errors ({len(response['errors'])}): "
            f"{response['errors'][0].get('message', 'unknown')}",
            file=sys.stderr,
        )

    updated, changed, missing = apply_graphql_results(repos_doc, response)
    if missing:
        print(
            "[ERROR] GitHub returned no repository node for: " + ", ".join(missing),
            file=sys.stderr,
        )
        for name in missing:
            print(f"[ERROR] missing repository: {name}", file=sys.stderr)
        print(
            "[ERROR] Refusing to write data/repos.json while any catalog repo is missing or renamed.",
            file=sys.stderr,
        )
        return 1
    if updated == 0:
        print("[ERROR] GraphQL returned 0 valid repository records; refusing to write stale data.", file=sys.stderr)
        return 1
    if not changed:
        print(f"[OK] Checked {updated}/{len(repo_names)} repositories via 1 GraphQL request (no metadata changes).")
        return 0
    fd, tmp_name = tempfile.mkstemp(dir=str(REPOS_PATH.parent), prefix=".repos.json.", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(repos_doc, indent=2, ensure_ascii=False) + "\n")
        os.replace(tmp_path, REPOS_PATH)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise
    print(f"[OK] Synced {updated}/{len(repo_names)} repositories via 1 GraphQL request (metadata updated).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
