# career-ops-pipeline

The rules and pipeline I use to run an internship search with AI agents, built on top of
[career-ops](https://github.com/career-ops-hq/career-ops). This repo has only the operating
layer: house rules, the per-application pipeline, a program scanner and a resume tailor.
My CV, profile, tracker, reports and resumes stay in a private folder on my machine and are
not here.

## How it fits together

```
career-ops (upstream, unmodified)        private data folder (never published)
  scan / triage / evaluate modes  <---->  cv.md, profile.yml, portals.yml,
  tracker, reports, scripts               data/, reports/, resume-tex/base.tex
            |
            v
this repo: the layer on top
  rules/house-rules.md      -> goes in modes/_custom.md (survives career-ops updates)
  pipeline/AGENTS.md        -> how each application is drafted, checked, reviewed, handed off
  scripts/                  -> scanner for first/second-year programs at big companies
  resume-tex/tailor.py      -> one-page tailored resumes by reordering, never rewording
  config/portals.example.yml-> the company boards, title and location filters I scan
```

career-ops keeps code and personal data apart: a `.career-ops-data` marker in the checkout
points at the data folder, so `npm run update` never touches personal files. This repo
follows the same split.

## The pipeline

1. **Scan.** career-ops scans Greenhouse, Lever, Ashby and Workday boards from
   `portals.yml`. `scripts/exploratory_programs_scan.py` separately finds early-year programs
   (Explore, STEP, sophomore and insight programs) from public job APIs.
2. **Triage.** Each role gets an eligibility verdict that cites the JD sentence it rests on:
   graduation window, citizenship or clearance, work authorization.
3. **Card.** Every eligible role becomes a folder: `card.md`, `questions.json` (every form
   field), `answers.md` (each fact sourced to a `cv.md` line) and `review.md`.
   Templates are in `pipeline/card-template/`.
4. **Evals first.** Answers pass six checks before anyone looks at them: eligibility,
   grounding, limits, voice, optional questions answered, human-only fields flagged.
5. **Independent review.** Claude drafts; Codex reviews read-only. Every finding is fixed or
   answered in writing.
6. **Human gate.** The agent fills the form in the browser and stops before Submit. Agents
   never submit, create accounts or type passwords. I submit.
7. **Handoff.** The card status is updated and one line goes on `pipeline/board.md`.

Full rules: [pipeline/AGENTS.md](pipeline/AGENTS.md) and
[rules/house-rules.md](rules/house-rules.md).

## How it's going

Target: Summer 2027 software engineering internships in the US. Numbers from my tracker
as of 2026-12-02:

| | Count |
|---|---|
| Roles evaluated | 228 |
| Applied | 111 |
| Evaluated, not applied yet | 80 |
| Skipped (ineligible or poor fit) | 28 |
| Discarded (closed or duplicate) | 6 |
| Rejections so far | 3 |

The card pipeline started on 2026-11-29. The first 12 cards were drafted in two days.
The main bottleneck is the reviewer model's usage limit, not drafting.

## Use it yourself

1. Install [career-ops](https://github.com/career-ops-hq/career-ops) and set up its data
   folder with your own `cv.md` and `config/profile.yml`.
2. Copy `rules/house-rules.md` into your `modes/_custom.md` and edit it.
3. Copy `pipeline/` into your data folder. Agents read `pipeline/AGENTS.md`.
4. For tailored resumes: put your Jake's-template LaTeX resume at `resume-tex/base.tex`,
   edit the CONFIG block in `resume-tex/tailor.py`, then run
   `python -I resume-tex/tailor.py swe AcmeCorp`. Needs [Tectonic](https://tectonic-typesetting.github.io)
   (or set `TECTONIC=/path/to/tectonic`) and `pip install pymupdf`.
5. Scanner: `pip install requests`, then `python -I scripts/exploratory_programs_scan.py out.json`.

The `.gitignore` blocks the usual personal files (`cv.md`, `data/`, `reports/`, resumes)
in case you keep your fork next to your data.

## License

MIT. career-ops is MIT-licensed by its authors; this repo only adds files on top of it.
