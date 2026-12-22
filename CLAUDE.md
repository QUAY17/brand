# Project Instructions

## On session start (read this first)

Before any content work, **read the `.claude/` directory and apply what's there** -- it is the source of truth for this repo's voice and disclosure rules:
- `.claude/brand-voice-guidelines.md` -- full voice, Terminology Guide, approved metrics, and the Project Disclosure Rules table
- `.claude/agents/` -- the `brand-voice-editor` (drafts/rewrites copy on-register) and `brand-voice-reviewer` (read-only pre-ship audit) subagents
- `.claude/output-styles/quay-brand-voice.md` -- the writing register for this repo

Do not generate or edit resume / LinkedIn / cover-letter / README / web copy without loading these first.

## Repo Layout

```text
index.html  favicon.svg  CNAME     Live site (GitHub Pages serves the repo root) -- never move
brand-assets/                      Logo + favicon SVG masters, design pages, build-assets.py
  exports/                         Generated PNG/ICO (gitignored)
linkedin/                          LinkedIn profile copy and banner
career/                            PRIVATE, gitignored -- job search
  resume/                          Resume/CV template, shared content (resume-data.js), cover letter
    _archive/                      Dated PDFs, retired designs, long-form source
  cover-letters/                   Tailored letters and templates
  applications/<company-role>/     One folder per application package
  interview-prep/                  Interview notes
  role-description/                Lead AI/ML Engineer role description + JD
  proposals/                       Proposal staffing volumes
ip/                                PRIVATE, gitignored -- project source notes
```

Rule: anything personal (contact info, comp, internal system names) goes under `career/` or `ip/`. Everything else is public in git.

## Brand Voice

This project follows the brand voice guidelines in `.claude/brand-voice-guidelines.md`. All content generation -- README files, documentation, commit messages, PR descriptions, comments, and any user-facing text -- must follow those guidelines.

Key rules:
- Lead with outcomes and metrics, not process descriptions
- Use strong active verbs (built, deployed, reformed, architected) -- never "worked on", "helped with", "various"
- Name specific tools, frameworks, and architectural decisions -- no vague "AI solutions"
- No emojis in code or text
- Do not hallucinate metrics or fabricate claims. If a number is not in the guidelines or source material, do not invent one.

### Anti-jargon (this is the most common failure mode -- enforce it)

- **No keyword stacking.** Every tool or framework you name must connect to a decision or an outcome. A bullet that lists "Pinecone and Cosmos DB vector search with chunking, metadata filtering, reranking, and grounding" is a keyword dump -- rewrite it to say what it achieved.
- **Dense tool lists belong in the resume's Technical Proficiency section only**, never stacked inside prose bullets or the summary.
- **Apply the Jargon Test before writing any bullet:** could a non-technical hiring manager understand what was done and why it mattered? If it only parses for someone who already knows the work, rewrite it in plain language.
- **Understated register.** Secure confidence, not self-promotion -- let the work speak. No marketing adjectives ("innovative", "cutting-edge", "robust"/"scalable" without evidence), no filler endings ("enabling executive-level decision-making").
- When in doubt, prefer the register in the resume copy `career/resume/JENNIFER_QUAY_MINNICH_fin.md` (generated from `resume-data.js`) -- that is the calibrated target.

## Project Disclosure

Some projects have restricted disclosure levels. Before writing about any project publicly (README, LinkedIn, blog), check the **Project Disclosure Rules** table in the brand voice guidelines. Key restrictions:
- TRM Backend: HIGH-LEVEL ONLY. Can reference DHS/USCIS and architecture patterns. Cannot name internal systems (CARES, Mobius) or per-vendor cost breakdowns. $12M aggregate savings (20% of software portfolio costs) is approved; it replaced the earlier $9M+ figure on 2026-11-04.
- SRM Paper: Use "co-authored" for authorship. Do not specify author position.

## Resume Workflow

The resume + cover letter are the **"Brass Sysbar" design** (Syne / Manrope / JetBrains Mono; brass + pilot-cyan). The design lives in the bound Claude Design project (reached via the `DesignSync` MCP, which only authorizes in Claude Code Web -- not a local VSCode session) and is exported into `career/resume/` (gitignored, local only):

- `career/resume/Resume - Brass Sysbar.dc.html` and `career/resume/Cover Letter - Brass Sysbar.dc.html` -- Design-Component sources; they need `career/resume/support.js` to render.
- Self-contained bundled `.html` exports (fonts embedded) for sending / printing. Superseded exports and dated PDFs live in `career/resume/_archive/`.
- **`career/resume/resume-data.js`** -- the **one content source** for both the resume and the CV. Edit content here only. The CV carries every project; the resume carries the projects marked `resume: true`. A bullet only one document carries is written `{ only: "cv" | "resume", text }`. Add new projects here, then decide whether they earn `resume: true`.
- **`career/resume/build-resume.mjs`** -- run `node build-resume.mjs` after any edit. It rebuilds `CV - Brass Sysbar.dc.html` from the resume template (one design, two variants) and regenerates `JENNIFER_QUAY_MINNICH_fin.md` (resume) and `JENNIFER_QUAY_MINNICH_cv.md` (CV). Those three files are generated -- never edit them by hand. `node build-resume.mjs --check` reports anything out of date.
- **`career/resume/Resume - Brass Sysbar.dc.html`** -- the one template. A design change made here reaches the CV on the next build.

Export to PDF with the toolbar's **Save / Print PDF** button -- keep the print dialog Margins at Default so the `@page` rules apply. The design is settled; **content is the only thing iterating.** Apply the brand voice guidelines to any new bullets and run the `brand-voice-reviewer` / `copy-editor` subagents before anything ships. There is no LaTeX/Markdown converter pipeline (the old `resume-source.md` plus the `md_to_latex_resume.py` / `md_to_docx_resume.py` converters were retired).

The earlier **"Hairline Pilot"** design (Inter / IBM Plex Mono, pilot-cyan + gold, 7 sections) is **retired** -- archived at `career/resume/_archive/hairline-pilot-retired/`. Do not build off it.

## Subagents & Output Style

- **Output style `quay-brand-voice`** (`.claude/output-styles/quay-brand-voice.md`) -- sets the writing register for this repo. Activate with `/output-style quay-brand-voice` when doing content work.
- **`brand-voice-editor`** (`.claude/agents/`) -- rewrites draft copy to brand voice and strips jargon. Use it for any resume/LinkedIn/cover-letter/README copy.
- **`brand-voice-reviewer`** (`.claude/agents/`) -- read-only audit of copy against the guidelines and disclosure rules; flags jargon stacking, missing metrics, and disclosure leaks. Run it before anything ships.
- **`copy-editor`** (`.claude/agents/`) -- line-level copy editing AFTER brand voice: tense consistency, plain-English grammar, parallelism, and clarity. Does not change facts, metrics, register, or disclosure. Run it as the final mechanical pass before a resume/letter ships.

## Code Style

- Python: follow PEP 8, type hints preferred
- SQL: uppercase keywords, lowercase identifiers
- Documentation: concise, outcome-first, no filler
