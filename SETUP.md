# Profile maintenance

The profile is published from the root `README.md` on `main`. No hosting service,
personal access token, npm install, or additional repository secret is required.

## Automatic visuals

[Refresh profile visuals](https://github.com/brynpamungkas/brynpamungkas/actions/workflows/profile-visuals.yml)
runs daily at **02:17 UTC / 09:17 WIB**. GitHub may delay scheduled runs.
Relevant changes on `main` also trigger it; generated asset commits do not.

To refresh manually, open the workflow, choose **Run workflow**, and select `main`, or:

```bash
gh workflow run profile-visuals.yml --ref main --repo brynpamungkas/brynpamungkas
gh run list --repo brynpamungkas/brynpamungkas --limit 5
```

- `statistics` uses a Python standard-library generator and GitHub REST APIs.
  It paginates public owned repositories, excludes private repositories and forks,
  includes archives, and sums GitHub-reported language bytes across that scope.
  Stars and forks mean **received by those repositories**, not stars given.
  Followers are the public account follower count. Notebook bytes can dominate
  the language chart; this is not a ranking of skill or a count of lines written.
- `snake` uses the SHA-pinned `Platane/snk/svg-only` v3 action and the contribution
  calendar visible to `GITHUB_TOKEN`. It is not an authenticated report of private
  work. Theme selection uses GitHub-supported `<picture>` markup.
- Both generators run independently with read-only repository permissions.
  Only `publish` has `contents: write`. It downloads successful artifacts,
  validates assets, and commits only the generated files. A failed component
  keeps its previous valid assets while the other component can still publish.
  The overall run still shows the failed job: inspect logs rather than ignoring it.
- `assets/metrics.json` contains the aggregate public API snapshot behind both
  cards. Counts are never fabricated, and API failures do not create error cards.
  The snapshot date is UTC; SVG rendering is deterministic for the same snapshot.
- Actions are pinned to full commit SHAs. Review upstream releases periodically
  and update pins deliberately after testing. The existing, tested checkout v6
  is retained; artifact upload/download use verified v7.0.2/v8.0.2 releases.

GitHub disables scheduled workflows in public repositories after 60 days without
repository activity. Check the Actions page if updates stop, and re-enable the
workflow if GitHub has marked it inactive. No account-wide security change is needed.
Branch protection, if added later, must allow the publication strategy or it must
be adapted to an approved pull-request process; do not bypass protection.

### Local checks

Run from the repository root with Python 3.10 or newer:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/generate_stats.py
python3 scripts/validate_profile.py
actionlint
git diff --check
```

The generator works without authentication within GitHub's public API rate limit.
CI uses the automatically provided `GITHUB_TOKEN` for a higher limit. If running
locally with credentials, use secure environment injection; never put a token in
a file, README, command-line argument, or chat. The validator intentionally checks
that cards match the saved snapshot and that the header and snakes are animated.

## Adding a university project

1. Publish the repository and confirm that its source and README support the description.
2. Add a block to **Featured Projects**, immediately above its hidden example comment:

   ```markdown
   **[Project · Course](https://github.com/brynpamungkas/REPOSITORY)**<br />
   Verified purpose; team context and your documented contribution.<br />
   **Stack:** Actual technologies
   ```

   Keep `<br />` on the first two lines for explicit Markdown line breaks.
   Separate projects with a blank line; text blocks remain readable on phones.

3. Prefer substantial course projects; keep the shortlist selective. Link a team
   repository or fork honestly, and do not imply sole ownership of team work.
4. Add tools to **Technical Toolkit** only after hands-on use. Update role end dates
   and achievements when circumstances change. Microsoft training is not evidence
   of an official certification examination pass.
5. Preview the Markdown, run the local checks, commit, and push. The workflow will
   validate and refresh visuals after README changes.

### Commit convention

Use Conventional Commits for new work: `feat(profile): ...`, `fix(actions): ...`,
`test(stats): ...`, or `docs(profile): ...`. Automated refreshes use
`chore(assets): refresh profile visuals`. Do not rewrite published commits just
to rename historical messages.

## Technology and project evidence

Reviewed on **2026-12-07**. Public repository contents and the owner's supplied
experience determine the profile wording; dependencies alone are not proficiency claims.

| Evidence | What it supports |
| --- | --- |
| [KlimPooL README](https://github.com/brynpamungkas/IF2150-RPL-K02-G08#readme), [`src/package.json`](https://github.com/brynpamungkas/IF2150-RPL-K02-G08/blob/main/src/package.json), [`AksiService.ts`](https://github.com/brynpamungkas/IF2150-RPL-K02-G08/blob/main/src/server/services/AksiService.ts) | Team course project, documented campaign/verification scope, TypeScript, Next.js, React, MySQL, Vitest |
| [UNI! README and source](https://github.com/brynpamungkas/IF1221_G22_hintDropAllinstrcton) | GNU Prolog, classic and team tournament game modes, collaborative IF1221 project |
| [`vrptwSariRoso.py`](https://github.com/brynpamungkas/Source-code-for-discrete-mathematics-paper/blob/main/vrptwSariRoso.py) | Python, NumPy, Matplotlib, scikit-learn, A* route exploration and decision-tree prioritization |
| [PRISMA](https://github.com/brynpamungkas/ICC-2026---PRISMA), `requirements.txt`, `backend/app/main.py`, `backend/app/sqlguard/` | FastAPI, SQLite, pytest, local question answering with SQL validation |
| [GDGoC Module 1](https://github.com/brynpamungkas/gdgoc-ai-module-1), [Module 2](https://github.com/brynpamungkas/gdgoc-ai-module-2), [Module 3](https://github.com/brynpamungkas/gdgoc-ai-module-3) notebooks | Jupyter, pandas, NumPy, seaborn, Matplotlib, scikit-learn |
| [NYAWANG research notebook](https://github.com/brynpamungkas/NYAWANG-Deliverables/blob/main/NYAWANG_Notebook.ipynb) | PyTorch usage in a public research notebook |
| [DJPb automation source](https://github.com/brynpamungkas/DJPb-Kementrian-Keuangan-RI/blob/main/Otomatisasi%20Cleansing%20Return%20SP2D/processReturnSP2D.py) | pandas, NumPy, openpyxl, Excel-based cleansing and reporting workflows |
| [Academic TeX source](https://github.com/brynpamungkas/UTS-SEMESTER-3) and public Git history | LaTeX, Git, GitHub |
| Owner-provided background | C++ fundamentals, internship responsibilities, education, honors, training, and organizational roles |

The simpler Study Journey and GDGoC learning repositories were reviewed but are not
featured ahead of major coursework. No claim is made that PRISMA itself earned a
particular award, or that one person authored every component.

## Original workflow registration diagnosis

Before changes, the file existed at `.github/workflows/profile-visuals.yml` on
`main`, was plain ASCII, and passed **actionlint v1.7.12**. Actions was enabled,
third-party actions were allowed, the branch was unprotected, and all action inputs
matched their published metadata. The workflow registry returned
`{"total_count":0,"workflows":[]}`; manual dispatch by filename returned HTTP 404.

The original workflow had only manual and scheduled triggers. Its creation at
07:59 UTC was after that day's 02:17 UTC schedule, and the upload did not match a
push trigger. A minimal commit adding only a path-filtered `push` trigger caused
GitHub to register the workflow immediately. The original generator actions then
[completed successfully](https://github.com/brynpamungkas/brynpamungkas/actions/runs/47779214203),
without any action-version or repository-permission changes.

This verifies the registration/bootstrap problem and its fix. GitHub does not
expose why its backend had not indexed the earlier schedule/manual-only file;
that internal cause cannot be established from repository APIs. The initial 404
was not evidence of malformed YAML or a broken third-party action.

The later replacement of the statistics action is a separate maintainability
improvement: fewer dependencies, explicit public-only scope, auditable data,
consistent styling, and regression tests.

## Rendering dependencies

Core visuals are local SVGs. The animated circuit header and motto footer retain
the original custom identity and navy/cyan/violet palette. `footer-mobile.svg`
uses the same identity with three readable motto lines on viewports up to 600px;
the original desktop footer remains unchanged.
Contact badges use [Shields.io](https://shields.io/); the toolkit strip uses
[Skill Icons](https://github.com/tandpfun/skill-icons) with documented icon IDs.
These small external images have descriptive alt text and accompanying text links.
Their upstream availability is outside this repository's control. If one becomes
unreliable, replace it with a licensed local asset rather than adding another service.
