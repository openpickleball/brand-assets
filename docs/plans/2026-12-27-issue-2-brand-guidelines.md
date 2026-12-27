# Plan: Publish brand guidelines for the OPEN name and logo (issue #2)

Risk tier: Medium. Documentation only, but it replaces a public rule ("every use needs permission") with grants that people will rely on, and it changes several files.

Domain skills: humanizer, invoke (public copy for non-technical readers). All code, UI, API, data, auth, payments and email skills, not applicable because no code changes. Test-driven development, not applicable because there is no behavior to test; see Proof.

## Acceptance criteria

1. `GUIDELINES.md` exists and says which uses of the OPEN name, mark and logo need no permission.
2. It says which uses need permission, how to ask, and who grants it before and after the board is seated.
3. It says what forks and modified versions may and may not call themselves, including public copies of unmodified code.
4. It carries over the README logo rules (clear space of a quarter of the mark's width; no stretching, rotating, recoloring or effects) and the rule against presenting anything as an OPEN rating before one is live.
5. `README.md` and `LICENSE.md` link to it, and `LICENSE.md` gives its license terms.
6. No file still says permission is needed "until brand guidelines are published".
7. Nothing contradicts the charter, `GOVERNANCE.md` or `LICENSING.md` in `openpickleball/.github`.

## Files that change

- `GUIDELINES.md` (new): the text below.
- `README.md`: "Before you use anything here" links to the guidelines and summarizes them in one or two sentences. Keep the logo rules, and link to the guidelines from them. Add `GUIDELINES.md` and `docs/` to the contents table. In line 3, replace "Use them for promotional materials, slides, posters, and press." with: The [brand guidelines](GUIDELINES.md) say how you may use the name and logo, and [LICENSE.md](LICENSE.md) gives the terms for each file.
- `LICENSE.md`: the name and logo section says no license covers them and that `GUIDELINES.md` says which uses are allowed. Remove the "until" sentence. The social share image and every other file showing the name or mark follow the guidelines. Point the "Not licensed" rows to them. Add `GUIDELINES.md` and `docs/` to the CC BY 4.0 row.
- `promo/README.md`: replace the "until" bullet, and remove the "Confirm logo and name permission" item because the new bullet settles it. OPEN's own channels are cleared; anyone else follows the guidelines.
- `promo/audio/LICENSE.md`: point the name and logo bullet to the guidelines.

## Proposed text of GUIDELINES.md

> # OPEN brand guidelines
>
> These guidelines say how you may use the OPEN name, mark and logo. "OPEN" here means the Open Pickleball Evaluation Network. The ordinary word "open", as in "open play" or "open-source", is not affected.
>
> The short version: you can talk about OPEN, link to it, and truthfully say you support it, without asking. Don't suggest that OPEN runs, endorses or approved something when it didn't. Don't call anything an OPEN rating.
>
> ## No OPEN rating is live yet
>
> Do not present any number, badge or ranking as an OPEN rating. Ratings in the OPEN app are demonstration ratings, and output from the reference engine is not an OPEN rating. Permission to use the name or logo never includes permission to show an OPEN rating.
>
> Once ratings are live, only tools that conform to the official rating spec can show one. The governing board decides which tools conform.
>
> ## What you can do without asking
>
> You may use the name to:
>
> - Refer to OPEN in news, reviews, research, teaching, talks and conversation, including criticism.
> - Link to openpb.org or OPEN's repositories.
> - Say truthfully that you support OPEN, contribute to it, use its software, or send results to it.
> - Say truthfully that your software works with OPEN's API, or is based on OPEN's code.
> - Say that your software is compatible with a published version of the OPEN rating spec, if it is. Name the version. Compatible is your own claim. It doesn't mean OPEN has approved your tool or that it can show an OPEN rating. No official version exists yet, so nobody can say this today.
>
> You may use an unchanged logo from the `logo/` folder:
>
> - In news coverage, teaching or a talk about OPEN.
> - As a link to openpb.org.
> - Next to a true statement that you support OPEN, contribute to it, or send results to it. Keep it smaller than your own name or logo.
>
> You may share these files whole and unchanged to tell people about OPEN: the images directly in `promo/`, the videos there with names ending in `-with-score.mp4`, and the social share image. This doesn't include the files in `promo/youtube-channel/` or `promo/music-previews/`.
>
> ## What needs permission
>
> If a use is on this list, it needs permission, even if the list above seems to allow it. The only exception is the private copies, contribution forks, mirrors and packages described under "Forks and modified versions", which can keep the name and logo they came with.
>
> - Merchandise, whether sold or given away.
> - Using the name or logo in paid advertising or sponsorship.
> - Using OPEN in the name of a product, company, event, league, domain or social media account in a way that refers to this project. Forks, modified versions and public services run from OPEN's code can't get this permission.
> - Saying or suggesting that OPEN is a partner, sponsor or endorser.
> - Changing the logo, merging it with another logo into one design, or editing OPEN's promo images and videos.
> - Any use of the logo not listed above.
>
> ## How to ask
>
> Open an issue in this repository. Say who you are, what you want to use, and where it will appear. Don't include private information, because issues are public.
>
> Until the governing board is seated, the interim steward decides. After that, the board decides, or someone it names. Decisions are recorded in the issue. No reply is not permission.
>
> Permission covers only the use described in the issue. It is not exclusive, can't be passed on, and can be withdrawn. The board can review any permission the steward gave.
>
> ## Forks and modified versions
>
> OPEN's licenses let you run, change and share the code and adapt the spec. They don't let you call the result OPEN.
>
> If you publish a modified version, or run a public service from OPEN's code, changed or not:
>
> - Give it its own name and logo. Don't use "OPEN" or "Open Pickleball Evaluation Network" as its name or in its name, and remove the OPEN logo.
> - You may say where it came from, for example "based on the OPEN rating engine" or "a fork of the OPEN frontend". If you changed it, say so.
> - Don't call it official, or call an adapted spec the OPEN rating spec.
> - Don't show an OPEN rating unless the board has decided that your tool conforms to the official spec.
>
> You don't need to rename anything to run a private copy, test it, or keep a public fork on GitHub for contributing back. You may mirror or package unchanged code under its original package name if you link to OPEN's repository and say the copy isn't official. Always keep the copyright, license and attribution notices that the licenses require.
>
> ## Using the logo
>
> - On a black or dark background, use `open-mark-white.svg` or `open-mark-ivory.svg`. On an ivory or white background, use `open-mark-ink.svg` or `open-mark-black.svg`.
> - Keep clear space around the mark of at least a quarter of its width.
> - Resize it in proportion. Don't stretch, rotate, recolor or add effects.
>
> ## If something goes wrong
>
> If you break these guidelines by mistake, we'll ask you to fix it first. To report a misleading use of the name or logo, open an issue in this repository.
>
> ## About these guidelines
>
> These guidelines give you permission for the uses listed under "What you can do without asking" and for what "Forks and modified versions" says you may do, including copying the files for those uses. They don't put the files under an open license or give any other rights. [LICENSE.md](LICENSE.md) says which terms apply to each file. The name and logo stay with the project, and nothing here transfers any right in them. The [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) and [governance](https://github.com/openpickleball/.github/blob/main/GOVERNANCE.md) documents take precedence if they conflict with this page. The guidelines can change, and the current version is the one on the `main` branch.

## Order of work

1. Add `GUIDELINES.md`.
2. Update `LICENSE.md` and `README.md`.
3. Update `promo/README.md` and `promo/audio/LICENSE.md`.

## Risks

- A grant that is too broad is hard to take back once people rely on it. The logo grants are therefore a closed list; anything else needs permission.
- Uses governance reserves for the board (deciding conformance, declaring a rating official) must not appear to be the steward's to grant.
- AGPL and Apache-2.0 notices must survive rebranding, so the text says to keep them.
- The user approved eight further edits after the first review. A few sentences were then reworded to remove contradictions between them, with no change of policy.
- Not done: trademark registration, legal review, and edits to `openpickleball/.github` (its `LICENSING.md` and roadmap could link here later).

## Proof

No test suite exists and none is added for prose. Checks:

- Criteria 1 to 5 and 7: read against this plan and the organization's documents.
- Criterion 6: `git grep -n -i -E "until brand guidelines|issues/2"` finds nothing outside `docs/plans/`.
- Every relative link and `logo/` filename in the changed files resolves to a file in the repository.
- The changed files contain no emojis or em dashes.
- Every commit passes the organization's `check_pull_request.py commit-msg` check, sign-off included.
- Live drive: render each changed file as GitHub Markdown and check the tables, lists and links.
