"""Build a one-page tailored copy of your own LaTeX resume (base.tex) per application.

It only REORDERS what you already wrote: the bullets under one role, your project blocks and
your skill rows, and it can switch the degree line between two variants. No wording is added,
so every claim on the page stays yours.

Works with Jake's-template-style resumes (\\resumeItem, \\resumeProjectHeading, \\section).
Edit the CONFIG block below to match your base.tex.

usage: python -I tailor.py <profile> <Label> [<Label> ...]   -> out/<OUTPUT_PREFIX><Label>.pdf
needs: tectonic (https://tectonic-typesetting.github.io) and PyMuPDF (`pip install pymupdf`)
"""
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
TECTONIC = os.environ.get("TECTONIC", "tectonic")

# ---- CONFIG: match these to your base.tex ---------------------------------------------------
OUTPUT_PREFIX = "Resume_"                      # e.g. "Jane_Doe_Resume_"
ROLE_ANCHOR = r"\underline{Your Company}"      # the role whose bullets get reordered
ROLE_BULLETS = 4                               # how many \resumeItem lines that role has
DEGREE_DEFAULT = r"Computer Science \& Business"
DEGREE_ALT = r"Computer Science \& Finance"    # used when a profile sets "alt_degree": True
PROJECT_KEYS = {"A": "ProjectA", "B": "ProjectB", "C": "ProjectC"}  # letter -> text unique to that block
SKILLS_FIRST, SKILLS_LAST = r"\textbf{Programming}", r"\textbf{Testing}"  # first and last skill rows
SKILL_ROWS = 5

# bullets: 1-based order of ROLE_BULLETS; projects: letters from PROJECT_KEYS; skills: 0-based row order
PROFILES = {
    "quant":   {"bullets": [1, 2, 3, 4], "projects": "BAC", "skills": [0, 2, 3, 1, 4], "alt_degree": True},
    "fintech": {"bullets": [1, 3, 2, 4], "projects": "BAC", "skills": [0, 1, 2, 3, 4], "alt_degree": True},
    "ai":      {"bullets": [2, 1, 3, 4], "projects": "CBA", "skills": [0, 3, 1, 2, 4], "alt_degree": False},
    "swe":     {"bullets": [1, 4, 3, 2], "projects": "ACB", "skills": [0, 1, 2, 3, 4], "alt_degree": False},
    "data":    {"bullets": [3, 1, 2, 4], "projects": "BCA", "skills": [0, 2, 3, 1, 4], "alt_degree": False},
}
# ---------------------------------------------------------------------------------------------


def tailor(base, prof):
    s = base
    if prof["alt_degree"]:
        s = s.replace(DEGREE_DEFAULT, DEGREE_ALT)

    # role bullets: the \resumeItem lines between the role heading and its list end
    i = s.index(ROLE_ANCHOR)
    a = s.index(r"\resumeItemListStart", i) + len(r"\resumeItemListStart")
    b = s.index(r"\resumeItemListEnd", a)
    items = [ln for ln in s[a:b].strip("\n").split("\n") if ln.strip()]
    assert len(items) == ROLE_BULLETS, items
    s = s[:a] + "\n" + "\n".join(items[k - 1] for k in prof["bullets"]) + "\n      " + s[b:]

    # projects: \resumeProjectHeading blocks inside the Projects section
    a = s.index(r"\section{Projects}")
    b = s.index(r"\resumeSubHeadingListEnd", a)
    parts = re.split(r"(?=\n\s*\\resumeProjectHeading)", s[a:b])
    head, projs = parts[0], parts[1:]
    pick = {c: next(p for p in projs if key in p) for c, key in PROJECT_KEYS.items()}
    s = s[:a] + head + "".join(pick[c] for c in prof["projects"]) + "\n" + s[b:]

    # technical skills rows
    a = s.index(SKILLS_FIRST)
    b = s.index(r"}}", s.index(SKILLS_LAST))
    rows = [r.strip() for r in s[a:b].split(r"\\") if r.strip()]
    assert len(rows) == SKILL_ROWS, rows
    s = s[:a] + " \\\\\n     ".join(rows[k] for k in prof["skills"]) + "\n    " + s[b:]
    return s


def main():
    prof = PROFILES[sys.argv[1]]
    base = (HERE / "base.tex").read_text(encoding="utf-8")
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    preamble = base[: base.index(r"\begin{document}")]
    sections = [ln for ln in base.splitlines() if ln.startswith(r"\section")]
    for label in sys.argv[2:]:
        tex = out / f"{OUTPUT_PREFIX}{label}.tex"
        body = tailor(base, prof)
        # a tailored resume must keep the exact template: same preamble, same sections, same order
        assert body[: body.index(r"\begin{document}")] == preamble, f"{label}: template preamble changed"
        assert [ln for ln in body.splitlines() if ln.startswith(r"\section")] == sections, f"{label}: sections changed"
        tex.write_text(body, encoding="utf-8")
        r = subprocess.run([TECTONIC, "--chatter", "minimal", str(tex)], capture_output=True, text=True)
        pdf = tex.with_suffix(".pdf")
        if r.returncode or not pdf.exists():
            print(label, "COMPILE FAILED", r.stderr[-400:])
            continue
        import fitz
        pages = fitz.open(pdf).page_count
        print(label, sys.argv[1], "pages", pages, "OK" if pages == 1 else "OVER ONE PAGE")


if __name__ == "__main__":
    main()
