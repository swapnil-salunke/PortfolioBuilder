---
name: portfolio-builder
description: Design and build a highly dynamic, single-file portfolio website shaped around one particular person - their own structure, sections, layout, type, colours and motion - from their answers, resume, LinkedIn text, GitHub, work samples or banner image. Works for any field (engineers, designers, chefs, researchers, teachers, artists, managers, students). Use this whenever someone wants a portfolio, personal website, profile page, online resume or personal-brand site, wants an existing portfolio to feel more alive or more like them, shares another portfolio as inspiration, or says "make me a site like this" - even if they never say "portfolio". Not for company websites or product landing pages.
license: MIT
compatibility: Needs to read and write files. Building needs Python 3.9 or later; a browser is recommended for checking the layout.
---

# Portfolio builder

Two people should never get the same site with the words swapped. **Design the page for this person first, then build it.** The bundled generator is a kit of parts (hero layouts, art motifs, section blocks), not a page. It has no default sections, headings, colours or style, so every one of those is a decision you make and can explain.

```
their material -> persona -> design brief -> profile.json -> scripts/build.py -> site/index.html
```

Paths such as `scripts/build.py` and `references/` are relative to the folder that contains this file (written `<skill-dir>` in commands). Run commands from the person's project folder, and keep their files there, not inside the skill folder.

## Work with what you can do
Agents and settings differ. Use what you have, and never report a step you could not do as done.

| If you can't | Do this instead | Tell the person |
|---|---|---|
| Run Python | Write `profile.json`, checking it against `references/profile-schema.md` | It has not been built or validated; give them the build command |
| Preview in a browser | Build, then ask them to open the page and check it, using `references/design-guide.md` | The layout has not been checked visually |
| Open a link, repository or file | Ask them to paste or attach the material | What you could not read; don't describe it |
| See images | Ask them for colour codes, and to describe their banner or photo | You have not seen the images |
| Ask a question and wait for the answer | Write your questions and the design brief, then stop | What you need before you can build |
| Commit, push or deploy | Give them the steps | Nothing has been published |

If your agent does not load skills by itself but can read this folder, the person can ask it to read this `SKILL.md` and follow it.

## 1. Understand the person

Read everything they give you first (resume, profile text, repositories, existing site, banner, work samples), then ask only what it cannot answer. `references/intake.md` has the questions. The ones that decide the design:

- Who should this win over, and what do those people need to see to say yes?
- What is the most convincing thing they have: results, work you can look at, a specialism, a way of thinking, other people's words, or a career path?
- How should it feel? Words, a banner or brand, or sites they like.
- What should a visitor remember that a resume would not say?
- What do they want next: which role, client, commission or collaboration?

Use their meaning and voice. If they share a portfolio as inspiration, study its structure and motion without copying text, claims, code or images.

## 2. Write a design brief, and agree it

Read `references/composition.md`. Then show the person a short brief before building:

- **Story:** one sentence on what the page should make a visitor believe.
- **Order:** the sections as a sequence, with one line on why each is there (see "Check the story" in `references/composition.md`).
- **Ending:** what the visitor is invited to do, matched to what the person wants next.
- **Look:** hero layout, art motif, type, motion, corners, colours, and why they suit this person.
- **Left out:** blocks you chose not to use.

This is where a wrong direction is cheap to fix. If they cannot say what they want, build two or three versions that differ in **structure**, not only colour, and let them compare.

Don't reach for a block because it exists. A T-shape suits someone with one clear specialism plus real breadth; a hobby section belongs only when they raise it or it supports the story; headings come from their world ("Recent menus", "Studies"), never from another person's page.

## 3. Keep every claim true

People will question this page in interviews. One inflated line costs more than a missing one.

- Use only what the person said or a source shows. No invented metrics, titles, skills, quotes or habits. Placeholder quotes must never ship.
- Open every repository or work sample you describe. A name and one-line description are not evidence; if it holds only a README, say so and suggest dropping it.
- Forks are not their work. Employer or private work needs their OK to describe (`"private": true`). Client names, photos of other people and testimonials need permission too.
- Skill levels must be honest and in words that fit the field.
- Keep official job titles unless they choose otherwise; mention once that recruiters may compare.
- Time-bound numbers need a period a reader can understand ("over the 12 months to launch"). "The last six months" goes stale, and stops being true once a role ends. If the period is unknown, ask; don't guess.
- When a role or project ends, check the **whole page**, not just the sentence they mention: tense, dates, "now", "today", "current", skill levels, stat labels and text inside graphics. Their ongoing learning and own projects can stay in the present.
- Things they are learning are not skills they have. Label topic or tool lists as learning, and name only what they confirm; don't fill in "similar" tools or services yourself.
- Tell them which wording is yours so they can check it.

## 4. Compose the profile

Create `profile.json` from the brief, using `references/profile-schema.md`. `assets/examples/` holds three fictional people with deliberately different structures. Use them to learn the format; **do not pick the closest one and swap the words**, which recreates the sameness this skill exists to avoid.

- Headline: a specific idea only this person could say, with one or two accented words.
- Show growth and curiosity through a real example (see below) instead of only claiming them.
- If they grew through several titles at one employer, offer to show the progression, with dates covering the whole span. Use titles they confirm.
- Summary: under 70 words, no outbound links, so readers reach the evidence before leaving.
- Badge, role line, headline and summary sit together, so each should add something. For someone changing field it is easy to say so three times.
- Footer: an invitation that fits what they want next (someone seeking a role should not end on a sales pitch for projects), buttons, copyright. Before publishing an email, say it will be public and offer a separate one. No phone or home address unprompted.
- A short page with real material beats a long one with filler.

**Colours** come from their banner, brand or taste (`theme.primary`, `theme.accent`). Text colours are adjusted for legibility. Colours judged by eye from an image are approximate; say so.

## 5. Build and look

```bash
python3 <skill-dir>/scripts/build.py profile.json --out site/index.html
```

Relay each `check:` line. Preview in a real browser (`python3 -m http.server --directory site`) and look at it; a successful build says nothing about layout. Follow the checks in `references/design-guide.md`. Then ask: would this page still make sense with someone else's name on it? If yes, it is not specific enough yet.

## 6. Tune with them

Expect several rounds. Change `profile.json` and rebuild. When they want something the kit cannot do (a new block, a different arrangement, a custom visual), build it for them: copy the generator into their project and extend it, or add a block there. The kit is a starting point and should not limit the design. When they ask "do we need this?", give a straight recommendation and the reason. When they ask whether the page reflects them, assess it against what they told you, including what is only claimed and not shown, and revise your own earlier advice if it works against their story.

After changing order or content, reread the page from top to bottom: menu order must match section order, and labels, cards and the ending must still agree with each other.

## 7. Publish only when asked

Building and previewing stay local. Committing, pushing or deploying puts their name, photo and contact details online, so wait for a clear yes to publishing. A yes covers what they were shown; ask again before publishing later changes. This holds even if your tools would let you publish without asking.
