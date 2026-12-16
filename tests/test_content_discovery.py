from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path, PurePath, PureWindowsPath


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from generate_discovery_pages import check, expected_pages  # noqa: E402
from validate_posts import discover_markdown, parse_front_matter, post_output_url  # noqa: E402


def repository_relative_key(path: PurePath, root: PurePath) -> str:
    return path.relative_to(root).as_posix()


class ContentDiscoveryTests(unittest.TestCase):
    def test_generated_taxonomy_and_archive_pages_are_current(self) -> None:
        taxonomy = json.loads((ROOT / "_data/taxonomy.json").read_text(encoding="utf-8"))
        expected_paths = {
            Path(group) / f"{entry['slug']}.markdown"
            for group in ("categories", "tags")
            for entry in taxonomy[group]
        }
        expected_paths.update(
            Path("archives") / path.name[:4] / f"{path.name[5:7]}.markdown"
            for path in discover_markdown(ROOT / "_posts")
        )
        pages = expected_pages(ROOT)

        self.assertEqual(expected_paths, set(pages))
        self.assertEqual([], check(ROOT, pages))

    def test_posts_have_unique_date_based_canonical_urls_and_keep_legacy_redirects(self) -> None:
        expected_redirects = {
            "_posts/2022-05-11-sql-server-merge.markdown": {
                "/mssql/2022/05/11/sql-server-merge.html",
                "/MSSQL/2022/05/11/sql-server-merge.html",
            },
            "_posts/2025-12-14-code-review-alignment-for-long-term-maintenance.markdown": {
                "/code/review/2025/12/14/Code-Review-Alignment-for-Long-Term-Maintenance.html",
                "/Code/2025/12/14/Code-Review-Alignment-for-Long-Term-Maintenance.html",
            },
            "_posts/2026-12-16-building-verifiable-ai-agent-workflows.markdown": set(),
            "_posts/2026-12-16-devfest-agent-factory-verified-workflow.markdown": set(),
        }
        canonical_urls: set[str] = set()
        redirects_by_post: dict[str, set[str]] = {}

        for path in discover_markdown(ROOT / "_posts"):
            post_key = repository_relative_key(path, ROOT)
            with self.subTest(post=post_key):
                document = parse_front_matter(path)
                year, month, day, slug = path.stem.split("-", 3)
                canonical_url = post_output_url(document)

                self.assertEqual(f"/{year}/{month}/{day}/{slug}.html", canonical_url)
                self.assertNotIn(canonical_url, canonical_urls)
                self.assertEqual(1, len(document.fields["categories"]))
                self.assertGreaterEqual(len(document.fields["tags"]), 1)

                canonical_urls.add(canonical_url)
                redirects_by_post[post_key] = set(document.fields.get("redirect_from", []))

        for post_key, redirects in expected_redirects.items():
            with self.subTest(post=post_key):
                self.assertIn(post_key, redirects_by_post)
                self.assertEqual(redirects, redirects_by_post[post_key])

    def test_legacy_redirect_lookup_uses_posix_keys_on_windows(self) -> None:
        root = PureWindowsPath("C:/repository")
        post = root / "_posts/2022-05-11-sql-server-merge.markdown"

        self.assertEqual(
            "_posts/2022-05-11-sql-server-merge.markdown",
            repository_relative_key(post, root),
        )

    def test_search_index_source_contains_only_required_public_fields(self) -> None:
        source = (ROOT / "search.json").read_text(encoding="utf-8")
        script = (ROOT / "assets/js/search.js").read_text(encoding="utf-8")

        for field in ("title", "description", "category", "tags", "date", "url"):
            self.assertIn(f'"{field}"', source)
        self.assertIn("post.title", script)
        self.assertIn("post.description", script)
        self.assertIn("post.tags", script)
        self.assertNotIn("post.content", source)

    def test_registered_taxonomy_slugs_are_unique_and_lowercase(self) -> None:
        taxonomy = json.loads((ROOT / "_data/taxonomy.json").read_text(encoding="utf-8"))

        for group in ("categories", "tags"):
            slugs = [entry["slug"] for entry in taxonomy[group]]
            self.assertEqual(len(slugs), len(set(slugs)))
            self.assertTrue(all(slug == slug.lower() for slug in slugs))

    def test_config_uses_supported_redirect_plugin_and_taxonomy_free_permalink(self) -> None:
        config = (ROOT / "_config.yml").read_text(encoding="utf-8")

        self.assertIn("permalink: /:year/:month/:day/:title:output_ext", config)
        self.assertIn("- jekyll-redirect-from", config)
        self.assertNotIn("permalink: /:categories/", config)

    def test_published_posts_leave_phrase_wrapping_to_the_browser(self) -> None:
        required_phrases = {
            "_posts/2022-05-11-sql-server-merge.markdown": (
                "更新目標資料",
                "queued updating replication",
                "`INSERT`、`UPDATE` 與 `DELETE`",
            ),
            "_posts/2025-12-14-code-review-alignment-for-long-term-maintenance.markdown": (
                "整體程式碼健康",
                "非必要建議",
                "理解成本只會更高、風險也更大",
            ),
        }

        for relative_path, phrases in required_phrases.items():
            source = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertNotIn('class="keep-phrase"', source)
            for phrase in phrases:
                with self.subTest(post=relative_path, phrase=phrase):
                    self.assertIn(phrase, source)


if __name__ == "__main__":
    unittest.main()
