# Plan: Remove the pending permission note from the promo drafts (issue #15)

Risk tier: Low. It removes one sentence of preview-page text and rebuilds a generated copy. No behavior changes.

Domain skills: none apply. Django, FastAPI, React, Expo, authentication, email and API skills: no such code here. Frontend design skills: no design change. Test-driven development: the repository has no test suite, so the checks under Proof are run before and after the change instead.

## Acceptance criteria

1. Neither `drafts/index.html` nor `drafts/open-promo-drafts.html` says permission is pending.
2. `drafts/open-promo-drafts.html` is produced by `python3 drafts/build.py`, not edited by hand.
3. The rebuild changes nothing else: the only change in each of the two files is the removed sentence, and no other built page changes.
4. The images and videos in `promo/` are not re-rendered.

## Files that change

- `drafts/index.html`, line 58: delete "Pending logo/name permission. " from the note. The rest of the note stays.
- `drafts/open-promo-drafts.html`: rebuilt.
- This plan.

The sentence is removed, not replaced. `promo/README.md` and `GUIDELINES.md` already say who may post these files, and a second copy of that rule could go stale the same way.

## Order of work

1. Run the Proof checks and see check A fail.
2. Edit `drafts/index.html`.
3. Run `python3 drafts/build.py`.
4. Run the Proof checks again.

## Risks

- The rebuild could bring in unrelated drift. Measured below: it does not.
- The note is preview-page text outside the frames that `tools/render.mjs` captures, so the published images stay accurate.

## Proof

- A (criterion 1): `! grep -niE "pending|permission" drafts/index.html drafts/open-promo-drafts.html`
- B (criteria 2 and 3): run `python3 drafts/build.py` again after the change. `git status --short` lists only the two drafts and this plan, and `git diff --numstat` shows 1 added and 1 removed line in each draft.
- C (criterion 3): `git diff --word-diff=porcelain` shows only the removed sentence.
- D (criterion 4): `git status --short promo` prints nothing.
- E: `git diff --check` prints nothing.

Measured on `origin/main` (c5ddf02):

- Check A fails, as expected: line 58 of both files matches.
- `python3 drafts/build.py` on unchanged sources exits 0, and `git status --short` prints nothing.
