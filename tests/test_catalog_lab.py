#!/usr/bin/env python3
"""Lab-first automated verification suite for viettel-router-hub."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import catalog  # noqa: E402
import sync_github_stats  # noqa: E402


class TestCatalogLab(unittest.TestCase):
    def setUp(self) -> None:
        self.devices_doc = catalog.load_json(catalog.DEVICES_PATH)
        self.repos_doc = catalog.load_json(catalog.REPOS_PATH)

    def test_real_catalog_valid(self) -> None:
        errors = catalog.validate_data(self.devices_doc, self.repos_doc, ROOT)
        self.assertEqual(errors, [], f"Unexpected validation errors: {errors}")

    def test_readme_in_sync(self) -> None:
        readme_text = catalog.README_PATH.read_text(encoding="utf-8")
        rendered = catalog.build_readme(readme_text, self.devices_doc, self.repos_doc)
        self.assertEqual(
            readme_text.replace("\r\n", "\n"),
            rendered.replace("\r\n", "\n"),
            "README.md drifted from data/*.json",
        )

    def test_rejects_duplicate_repo(self) -> None:
        repos_copy = copy.deepcopy(self.repos_doc)
        repos_copy["repos"].append(copy.deepcopy(repos_copy["repos"][0]))
        errors = catalog.validate_data(self.devices_doc, repos_copy, ROOT)
        self.assertTrue(any("duplicate full_name" in e for e in errors))

    def test_rejects_missing_revisions(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        dev_copy["devices"][0]["revisions"] = []
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("revisions" in e for e in errors))

    def test_rejects_broken_doc_reference(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        dev_copy["devices"][0]["doc"] = "docs/devices/nonexistent.md"
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("not found" in e for e in errors))

    def test_rejects_mismatched_repo_url(self) -> None:
        repos_copy = copy.deepcopy(self.repos_doc)
        repos_copy["repos"][0]["url"] = "https://github.com/other/wrong"
        errors = catalog.validate_data(self.devices_doc, repos_copy, ROOT)
        self.assertTrue(any("does not match full_name" in e for e in errors))

    def test_rejects_negative_stars(self) -> None:
        repos_copy = copy.deepcopy(self.repos_doc)
        repos_copy["repos"][0]["stars"] = -1
        errors = catalog.validate_data(self.devices_doc, repos_copy, ROOT)
        self.assertTrue(any("non-negative integer" in e for e in errors))

    def test_graphql_query_builder_and_apply(self) -> None:
        names = ["Doanduy09/Duydoan-IPQ-MDT", "diepkhoa/sdmc-nr3053-repo"]
        q = sync_github_stats.build_graphql_query(names)
        self.assertIn('r0: repository(owner: "Doanduy09", name: "Duydoan-IPQ-MDT")', q)
        self.assertIn('r1: repository(owner: "diepkhoa", name: "sdmc-nr3053-repo")', q)

        sample_doc = {
            "updated_at": "2026-01-01",
            "repos": [
                {
                    "full_name": "Doanduy09/Duydoan-IPQ-MDT",
                    "stars": 0,
                    "forks": 0,
                    "pushed_at": "2026-01-01T00:00:00Z",
                    "archived": False,
                    "language": "N/A",
                }
            ],
        }
        mock_gql = {
            "data": {
                "r0": {
                    "stargazerCount": 42,
                    "forkCount": 9,
                    "pushedAt": "2026-12-04T01:02:03Z",
                    "isArchived": False,
                    "primaryLanguage": {"name": "C"},
                }
            }
        }
        updated, changed, missing = sync_github_stats.apply_graphql_results(sample_doc, mock_gql)
        self.assertEqual(updated, 1)
        self.assertTrue(changed)
        self.assertEqual(missing, [])
        self.assertEqual(sample_doc["repos"][0]["stars"], 42)
        self.assertEqual(sample_doc["repos"][0]["forks"], 9)
        self.assertEqual(sample_doc["repos"][0]["language"], "C")

        updated_again, changed_again, missing_again = sync_github_stats.apply_graphql_results(
            sample_doc, mock_gql
        )
        self.assertEqual(updated_again, 1)
        self.assertFalse(changed_again)
        self.assertEqual(missing_again, [])

    def test_rejects_doc_path_traversal(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        dev_copy["devices"][0]["doc"] = "../README.md"
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("escapes repository root" in e for e in errors))

    def test_rejects_non_string_device_name(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        dev_copy["devices"][0]["name"] = 12345
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("must be a non-empty string" in e for e in errors))

    def test_rejects_invalid_dts_url(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        dev_copy["devices"][0]["dts_urls"] = ["http://insecure.example/test.dts"]
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("dts_urls" in e for e in errors))

    def test_graphql_zero_updated_detected(self) -> None:
        sample_doc = {"updated_at": "2026-01-01", "repos": [{"full_name": "a/b"}]}
        updated, changed, missing = sync_github_stats.apply_graphql_results(sample_doc, {"data": None})
        self.assertEqual(updated, 0)
        self.assertFalse(changed)
        self.assertEqual(missing, ["a/b"])

    def test_graphql_rejects_malformed_repo_name(self) -> None:
        with self.assertRaises(ValueError):
            sync_github_stats.build_graphql_query(["invalid-no-slash"])

    def test_rejects_invalid_calendar_timestamp(self) -> None:
        repos_copy = copy.deepcopy(self.repos_doc)
        repos_copy["repos"][0]["pushed_at"] = "2026-02-30T00:00:00Z"
        errors = catalog.validate_data(self.devices_doc, repos_copy, ROOT)
        self.assertTrue(any("invalid ISO-8601 UTC pushed_at" in e for e in errors))

    def test_rejects_bad_schema_version_and_category_value(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        dev_copy["schema_version"] = 99
        repos_copy = copy.deepcopy(self.repos_doc)
        repos_copy["categories"][0]["title"] = ""
        errors = catalog.validate_data(dev_copy, repos_copy, ROOT)
        self.assertTrue(any("schema_version" in e for e in errors))
        self.assertTrue(any("categories[" in e for e in errors))

    def test_rejects_duplicate_readme_markers(self) -> None:
        dup = (
            "<!-- BEGIN:A -->x<!-- END:A -->\n"
            "<!-- BEGIN:A -->y<!-- END:A -->\n"
        )
        with self.assertRaises(ValueError):
            catalog.replace_block(dup, "<!-- BEGIN:A -->", "<!-- END:A -->", "z")

    def test_graphql_maps_null_language_to_na(self) -> None:
        sample_doc = {
            "updated_at": "2026-01-01",
            "repos": [
                {
                    "full_name": "Doanduy09/Duydoan-IPQ-MDT",
                    "stars": 1,
                    "forks": 0,
                    "pushed_at": "2026-01-01T00:00:00Z",
                    "archived": False,
                    "language": "C",
                }
            ],
        }
        mock_gql = {
            "data": {
                "r0": {
                    "stargazerCount": 1,
                    "forkCount": 0,
                    "pushedAt": "2026-01-01T00:00:00Z",
                    "isArchived": False,
                    "primaryLanguage": None,
                }
            }
        }
        updated, changed, missing = sync_github_stats.apply_graphql_results(sample_doc, mock_gql)
        self.assertEqual(updated, 1)
        self.assertTrue(changed)
        self.assertEqual(missing, [])
        self.assertEqual(sample_doc["repos"][0]["language"], "N/A")


    def test_rejects_estimate_without_uncertainty(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        rev = dev_copy["devices"][0]["revisions"][0]
        rev["evidence"] = "estimate"
        rev.pop("source_url", None)
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("uncertainty marker" in e for e in errors))

    def test_rejects_dts_without_dts_urls(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        dev_copy["devices"][0].pop("dts_urls", None)
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("evidence 'dts' requires" in e for e in errors))

    def test_rejects_vendor_without_source_url(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        rev = dev_copy["devices"][0]["revisions"][0]
        rev["evidence"] = "vendor"
        rev.pop("source_url", None)
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("source_url" in e for e in errors))

    def test_rejects_unknown_device_id(self) -> None:
        repos_copy = copy.deepcopy(self.repos_doc)
        repos_copy["repos"][0]["device_ids"] = ["not-a-device"]
        errors = catalog.validate_data(self.devices_doc, repos_copy, ROOT)
        self.assertTrue(any("unknown device_id" in e for e in errors))

    def test_rejects_missing_doc_fragment(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        dev_copy["devices"][0]["doc"] = "docs/devices/viettel-32x6.md#missing-anchor"
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("fragment not found" in e for e in errors))

    def test_counts_follow_catalog_size(self) -> None:
        text = catalog.render_counts(self.devices_doc, self.repos_doc)
        self.assertIn(f"{len(self.devices_doc['devices'])} dòng thiết bị", text)
        self.assertIn(f"{len(self.repos_doc['repos'])} kho GitHub", text)

    def test_graphql_missing_node_does_not_mutate_stars(self) -> None:
        sample_doc = {
            "updated_at": "2026-01-01",
            "repos": [{"full_name": "gone/repo", "stars": 3, "forks": 1, "language": "C"}],
        }
        updated, changed, missing = sync_github_stats.apply_graphql_results(
            sample_doc, {"data": {"r0": None}}
        )
        self.assertEqual(updated, 0)
        self.assertFalse(changed)
        self.assertEqual(missing, ["gone/repo"])
        self.assertEqual(sample_doc["repos"][0]["stars"], 3)
        self.assertEqual(sample_doc["updated_at"], "2026-01-01")

    def test_accepts_github_pages_build_deeplink_and_rejects_foreign_url(self) -> None:
        dev_copy = copy.deepcopy(self.devices_doc)
        dev_copy["devices"][0]["builds"][0]["url"] = (
            "https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=NR3053"
        )
        self.assertEqual(catalog.validate_data(dev_copy, self.repos_doc, ROOT), [])

        dev_copy["devices"][0]["builds"][0]["url"] = "https://other.github.io/wrong-repo/?q=NR3053"
        errors = catalog.validate_data(dev_copy, self.repos_doc, ROOT)
        self.assertTrue(any("url must point at repo" in e for e in errors))

    def test_unavailable_repo_handling_and_schema(self) -> None:
        # 1) Unavailable repo returning null passes without mutating historical metadata
        sample_doc = {
            "updated_at": "2026-01-01",
            "repos": [
                {
                    "full_name": "active/repo",
                    "stars": 1,
                    "forks": 0,
                    "pushed_at": "2026-01-01T00:00:00Z",
                    "archived": False,
                    "language": "C",
                },
                {
                    "full_name": "gone/repo",
                    "stars": 5,
                    "forks": 2,
                    "pushed_at": "2025-06-30T12:08:38Z",
                    "archived": False,
                    "unavailable": True,
                    "language": "Python",
                },
            ],
        }
        updated, changed, missing = sync_github_stats.apply_graphql_results(
            sample_doc,
            {
                "data": {
                    "r0": {
                        "stargazerCount": 1,
                        "forkCount": 0,
                        "pushedAt": "2026-01-01T00:00:00Z",
                        "isArchived": False,
                        "primaryLanguage": {"name": "C"},
                    },
                    "r1": None,
                }
            },
        )
        self.assertEqual(updated, 1)
        self.assertFalse(changed)
        self.assertEqual(missing, [])
        self.assertEqual(sample_doc["repos"][1]["stars"], 5)
        self.assertTrue(sample_doc["repos"][1]["unavailable"])

        # 2) Unexpected null for active repo still fails closed
        _, _, missing_active = sync_github_stats.apply_graphql_results(
            sample_doc, {"data": {"r0": None, "r1": None}}
        )
        self.assertEqual(missing_active, ["active/repo"])

        # 3) Total GraphQL failure returns updated=0 and lists active repos as missing
        u0, _, m0 = sync_github_stats.apply_graphql_results(sample_doc, {"data": None})
        self.assertEqual(u0, 0)
        self.assertEqual(m0, ["active/repo"])

        # 4) Non-boolean unavailable flag is rejected by catalog schema
        repos_copy = copy.deepcopy(self.repos_doc)
        repos_copy["repos"][0]["unavailable"] = "true"
        errors = catalog.validate_data(self.devices_doc, repos_copy, ROOT)
        self.assertTrue(any("'unavailable' must be a boolean" in e for e in errors))

        # 5) README renders unavailable badge
        rendered = catalog.render_repos_sections(self.repos_doc)
        self.assertIn("Nguồn tạm ẩn/404", rendered)


if __name__ == "__main__":
    unittest.main()
