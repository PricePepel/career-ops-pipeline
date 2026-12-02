# Application pipeline: rules for every agent

Job applications run the way good teams ship code: one card per unit of work, checks
written first, an independent reviewer from a different model, and a handoff note.

## 1. Read before you work
- `cv.md` and `config/profile.yml` are the only source of facts about the candidate.
- Candidate-specific "never say" rules (titles not to claim, outcomes not to overstate,
  awards that were participation only) live as comments in `cv.md`. Read them every time.
- `data/applications.md` is the tracker. Check it for duplicates before starting a card.

## 2. One card per application
Each application is a folder `pipeline/cards/<date>-<n>-<company>/` with
(templates in `pipeline/card-template/`):
- `card.md`: posting URL, ATS, eligibility verdict with the JD quote it rests on, status.
- `questions.json`: every form field (required and optional), its type, options and char limit.
- `answers.md`: one answer per field, ready to paste, with the `cv.md` line each fact comes from.
- `review.md`: the independent review and how each finding was resolved.
- Resume: one tailored PDF from `resume-tex/out/` (named in `card.md`). Tailored resumes are
  only reordered, never reworded (see `resume-tex/tailor.py`).

## 3. Checks come first (the "evals")
An answer set is done only when all of these pass:
1. **Eligibility**: the graduation window includes the candidate's date (or none is stated),
   no citizenship or clearance requirement the candidate can't meet, and the work
   authorization route fits (e.g. CPT for F-1 students).
2. **Grounding**: every factual claim traces to a line in `cv.md`. No invented numbers,
   titles or dates.
3. **Limits**: each answer fits its character or word limit and answers the question asked.
4. **Voice**: plain first person, no AI tells ("delve", "passionate about leveraging",
   em-dash chains).
5. **Optional questions** are answered too, unless the honest answer is "no" or would hurt.
6. **Human-only fields** are marked `NEEDS HUMAN`: demographics, signatures, GPA,
   transcripts, essays the form says must be written without AI, passwords.

## 4. Independent review
The drafter is Claude. The reviewer is a different model (Codex), read-only:

```
codex exec --sandbox read-only --skip-git-repo-check -C <card dir> -- "<review prompt>"
```

Every finding is either fixed or answered with a reason in `review.md`.

## 5. Human gate
Agents never submit, never create accounts, never type passwords or IDs.
The main session fills the form in the browser and stops before Submit. The candidate submits.

## 6. Handoff
End every card by updating `card.md` status and appending one line to `pipeline/board.md`:

```
- <date> | <company> | <role> | <ats> | <status> | cards/<dir> | <resume pdf> | needs human: <list>
```
