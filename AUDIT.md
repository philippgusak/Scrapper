# Publication audit | Books to Scrape

**19 December 2026 · Applied AI · Books project only**

I wanted a reviewer to be able to run Book Finder from a public clone without my laptop, a login or write access to my database. The first audit exposed two separate problems. The repository was private and the setup assumed access to my configuration. I made the sample the default and kept live reads optional.

| Audit stage | Evidence in this repository |
|---|---|
| 1. Run the required audit | [Initial record](https://github.com/philippgusak/Scrapper/commit/c004e87) with the exact prompt, scope and findings A1–A7 |
| 2. Review and act | [Decisions and corrections](#2-decisions-corrections-and-evidence) with reasons for changing or retaining each item |
| 3. Check again | [Repeat inspection](#3-repeat-publication-audit) and [anonymous clone](#public-check) with the demo result |

I used Codex for both read-only reviews and for help with testing, corrections and documentation. The execution results below come from separate test phases. This sanitized record stands on its own. The [README](README.md) contains the setup, demonstration, reflection and assistance disclosure.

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
| A3 | No confirmed private key found. Credential-like hits in `book-search/scripts/test-books.mjs` were fixtures. A personal author address appeared in Git metadata. | Do not publish private credentials. The author explicitly chose to keep the Git address and history. No private key rotation was indicated by this scan. |
| A4 | Local environment files, caches, installs and build folders were ignored. An untracked shortcut opened a private site. Historical CSVs duplicated some catalogue data. | Keep the shortcut out of Git. Explain the historical samples and identify the current data source. |
| A5 | `README.md` lacked a personal learning section, challenge narrative and explicit AI and starter-code disclosure. No visual demonstration file was present. | Add a reproducible short demo, concrete learning examples and attribution. |
| A6 | The owner setup in `README.md` did not clearly order SQL scripts. The shared database is read-only and the scraper required writer credentials. | Separate viewing, previewing a scrape and owner writes. Specify that setup revokes anonymous access. |
| A7 | No project `AUDIT.md` or completed follow-up evidence. | Record the first pass, decisions, subsequent changes, repeat audit and remaining limitations. Keep the evidence here so it can be reviewed directly from GitHub. |

## Separate baseline tests

A fresh authenticated Windows clone installed successfully with explicit Python and Node executables. The initial 22 Python and 8 Node tests, TypeScript and build passed. ESLint reported two errors and one warning in `book-search/app/book-explorer.tsx`. The package scan reported 36 affected npm entries (4 critical, 13 high, 18 moderate, 1 low). The Python scan flagged the bundled pip 25.0.1. Package findings indicate risk, not proof of exploitation.

Seven listing pages covered the first 130 product URLs. All eight non-image fields matched on 130 detail-page comparisons. All 130 stored image links responded as images. 129 image URLs differed from the detail gallery because the backfill uses listing thumbnails. The browser displayed 130 records and the README filter returned one expected result.

Live Supabase checks confirmed 130 distinct UPCs, row-level security enabled and no anonymous insert, update, delete or truncate privileges on books. The ninth public field was the image URL. The extra creation timestamp was inaccessible. In isolated PGlite with stand-in roles, two imports and a restart retained 130 rows. Duplicate keys, invalid stock, rating and price were rejected. A separate adapter test using the real scraper produced counts 10, 10 and 12. This did not test a newly provisioned hosted Supabase project.

## Scope limits

Pattern checks can miss secrets. Deleted remote history, private infrastructure and files outside this project were not certified. The other two course projects are outside this record. No assertion about a complete course submission follows from this project alone.

## 2. Decisions, corrections and evidence

The first audit was recorded in [c004e87](https://github.com/philippgusak/Scrapper/commit/c004e87). I prioritised problems that would stop another person from testing the project or expose unnecessary information. The original issue IDs above connect the decisions to the changes below.

| Issue | What changed and why | Follow-up evidence |
|---|---|---|
| A1 | Separate GitHub access from the private hosted site. A reviewer can run the app locally. | The repository changed from HTTP 404 to HTTP 200 without login. The [public clone](#public-check) reproduced the sample run. |
| A2 | [e8736e2](https://github.com/philippgusak/Scrapper/commit/e8736e2) replaced the real public configuration with placeholders and added the 130-row sample. | Both files now use placeholders. Browser tests confirmed sample and live labels, 130 books each and the same filtered result. The public key remains in older history by design. It does not grant writes. |
| A3 | Retain the approved commit identity. Keep writer credentials in the ignored root environment. | No confirmed private key found on rescan. The local interface accepts a publishable key only. Direct requests for the local configuration returned 403. |
| A4 | [46f9f43](https://github.com/philippgusak/Scrapper/commit/46f9f43) ignores the private shortcut and separately distributed configuration. | Git ignored both. Historical CSVs are retained to show the progression from 10 to 130. They are not loaded by the current application. |
| A5 | Added the reflection, AI disclosure, limitations, attribution, project history and [runnable demonstration](book-search/scripts/demo.mjs). | The demo went from 130 to 2 title matches to 1 combined match, then back to 130. The browser returned the same book, GBP 51.77, three stars and 22 copies. |
| A6 | Added a credential-free scraper preview, setup order and distinct reader/writer instructions. | Live preview at offset 19 returned It's Only the Himalayas and In Her Wake. A regression test prevents the preview from opening a database connection. |
| A7 | Linked the [initial audit](https://github.com/philippgusak/Scrapper/commit/c004e87) to the [follow-up record](https://github.com/philippgusak/Scrapper/commit/7e5a455). | The [publication record](https://github.com/philippgusak/Scrapper/commit/9a0c8f4) adds the anonymous clone and sample run after the repeat audit. |

### Additional issues found during testing

- [a95c924](https://github.com/philippgusak/Scrapper/commit/a95c924) updated dependencies and the lockfile, removed unused Drizzle migration tooling and pinned the transitive fflate package to 0.8.4. The first update still left findings. After the final update, npm audit reported zero. Upgrading pip in the fresh environment resolved the Python advisory findings.
- The initial lint check failed on loading data and internal navigation. The interface now cancels stale fetches and uses an in-page link. Remote cover images retain a narrowly documented lint exception because the local app has no image proxy.
- A successful build initially hid a startup failure on Windows. The Cloudflare development runtime failed to spawn. [46f9f43](https://github.com/philippgusak/Scrapper/commit/46f9f43) moved local development to a loopback-only Vite server sharing the React interface and Supabase reader. The private hosted Worker remains a separate build.
- The two types of cover URL were kept. They serve different image sizes, and the links worked. I documented the difference instead of rewriting 130 rows solely to make the URLs match.

### Separate functional retest on Windows

| Check | Result on 19 December 2026 |
|---|---|
| Fresh install | Python 3.12.14, Node 24.24.0, npm 11.21.1. Clean virtual environment and lockfile install succeeded. |
| Unit tests | 23 Python and 8 JavaScript tests passed. |
| Quality | ESLint, TypeScript and the production build exited successfully. Build tools still printed non-blocking source-map and future configuration warnings. |
| Dependency checks | npm audit and pip-audit reported no known vulnerabilities in the tested sets. This is time-specific. |
| Sample browser test | Without configuration, 130 books loaded. Light + Poetry + GBP 50-55 + 3 or higher returned A Light in the Attic. Reset restored 130. |
| Live browser test | The separate public configuration returned 130 books. The same combined filters and Refresh retained one result. POST to the local catalogue returned 405. |

## 3. Repeat publication audit

On 19 December 2026 Codex reran the exact prompt above from the project root at [46f9f43](https://github.com/philippgusak/Scrapper/commit/46f9f43). It used read-only file and Git inspection. There was no execution of project code, editing, committing, pushing or printing of secret values during that phase. This record was updated afterwards.

- **Files and history.** Checked 147 tracked files and 190 distinct file versions reachable from the ten commits on main. The working tree was clean. No tracked files matched the exclusion rules. Local secrets, builds and dependency folders were excluded.
- **Credentials and privacy.** No confirmed private credential was found. The prior public key is present in history, absent from the current configuration examples. Other matches were synthetic tests, project links and the starter's mock identity. No confidential value is reproduced here.
- **Documentation.** Both guides, example files, dependencies, the demo and reflection were present. Relative documentation links resolved. The setup distinguishes the shared read path from the owner's write path.
- **Remaining limitations.** The sample does not update automatically. Live mode needs a running database. A new hosted tenant, macOS, Linux and visual identity of every cover were not verified. The private hosted app was not redeployed. The checks cannot rule out every security issue.

<a id="public-check"></a>

## 4. Publication check · 19 December 2026

**A1 resolved.** After the repeat audit, the repository was made public. The same GitHub page that had returned 404 returned HTTP 200 without authentication. A new clone with credential helpers disabled and no interactive login checked out [7e5a455](https://github.com/philippgusak/Scrapper/commit/7e5a455) with a clean working tree. Running the following from the clone root reproduced the sample demonstration without installing npm dependencies.

```text
node book-search/scripts/demo.mjs
Books in the Supabase snapshot: 130
Title contains "Light" -> 2 matches
Poetry -> 1 matches
GBP 50 to 55 -> 1 matches
At least 3 stars -> 1 matches
A Light in the Attic | GBP 51.77 | 3 stars | 22 available
Reset -> 130 books
```

The product URL line is omitted from this excerpt. This final check demonstrates public access and the runnable sample. The full installation and browser tests were performed on the corrected project copy before publication.

A second anonymous checkout at [9a0c8f4](https://github.com/philippgusak/Scrapper/commit/9a0c8f4) reproduced the same sequence of 130, 2, 1 and 130 books. The final history check for that revision covered 192 distinct file versions across 12 commits. These checks refer to that revision. Later documentation edits are outside the measured counts.

### Visual follow-up after publication

I added [three screenshots](README.md#book-finder-in-action) to make the runnable demonstration easier to check. The live endpoint returned HTTP 200 with 130 rows and 130 distinct UPCs. I repeated the search for Light with Poetry, £50–55 and at least three stars. The single result matched the displayed database row for *A Light in the Attic* (£51.77, three stars, 22 available).

The third image shows a read-only table prepared from the live response. It displays six public fields for ten books. No database settings, keys or account details appear in the images. This was a targeted demonstration check after the two audit passes.

## Evidence by course criterion

| Criterion | Where to verify it |
|---|---|
| Completion and process (30%) | [Development timeline](README.md#how-the-project-evolved), [data flow](README.md#how-the-data-moves) and [database schema](setup_supabase.sql) |
| Documentation and reproducibility (25%) | [Local setup](README.md#run-book-finder-locally-assessment), [demonstration](README.md#one-minute-demonstration), [preview](README.md#try-the-scraper-without-credentials) and [database setup](README.md#reproduce-writes-in-your-own-supabase-project) |
| Git and repository (20%) | [Exclusions](.gitignore), [lockfile](book-search/package-lock.json), [configuration example](book-search/.dev.vars.example) and linked commits above |
| Audit and follow-through (15%) | [Decisions A1–A7](#2-decisions-corrections-and-evidence), [functional retest](#separate-functional-retest-on-windows), [repeat inspection](#3-repeat-publication-audit) and [public check](#public-check) |
| Learning and reflection (10%) | [What I learned](README.md#what-i-learned) and [limitations and assistance](README.md#limitations-and-assistance) |
