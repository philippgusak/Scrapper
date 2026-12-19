# Publication audit | Books to Scrape

**19 December 2026 · Applied AI · Books project only**

The course asks for evidence of the original review, a decision about each finding and a repeated check after changes. This file records those stages separately. The independent installation and functional tests were outside the read-only audits.

## 1. Initial audit at [5f74481](https://github.com/philippgusak/Scrapper/commit/5f74481)

I used OpenAI Codex at the repository root with the following prompt from page 2 of the course Submission Guidelines.

```text
Audit this project for publication in a public GitHub repository.
Inspect project files, Git status, and tracked files where available.
Check for:
- Secrets, credentials, and personal or sensitive data.
- Files that should be excluded, including local configuration, caches,
  dependency folders, and generated files.
- Missing or unsuitable .gitignore rules.
- Missing dependencies, setup instructions, or configuration examples.
- A README covering purpose, data collection, persistence, user interaction,
  setup, learning, and limitations.
Do not print secret values, modify files, execute project code, commit,
or push.
Report:
1. Issues to resolve before publishing, with file locations.
2. Recommended improvements.
3. Steps to resolve each issue.
4. Anything you could not verify.
Distinguish confirmed issues from possible concerns. Finding no issues
does not prove the project is safe.
```

The initial read-only inspection covered Git status, ignore rules, file names and content patterns in 141 tracked files and 170 distinct file versions across six reachable commits. It included manual review of the main source files and instructions. No project code ran during this audit. No files were edited and no changes were committed or pushed during the audit.

| ID | Finding and location | Decision before publication |
|---|---|---|
| A1 | An anonymous visitor received HTTP 404. The authenticated clone worked. | Keep the repository private until after correction and re-audit. Then verify anonymous access separately. |
| A2 | `book-search/.dev.vars.example` contained a real public URL and publishable key. The root example already used placeholders. | Follow the placeholder rule in both examples. Make the interface usable even without configuration. |
| A3 | No confirmed private key found. Credential-like hits in `scripts/test-books.mjs` were fixtures. A personal author address appeared in Git metadata. | Do not publish private credentials. The author explicitly chose to keep the Git address and history. No private key rotation was indicated by this scan. |
| A4 | Local environment files, caches, installs and build folders were ignored. An untracked shortcut opened a private site. Historical CSVs duplicated some catalogue data. | Keep the shortcut out of Git. Explain the historical samples and identify the current data source. |
| A5 | `README.md` lacked a personal learning section, challenge narrative and explicit AI and starter-code disclosure. No visual demonstration file was present. | Add a reproducible short demo, concrete learning examples and attribution. |
| A6 | The owner setup in `README.md` did not clearly order SQL scripts. The shared database is read-only and the scraper required writer credentials. | Separate viewing, previewing a scrape and owner writes. Specify that setup revokes anonymous access. |
| A7 | No project `AUDIT.md` or completed follow-up evidence. | Record the first pass, decisions, subsequent changes, repeat audit and remaining limitations. Supply separate evidence with the submission. |

## Separate baseline tests

A fresh authenticated Windows clone installed successfully with explicit Python and Node executables. The initial 22 Python and 8 Node tests, TypeScript and build passed. ESLint reported two errors and one warning in `book-search/app/book-explorer.tsx`. The package scan reported 36 affected npm entries (4 critical, 13 high, 18 moderate, 1 low). The Python scan flagged the bundled pip 25.0.1. Package findings indicate risk, not proof of exploitation.

Seven listing pages covered the first 130 product URLs. All eight non-image fields matched on 130 detail-page comparisons. All 130 stored image links responded as images. 129 image URLs differed from the detail gallery because the backfill uses listing thumbnails. The browser displayed 130 records and the README filter returned one expected result.

Live Supabase checks confirmed 130 distinct UPCs, row-level security enabled and no anonymous insert, update, delete or truncate privileges on books. The ninth public field was the image URL. The extra creation timestamp was inaccessible. In isolated PGlite with stand-in roles, two imports and a restart retained 130 rows. Duplicate keys, invalid stock, rating and price were rejected. A separate adapter test using the real scraper produced counts 10, 10 and 12. This did not test a newly provisioned hosted Supabase project.

## Scope limits

Pattern checks can miss secrets. Deleted remote history, private infrastructure and files outside this project were not certified. The other two course projects are outside this record. No assertion about a complete course submission follows from this project alone.
