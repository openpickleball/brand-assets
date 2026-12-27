# Plan: State the license terms for the Markdown files in promo/ (issue #16)

Risk tier: Low. It changes three table rows in one documentation file, and nothing already licensed changes terms.

Domain skills: humanizer, invoke (public copy for non-technical readers). All code, UI, API, data, authentication, payments and email skills, not applicable because no code changes. Test-driven development, not applicable: the repository has no test suite, so the checks under Proof run before and after the change instead.

## Acceptance criteria

1. Every Markdown file in the repository is covered by a row in `LICENSE.md`, including `promo/README.md`, `promo/walkthrough-description.md` and `promo/audio/LICENSE.md`.
2. Those files are under CC BY 4.0, like the repository's other documentation.
3. Every other tracked file matches a row too.
4. The terms of files that already matched a row do not change, and `drafts/` and `tools/` stay listed as undecided.

## Decision on the terms

CC BY 4.0. The issue notes that the repository's other documentation uses it, and OPEN's `LICENSING.md` puts documentation under CC BY 4.0. The OPEN name inside these files stays unlicensed, which the section "The OPEN name, mark, and logo" already says.

## Files that change

- `LICENSE.md`, table only:
  - In the CC BY 4.0 row that starts with `colors.json`, replace the first cell with: `colors.json`, `docs/`, and every Markdown (`.md`) file in this repository, including this one
  - In the Apache-2.0 row, replace the first cell with: The workflows and the Dependabot configuration in `.github/`
  - Add a last row. First cell: `LICENSE-APACHE` and `LICENSE-CC-BY-4.0`. Second cell: The standard license texts, copied here for reference. They are not OPEN's work.
- This plan.

A general rule replaces the list of names so that a Markdown file added later is covered without another edit. The license text row is there because the check in the issue's third task found those two files match no row. The `.github/` row named only the workflows, which left out `.github/dependabot.yml`. That gap was found during implementation and added to this plan. Apache-2.0 is the license the repository already uses for its other automation files.

## Order of work

1. Run check B and see it fail.
2. Edit the table in `LICENSE.md`.
3. Run every check under Proof.

## Risks

- The Markdown rule could seem to clash with another row. No Markdown file is tracked in `logo/`, `icons/`, `images/`, `fonts/`, `drafts/`, `tools/` or `.github/`, and the `promo/` rows cover only music, images and videos, so nothing matches two rows with different terms.
- CC BY 4.0 can't be withdrawn from copies people already have. The user reviews and merges the change.
- Carlo Cirrincione wrote most of the text in the three `promo/` files, and contributors keep their copyright. No row covered these files when that text was added, so its author should confirm CC BY 4.0 on the pull request before it merges.

Not done: choosing a license for `drafts/` and `tools/`, which the issue puts out of scope.

## Proof

- A (criteria 1 and 3): prints nothing once the three rows are in place. The pattern mirrors the table, so read it against the table as well.

  ```bash
  git ls-files | grep -vE '^(logo|icons|fonts|docs|drafts|tools)/|^\.github/(workflows/[^/]*|dependabot)\.yml$|^images/(open-social-share-1200x630|horizon-[^/]*)\.jpg$|^colors\.json$|\.md$|^LICENSE-(APACHE|CC-BY-4\.0)$|^promo/audio/[^/]*\.mp3$|^promo/.*\.(png|mp4)$'
  ```

- B (criteria 1 to 3): `grep -cF 'The workflows and the Dependabot configuration in `.github/`' LICENSE.md`, `grep -cF 'every Markdown (`.md`) file in this repository' LICENSE.md` and `grep -cF '| `LICENSE-APACHE` and `LICENSE-CC-BY-4.0` |' LICENSE.md` each print 1.
- C (criterion 4): `git diff --numstat origin/main -- LICENSE.md` shows 3 added lines and 2 removed lines, and the only removed lines are the `colors.json` row and the `.github/` row.
- D: `git diff --check` prints nothing, and `LICENSE.md` has no emojis or em dashes.
- E, live drive: render `LICENSE.md` with GitHub's Markdown API and check that the table has nine rows of two cells and its links work.

Measured on `origin/main` (58ff7ea), with the pattern matching only what the table there names: six files match no row, `.github/dependabot.yml`, `LICENSE-APACHE`, `LICENSE-CC-BY-4.0`, `promo/README.md`, `promo/audio/LICENSE.md` and `promo/walkthrough-description.md`. Check B prints 0 three times.
