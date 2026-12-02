# House rules

These go in career-ops' `modes/_custom.md`, the user-layer file that `update-system.mjs`
never overwrites. They take precedence over career-ops defaults.

## Outreach
- **Humanize every outreach message before it is sent.** Recruiter, hiring-manager and peer
  messages (LinkedIn DM, InMail, connection note, email) go through the `humanizer` skill
  first, one pass per message, follow-ups included. The humanizer may rephrase. It may never
  add a claim.
- **Write in the candidate's own voice.** A `voice-dna.md` file (private, not in this repo)
  holds samples of how the candidate actually writes. Humanizer passes use it as the target.
- **One recruiter message per company at a time.** If someone at a company was already
  contacted, don't message the same person about a second role. Wait for a reply or for the
  follow-up date.
- **Follow-ups go by email, not LinkedIn.** After each application, send a short follow-up
  with that application's tailored resume attached, but only to an address the company
  published or used itself: a careers or recruiting inbox, a hiring email in the JD, or a
  recruiter who wrote first. Never guess addresses. Never use accommodations-only or
  assessment-support inboxes. List companies with no valid address instead.

## Resumes
- **Tailored resumes come only from the candidate's own LaTeX resume.** Don't use the
  career-ops HTML/PDF template or generate a resume from `cv.md`. Every tailored resume is
  built from `resume-tex/base.tex` with `resume-tex/tailor.py <profile> <Label>`.
- **Tailoring means reordering, never rewording.** Bullets, projects and skill rows move.
  The degree line can switch between two true variants. No new words.
- **One page, checked by eye.** The output must be one page. Look at the rendered PDF before
  it is attached anywhere.
- **Pick the variant by role.** The default degree line fits most roles. The alternative
  (e.g. "& Finance") is for roles where finance is the core product: trading, payments,
  lending, PE.

## Facts
- **Names stay current.** If a past employer renames itself, the new name is used everywhere:
  CVs, cover letters, form answers, outreach, interview prep. Record renames here.
- **`cv.md` is the single source of truth.** Corrections the candidate makes ("that was not a
  research role", "that company was not acquired") are written into `cv.md` comments so every
  later agent sees them.

## Off-limits (never)
- Submit an application, create an account, or type a password, ID or payment detail.
- Answer a form question with a fact that isn't in `cv.md`.
- Fill demographic, disability, veteran or signature fields on the candidate's behalf.
