# Publication website

The public site is served from `main:/docs` by GitHub Pages at https://upv.github.io/Pavel-s_SDR/.

The reviewed report in `publications/5g-testbed-part-1/article.md` is the content source. The original eight-channel-5g-testbed.pdf remains the version of record and must retain its published SHA-256. Do not copy private experiment results, journals, credentials or workspace directories into the site.

The revised PDF psdr-tr-2026-001.pdf is an editorial update dated 21 December 2026. Its report number is PSDR-TR-2026-001. Keep its abstract and numbered references aligned with article.md and refresh SHA256SUMS whenever publication files change. The HTML builder copies both reviewed PDFs without modifying them.

To rebuild after a reviewed content or presentation change:

```sh
python3 -m pip install -r scripts/publications-requirements.txt
python3 scripts/build_publications.py
```

The builder copies an explicit public-file allowlist, converts the article to static HTML, renders the four existing diagrams as SVG, and writes citation metadata and a sitemap. Reviewed, versioned software descriptions are maintained separately in `site-assets/software.json`; `scripts/build_software.py` renders one static page per DOI with SoftwareSourceCode JSON-LD, scope, reproducibility notes and links to the archived release. The landing page and sitemap are generated from the same project list. Update those records only when a release's DOI and metadata are verified; preserve the distinction between source code and article publications. The SVG renderer supports the four reviewed diagram structures; changes to their topology require updating and checking its layout. No client-side library or analytics service is required. Commit the generated `docs/` output together with source changes.

Check all relative links and section anchors, compare the PDF hash with `publications/5g-testbed-part-1/SHA256SUMS`, and preview the home page and article on desktop and mobile before publishing. The root repository license is separate from the publication license. Preserve the third-party OpenAirInterface illustration credit and exception.

Pages uses **Deploy from a branch**, branch **main**, folder **/docs**. Search inclusion and ranking remain the responsibility of external search engines; a successful deployment does not establish indexing.

## Search service verification

`site-assets/search-verification.json` contains public website-verification values only. Copy the `content` value supplied by Google Search Console into `google_site_verification`, and the Bing `msvalidate.01` value into `bing_site_verification`. Leave unconfigured services as `null`. Never place passwords, personal access tokens, OAuth credentials or private keys in this file. Rebuild and commit the configuration together with the generated homepage; the verification tags are retained on later builds.

Use the URL-prefix property `https://upv.github.io/Pavel-s_SDR/`. After publishing a verification tag, confirm that it appears in the live homepage source, then complete verification in the service's dashboard. Submit `https://upv.github.io/Pavel-s_SDR/sitemap.xml`. The project-directory `robots.txt` does not govern the `upv.github.io` host, so its sitemap directive is not a substitute for direct submission.

The builder also publishes the IndexNow ownership file named after `indexnow_key`. Its public URL is `https://upv.github.io/Pavel-s_SDR/{indexnow_key}.txt`. For submissions use host `upv.github.io`, that URL as `keyLocation`, and only URLs within `/Pavel-s_SDR/`. A 200 receipt confirms notification, while 202 means key validation remains pending; neither proves search indexing. No recurring IndexNow submission is configured by the builder.
