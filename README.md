# Portfolio Builder

A Claude skill that designs and builds a dynamic portfolio website **around one particular person**. It works for engineers, designers, chefs, researchers, teachers, students and anyone else with work to show.

You share what you have (a resume, your profile text, GitHub, photos, a banner you like). Claude gets to know your story, proposes a design brief, then builds a single `index.html` and tunes it with you.

## What makes it different

- **No fixed template.** The layout, sections, headings, colours, type and motion are chosen for each person.
- **Honest by design.** The instructions tell Claude not to invent metrics, skills or quotes, to check repositories before describing them, and to get your OK before describing private work.
- **One file out.** No framework and no install step for the website. It has light and dark themes, adapts to phones and respects reduced-motion settings.

## Get started

### Claude Code

```bash
git clone https://github.com/swapnil-salunke/ProtfolioBuilder.git
```

```bash
mkdir -p ~/.claude/skills && cp -R ProtfolioBuilder/portfolio-builder ~/.claude/skills/
```

Start a new session in an empty folder and ask, for example:

> Build my portfolio website. My resume is `resume.pdf`.

You can also type `/portfolio-builder`.

### Claude app

Download [`dist/portfolio-builder.skill`](dist/portfolio-builder.skill) and add it as a skill in Claude. Whether you can add skills depends on your plan and your organisation's settings. Then ask Claude to build your portfolio.

### Without Claude

You need Python 3.9 or later; there is nothing else to install. Copy an example, replace **all** of its content with your own, and build:

```bash
cp portfolio-builder/assets/examples/user-researcher.json profile.json
```

```bash
python3 portfolio-builder/scripts/build.py profile.json --out my-portfolio/index.html
```

Open `my-portfolio/index.html` in a browser. Every field is described in [profile-schema.md](portfolio-builder/references/profile-schema.md).

## Building blocks

| Choice | Options |
|---|---|
| Hero layout | photo beside text, centred, large headline with no photo |
| Artwork | globe, globe with orbiting spheres, rings, waves, particles, none |
| Type | tech, editorial, friendly, classic |
| Motion and corners | lively, calm, none; round, soft, sharp |
| Sections | results, skills (T-shape, pillars or levels), work (slider, grid or list), gallery, timeline, steps, cards, quotes, text, video or audio, scrolling tags |

The three [examples](portfolio-builder/assets/examples) are **fictional people**. They show the format; they are not templates to copy.

## What's in the repo

```
portfolio-builder/
  SKILL.md        how Claude works with you
  references/     interview questions, design composition, field reference, layout checks
  scripts/        build.py, which turns profile.json into index.html
  assets/         styles, animation script and examples
dist/             the packaged skill
```

## Before you publish your site

- Check every claim. You will be asked about it.
- Anything on the page is public, including your email address. Consider using a separate one.
- Your photos are embedded in the page. Remove location data (EXIF) from them first.
- The page loads fonts from Google Fonts. Video or music players load content from those services and may set cookies.
- Keep your `profile.json`, photo and generated site out of any public copy of this repo unless you mean to share them. The `.gitignore` covers the default names used above.

## Status

Early version. Sample pages have been spot-checked in a desktop browser at several screen widths. Not every combination of options has been checked visually, and real photos, embedded players and physical phones have not been tested. Issues and pull requests are welcome.

## Changing the skill

After editing anything in `portfolio-builder/`, rebuild the packaged file so the two stay in step:

```bash
rm -f dist/portfolio-builder.skill && zip -rq dist/portfolio-builder.skill portfolio-builder -x '*/__pycache__/*' '*.DS_Store'
```

## License

[MIT](LICENSE)
