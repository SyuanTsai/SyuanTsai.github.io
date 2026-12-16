from __future__ import annotations

import sys
import tempfile
import textwrap
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_posts import (  # noqa: E402
    load_taxonomy_registry,
    parse_front_matter,
    post_output_url,
    validate_article_structure,
    validate_document,
    validate_post_taxonomy,
    validate_repository,
)
from verify_generated_seo import HeadMetadataParser, verify_post  # noqa: E402
from verify_rendered_word_breaks import verify as verify_word_breaks  # noqa: E402
from verify_unlisted_preview import (  # noqa: E402
    PreviewHtmlParser,
    verify as verify_unlisted_preview,
)


class ArticleValidationTests(unittest.TestCase):
    def write_document(self, root: Path, relative_path: str, content: str) -> Path:
        path = root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(content).lstrip(), encoding="utf-8")
        return path

    def test_repository_posts_follow_the_complete_article_contract(self) -> None:
        post_directory = ROOT / "_posts"
        post_paths = {*post_directory.glob("*.md"), *post_directory.glob("*.markdown")}
        errors, post_count, _ = validate_repository(ROOT)

        self.assertEqual(len(post_paths), post_count)
        self.assertEqual([], errors)

    def test_taxonomy_requires_one_registered_category_and_one_to_five_tags(self) -> None:
        registered_categories, registered_tags = load_taxonomy_registry(ROOT)
        document = parse_front_matter(
            ROOT / "_posts/2025-12-14-code-review-alignment-for-long-term-maintenance.markdown"
        )

        self.assertEqual(
            [],
            validate_post_taxonomy(document, registered_categories, registered_tags),
        )

    def test_parses_inline_lists_and_nested_image(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image = root / "assets/images/posts/example/cover.svg"
            image.parent.mkdir(parents=True)
            image.write_text("<svg/>", encoding="utf-8")
            path = self.write_document(
                root,
                "_posts/2026-08-29-valid-post.markdown",
                """
                ---
                title: "Valid post"
                date: 2026-08-29
                description: "A complete description."
                categories: [code]
                tags:
                  - testing
                  - jekyll
                image:
                  path: /assets/images/posts/example/cover.svg
                  alt: "Request flow"
                ---

                ## Result

                ![Request flow](/assets/images/posts/example/cover.svg){: width="960" height="360" }

                ```text
                ok
                ```
                """,
            )

            document = parse_front_matter(path)

            self.assertEqual(["code"], document.fields["categories"])
            self.assertEqual(["testing", "jekyll"], document.fields["tags"])
            self.assertEqual("Request flow", document.fields["image"]["alt"])
            self.assertEqual([], validate_document(document, "post", root))

    def test_body_image_requires_intrinsic_dimensions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "_posts/2026-08-29-image-without-size.markdown",
                """
                ---
                title: "Image without size"
                date: 2026-08-29
                description: "The body image does not reserve layout space."
                ---

                ## Result

                ![Request flow](/assets/images/posts/example/request-flow.svg)
                """,
            )

            errors = validate_document(parse_front_matter(path), "post", root)

            self.assertTrue(any("原始像素尺寸" in error for error in errors))

    def test_published_post_requires_h2_for_toc_layout(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "_posts/2026-08-29-post-without-section.markdown",
                """
                ---
                title: "Post without section"
                date: 2026-08-29
                description: "The post cannot produce a stable table of contents."
                ---

                Opening text without any section heading.
                """,
            )

            errors = validate_document(parse_front_matter(path), "post", root)

            self.assertTrue(any("至少需要一個 H2" in error for error in errors))

    def test_body_rejects_manual_hard_line_breaks(self) -> None:
        cases = (
            ("First line<br>Second line", "HTML `<br>`"),
            ("First line  \nSecond line", "行尾雙空白"),
            ("First line\\\nSecond line", "行尾反斜線"),
        )

        for body, expected_error in cases:
            with self.subTest(body=body), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                path = self.write_document(
                    root,
                    "_posts/2026-08-29-hard-break.markdown",
                    "---\n"
                    'title: "Manual hard break"\n'
                    "date: 2026-08-29\n"
                    'description: "The prose uses a manual hard line break."\n'
                    "---\n\n"
                    f"{body}\n\n"
                    "## Result\n",
                )

                errors = validate_document(parse_front_matter(path), "post", root)

                self.assertTrue(any(expected_error in error for error in errors), errors)

    def test_body_allows_break_syntax_in_code_and_comments(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "_posts/2026-08-29-break-documentation.markdown",
                """
                ---
                title: "Break documentation"
                date: 2026-08-29
                description: "The article describes syntax without using it for layout."
                ---

                Inline `<br>` is documentation, not an HTML element.

                <!-- Do not use <br> or a trailing backslash\\ -->

                ```html
                <br>
                ```

                ## Result
                """,
            )

            errors = validate_document(parse_front_matter(path), "post", root)

            self.assertEqual([], errors)

    def test_natural_wrapping_contract_is_explicit(self) -> None:
        styles = (ROOT / "_sass/minima/custom-styles.scss").read_text(encoding="utf-8")
        config = (ROOT / "_config.yml").read_text(encoding="utf-8")
        template = (ROOT / "_templates/post.markdown").read_text(encoding="utf-8")
        guide = (ROOT / "docs/article-authoring.md").read_text(encoding="utf-8")
        post_layout = (ROOT / "_layouts/post.html").read_text(encoding="utf-8")
        word_breaks = (ROOT / "assets/js/article-word-breaks.js").read_text(
            encoding="utf-8"
        )

        self.assertNotIn(".post-content > p:not(:has(img))", styles)
        self.assertNotIn("max-width: 52em", styles)
        self.assertNotIn("text-wrap: pretty", styles)
        self.assertRegex(styles, r"\.post-content\s*\{[^}]*line-break: strict;")
        self.assertIn("--syuan-prose-width: 68rem", styles)
        self.assertRegex(
            styles,
            r"\.post-content > :where\(p, ul, ol, blockquote\)\s*\{"
            r"[^}]*max-inline-size: min\(100%, var\(--syuan-prose-width\)\);",
        )
        self.assertIn("@supports (word-break: auto-phrase)", styles)
        self.assertRegex(styles, r"\[data-word-segment\]\s*\{[^}]*white-space: nowrap;")
        self.assertNotIn(".post-content .keep-phrase", styles)
        self.assertRegex(styles, r"\.post-content a\.footnote\s*\{[^}]*display: inline;")
        self.assertRegex(config, r"kramdown:\s+hard_wrap: false")
        self.assertIn("不要依固定字數斷行", template)
        self.assertNotIn('class="keep-phrase"', template)
        self.assertIn("### 分段與自然換行", guide)
        self.assertIn("依文章內容欄寬度自然換行", guide)
        self.assertNotIn('class="keep-phrase"', guide)
        self.assertIn("&nbsp;<sup id=\"fnref", post_layout)
        self.assertIn("assets/js/article-word-breaks.js", post_layout)
        self.assertIn("Intl.Segmenter", word_breaks)
        self.assertIn('new Intl.Segmenter("zh-Hant"', word_breaks)
        self.assertIn('CSS.supports("word-break", "auto-phrase")', word_breaks)
        self.assertIn("joinsFollowingWord", word_breaks)
        self.assertIn("joinsPreviousWord", word_breaks)
        self.assertIn("startsPreviousWord", word_breaks)
        self.assertIn("hanNumerals", word_breaks)
        self.assertIn('querySelectorAll("p code, li code, blockquote code")', word_breaks)
        self.assertIn('"\\u00a0"', word_breaks)
        self.assertNotIn('".keep-phrase"', word_breaks)
        self.assertIn('".footnotes"', word_breaks)
        self.assertIn('"code"', word_breaks)
        self.assertIn('content.dataset.wordSegmentation = "native"', word_breaks)
        self.assertIn('content.dataset.wordSegmentation = "enhanced"', word_breaks)
        self.assertNotIn('content.dataset.wordSegmentation = "fallback"', word_breaks)

    def test_word_break_verifier_reports_unavailable_browser_features(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            html_path = Path(directory) / "article.html"
            html_path.write_text(
                '<main data-word-segmentation="unavailable"></main>',
                encoding="utf-8",
            )

            errors = verify_word_breaks(html_path, protected_words=set())

            self.assertEqual(1, len(errors))
            self.assertIn(
                "瀏覽器不支援 word-break: auto-phrase，且缺少 Intl.Segmenter",
                errors[0],
            )
            self.assertNotIn("未完成初始化", errors[0])

    def test_word_break_verifier_ignores_keep_phrase_in_text_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            html_path = Path(directory) / "article.html"
            html_path.write_text(
                """
                <main data-word-segmentation="native">
                  <p>寫作指南提到 keep-phrase 已不再使用。</p>
                  <pre><code>.keep-phrase { white-space: nowrap; }</code></pre>
                </main>
                """,
                encoding="utf-8",
            )

            self.assertEqual(
                [],
                verify_word_breaks(html_path, protected_words=set()),
            )

    def test_word_break_verifier_rejects_actual_keep_phrase_class(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            html_path = Path(directory) / "article.html"
            html_path.write_text(
                """
                <main data-word-segmentation="native">
                  <span class="example keep-phrase">不可拆片語</span>
                </main>
                """,
                encoding="utf-8",
            )

            errors = verify_word_breaks(html_path, protected_words=set())

            self.assertEqual(1, len(errors))
            self.assertIn("不應以手動不可拆片語干擾自然斷行", errors[0])

    def test_preview_parser_ignores_keep_phrase_in_text_content(self) -> None:
        parser = PreviewHtmlParser()

        parser.feed(
            """
            <p>寫作指南提到 keep-phrase 已不再使用。</p>
            <pre><code>.keep-phrase { white-space: nowrap; }</code></pre>
            """
        )

        self.assertFalse(parser.has_keep_phrase_class)

    def test_preview_parser_detects_actual_keep_phrase_class(self) -> None:
        parser = PreviewHtmlParser()

        parser.feed('<span class="example keep-phrase">不可拆片語</span>')

        self.assertTrue(parser.has_keep_phrase_class)

    def test_all_content_tables_fill_the_content_column(self) -> None:
        styles = (ROOT / "_sass/minima/custom-styles.scss").read_text(encoding="utf-8")
        guide = (ROOT / "docs/article-authoring.md").read_text(encoding="utf-8")
        base_layout = (ROOT / "_layouts/base.html").read_text(encoding="utf-8")

        self.assertRegex(
            styles,
            r"\.page-content \.table-scroll\s*\{[^}]*width: 100%;"
            r"[^}]*max-width: 100%;[^}]*overflow-x: auto;",
        )
        self.assertRegex(
            styles,
            r"\.page-content table\s*\{[^}]*display: table;[^}]*width: 100%;"
            r"[^}]*min-width: max-content;[^}]*max-width: none;",
        )
        self.assertNotRegex(
            styles,
            r"(?m)^  width: max-content;$",
        )
        self.assertIn(
            "replace: '<table', '<div class=\"table-scroll\"><table'",
            base_layout,
        )
        self.assertIn("replace: '</table>', '</table></div>'", base_layout)
        self.assertIn("所有表格都會自動填滿內容欄", guide)

    def test_css_asset_is_versioned_per_build(self) -> None:
        head = (ROOT / "_includes/head.html").read_text(encoding="utf-8")

        self.assertIn(
            "style.css' | relative_url }}?v={{ site.time | date: '%s' }}",
            head,
        )

    def test_toc_script_reveals_preallocated_sidebar(self) -> None:
        include = (ROOT / "_includes/post-toc.html").read_text(encoding="utf-8")
        script = (ROOT / "_includes/post-toc-script.html").read_text(encoding="utf-8")
        layout = (ROOT / "_layouts/post.html").read_text(encoding="utf-8")

        self.assertIn("post-toc--pending", include)
        self.assertNotRegex(include, r"\bdata-post-toc\b[^>]*\bhidden\b")
        self.assertIn('toc.classList.remove("post-toc--pending")', script)
        self.assertIn("include post-toc-script.html", layout)
        self.assertNotIn("assets/js/post-toc.js", layout)

    def test_missing_description_returns_actionable_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "_posts/2026-08-29-missing-description.markdown",
                """
                ---
                title: "Missing description"
                date: 2026-08-29
                ---

                ## Result
                """,
            )
            errors = validate_document(parse_front_matter(path), "post", root)

            self.assertTrue(any("description" in error and "缺少必要" in error for error in errors))

    def test_filename_and_front_matter_date_must_match(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "_posts/2026-08-28-wrong-date.markdown",
                """
                ---
                title: "Wrong date"
                date: 2026-08-29
                description: "The dates do not match."
                ---

                ## Result
                """,
            )
            errors = validate_document(parse_front_matter(path), "post", root)

            self.assertIn("檔名日期必須與 Front Matter `date` 相同", errors)

    def test_draft_cannot_be_stored_as_published_post(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "_posts/2026-08-29-hidden-post.markdown",
                """
                ---
                title: "Hidden post"
                date: 2026-08-29
                description: "This belongs in drafts."
                draft: true
                ---

                ## Result
                """,
            )
            errors = validate_document(parse_front_matter(path), "post", root)

            self.assertTrue(any("_drafts" in error for error in errors))

    def test_output_url_is_independent_from_taxonomy(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "_posts/2026-08-29-debugging-timeouts.markdown",
                """
                ---
                title: "Debugging timeouts"
                date: 2026-08-29
                description: "A URL example."
                categories: [code]
                ---

                ## Result
                """,
            )

            self.assertEqual(
                "/2026/08/29/debugging-timeouts.html",
                post_output_url(parse_front_matter(path)),
            )

    def test_article_structure_accepts_opening_citations_and_update_history(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "article-template-preview.markdown",
                """
                ---
                title: "Article structure"
                date: 2026-08-29
                last_modified_at: 2026-08-30
                description: "A complete article structure."
                ---

                Opening context with a source.[^official-source]

                ## Topic-specific section

                Main content.

                ## 參考資料

                [^official-source]: [Official source](https://example.com/official) — Publisher

                1. References are generated here
                {:footnotes}

                ## 更新紀錄

                | 日期 | 更新內容 |
                | --- | --- |
                | 2026-08-29 | 初版發布 |
                | 2026-08-30 | 補充官方來源 |
                """,
            )

            errors = validate_article_structure(
                parse_front_matter(path),
                require_citation=True,
            )

            self.assertEqual([], errors)

    def test_article_structure_requires_opening_and_final_section_order(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "invalid-structure.markdown",
                """
                ---
                title: "Invalid structure"
                date: 2026-08-29
                last_modified_at: 2026-08-29
                description: "The sections are out of order."
                ---

                ## 參考資料

                ## Topic after references

                ## 更新紀錄

                | 日期 | 更新內容 |
                | --- | --- |
                | 2026-08-29 | 初版發布 |
                """,
            )

            errors = validate_article_structure(parse_front_matter(path))

            self.assertTrue(any("起頭文字" in error for error in errors))
            self.assertTrue(any("最後兩個 H2" in error for error in errors))

    def test_article_structure_requires_latest_history_date_to_match_front_matter(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write_document(
                root,
                "wrong-modified-date.markdown",
                """
                ---
                title: "Wrong modified date"
                date: 2026-08-29
                last_modified_at: 2026-08-29
                description: "The latest dates do not match."
                ---

                Opening context.

                ## Topic

                Main content.

                ## 參考資料

                ## 更新紀錄

                | 日期 | 更新內容 |
                | --- | --- |
                | 2026-08-29 | 初版發布 |
                | 2026-08-30 | 補充內容 |
                """,
            )

            errors = validate_article_structure(parse_front_matter(path))

            self.assertIn("`last_modified_at` 必須與更新紀錄的最新日期相同", errors)

    def test_head_metadata_parser_reads_required_seo_elements(self) -> None:
        parser = HeadMetadataParser()
        parser.feed(
            """
            <html><head>
              <title>Article title | Site</title>
              <meta name="description" content="Article description">
              <link rel="canonical" href="https://example.com/article.html">
            </head><body></body></html>
            """
        )

        self.assertEqual("Article title | Site", parser.title)
        self.assertEqual(["Article description"], parser.descriptions)
        self.assertEqual(["https://example.com/article.html"], parser.canonicals)

    def test_verify_post_compares_generated_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            post = self.write_document(
                root,
                "_posts/2026-08-29-generated-metadata.markdown",
                """
                ---
                title: "Generated metadata"
                date: 2026-08-29
                description: "Metadata generated by the build."
                categories: [code]
                ---

                ## Result
                """,
            )
            output = root / "_site/2026/08/29/generated-metadata.html"
            output.parent.mkdir(parents=True)
            output.write_text(
                """
                <html><head>
                  <title>Generated metadata | Site</title>
                  <meta name="description" content="Metadata generated by the build.">
                  <link rel="canonical" href="https://example.com/2026/08/29/generated-metadata.html">
                </head><body></body></html>
                """,
                encoding="utf-8",
            )

            errors = verify_post(post, root, root / "_site", "https://example.com")

            self.assertEqual([], errors)

    def test_unlisted_preview_verifier_accepts_noindex_and_no_public_links(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            preview = site / "preview/article-template/index.html"
            preview.parent.mkdir(parents=True)
            preview.write_text(
                """
                <html><head>
                  <meta name="robots" content="noindex, nofollow, noarchive">
                </head><body>
                  <h1>初版文章範本預覽</h1>
                  <nav class="post-toc post-toc--pending" data-post-toc>
                    <h2>本文目錄</h2><ol></ol>
                  </nav>
                  <script>toc.classList.remove("post-toc--pending");</script>
                  <p>
                    Claim&nbsp;<sup id="fnref:a"><a class="footnote" href="#fn:a">1</a></sup>
                    &nbsp;<sup id="fnref:b"><a class="footnote" href="#fn:b">2</a></sup>
                    &nbsp;<sup id="fnref:c"><a class="footnote" href="#fn:c">3</a></sup>
                  </p>
                  <p>並建立資產索引。</p>
                  <h2>參考資料</h2>
                  <div class="footnotes" role="doc-endnotes">
                    <a class="reversefootnote" href="#fnref:a">back</a>
                    <a class="reversefootnote" href="#fnref:b">back</a>
                    <a class="reversefootnote" href="#fnref:c">back</a>
                  </div>
                  <h2>更新紀錄</h2>
                  <table class="update-history"><tbody><tr><td>2026-08-30</td><td>初版發布</td></tr></tbody></table>
                  <img src="https://github.com/user-attachments/assets/becf7d8d-5487-4f6c-b55e-23b80312e508"
                       alt="紫色火箭向右上方升空，尾部帶有橘色火焰"
                       width="120" height="120" loading="lazy">
                </body></html>
                """,
                encoding="utf-8",
            )
            (site / "index.html").write_text("<html><body>Home</body></html>", encoding="utf-8")

            self.assertEqual([], verify_unlisted_preview(site))


if __name__ == "__main__":
    unittest.main()
