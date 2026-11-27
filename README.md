# Portfolio Builder

An [Agent Skill](https://agentskills.io/) for AI agents that designs and builds a dynamic portfolio website **around one particular person**. It works for engineers, designers, chefs, researchers, teachers, students and anyone else with work to show.

You share what you have (a resume, your profile text, GitHub, photos, a banner you like). Your agent gets to know your story, proposes a design brief, then builds a single `index.html` and tunes it with you.

## What makes it different

- **No fixed template.** The layout, sections, headings, colours, type and motion are chosen for each person.
- **Honest by design.** The instructions tell the agent not to invent metrics, skills or quotes, to check repositories before describing them, and to get your OK before describing private work.
- **One file out.** No framework and no install step for the website. It has light and dark themes, adapts to phones and respects reduced-motion settings.

## Three people, three sites

**[See all three live](https://swapnil-salunke.github.io/PortfolioBuilder/)**

Each was built from one profile file by the same kit. **All three people, and everything about them, are fictional.** The initials stand in for a photo.

### Pastry chef

Warm and calm. A centred hero with gentle rings, serif type and a light theme. Leads with approach and menus, then craft, a quote (placeholder text) and kitchens.

![Top of the pastry chef sample site](docs/screenshots/pastry-chef.png)

[Open live](https://swapnil-salunke.github.io/PortfolioBuilder/examples/pastry-chef/) · [Built page](examples/pastry-chef/index.html) · [Profile that made it](portfolio-builder/assets/examples/pastry-chef.json)

### User researcher

How they think. A large headline over flowing waves, with no photo area. Worked studies, an honest list of methods, working principles and experience.

![Top of the user researcher sample site](docs/screenshots/user-researcher.png)

[Open live](https://swapnil-salunke.github.io/PortfolioBuilder/examples/user-researcher/) · [Built page](examples/user-researcher/index.html) · [Profile that made it](portfolio-builder/assets/examples/user-researcher.json)

### Backend engineer

Lively and technical. A dark theme with particles and sharp corners. Results first, then sliding system projects, a T-shaped skills map and incident steps.

![Top of the backend engineer sample site](docs/screenshots/backend-engineer.png)

[Open live](https://swapnil-salunke.github.io/PortfolioBuilder/examples/backend-engineer/) · [Built page](examples/backend-engineer/index.html) · [Profile that made it](portfolio-builder/assets/examples/backend-engineer.json)

## Get started

You need an agent that can read the skill folder and write files. To build the site it must run Python 3.9 or later. A browser is recommended for checking the layout.

### Platform support

**Works with Claude, where it was built.** Support for **Cursor** and **OpenAI Codex** has been added, and **we need help testing it**.

| Platform | Status |
|---|---|
| Claude | Supported. Built and tried with Claude; a fresh install using these steps still needs testing. |
| Cursor | Support added, **needs testing** |
| OpenAI Codex | Support added, **needs testing** |
| Other agents | Unknown. It may work if the agent supports Agent Skills or can read the folder. |
| Python only | Sample builds checked with Python 3.9 and 3.14 |

**Can you help?** Run the [test guide](docs/testing.md) in Cursor or Codex, then [open an issue](https://github.com/swapnil-salunke/PortfolioBuilder/issues) with the tool and version, the model, how many checks passed and what went wrong. Use only the fictional person in the guide, and don't post your own details.

Setup paths below were checked against each tool's documentation on 27 November 2026. Tools change, so check their current documentation if a step fails.

### First, get the files

```bash
git clone https://github.com/swapnil-salunke/PortfolioBuilder.git
```

Run the install command for your tool from the **same folder** you ran `git clone` in.

### Codex and Cursor

Both read personal skills from `~/.agents/skills`, so one install serves both ([Codex docs](https://learn.chatgpt.com/docs/build-skills), [Cursor docs](https://cursor.com/docs/context/skills)).

```bash
mkdir -p ~/.agents/skills && cp -R PortfolioBuilder/portfolio-builder ~/.agents/skills/
```

- **Codex** (CLI or IDE extension): type `$portfolio-builder`, or use `/skills` to check that it is listed.
- **Cursor:** in Agent chat, type `/` and choose `portfolio-builder`.

Both can also pick the skill up from a request such as "Build my portfolio website". When testing, call it by name so you know it was used. If it does not appear, restart the tool.

Cursor also reads `~/.claude/skills` and `~/.codex/skills`. If you have copies in more than one place, remove or update the extras so you know which one it is using.

To install for a single project, copy the folder into `.agents/skills/` inside that project.

### Claude Code

```bash
mkdir -p ~/.claude/skills && cp -R PortfolioBuilder/portfolio-builder ~/.claude/skills/
```

Type `/portfolio-builder`, or ask it to build your portfolio. If the skill does not appear, run `/reload-skills` or start a new session ([docs](https://code.claude.com/docs/en/skills)).

### Claude app

Download [`dist/portfolio-builder.skill`](dist/portfolio-builder.skill) and add it as a skill. Whether you can add skills depends on your plan and your organisation's settings.

### Other agents

If your agent supports Agent Skills, copy `portfolio-builder/` into the skills folder named in its documentation. If it does not, but it can read local files, ask it:

> Read `PortfolioBuilder/portfolio-builder/SKILL.md` and follow it to build my portfolio.

[AGENTS.md](AGENTS.md) points agents working inside this repository to the skill. It does not install the skill.

## Updating

Get the latest files. Run this from the folder where you cloned the repo:

```bash
git -C PortfolioBuilder pull
```

Then replace your installed copy. **This deletes the old installed folder, including any changes you made inside it**, so back those up first. Use the line for your tool.

Codex and Cursor:

```bash
rm -rf ~/.agents/skills/portfolio-builder && cp -R PortfolioBuilder/portfolio-builder ~/.agents/skills/
```

Claude Code:

```bash
rm -rf ~/.claude/skills/portfolio-builder && cp -R PortfolioBuilder/portfolio-builder ~/.claude/skills/
```

Start a new session afterwards so the old instructions are not still in use. In the Claude app, download the new `.skill` file and replace the old skill. Updating the skill does not change a site you have already built.

## Keep approvals on

The instructions say to publish only when you ask. An agent may not follow instructions perfectly, so keep your tool's approval prompts on for commands that commit, push or deploy, and review what it is about to publish.

### Without an AI agent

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

The examples show the format. They are not templates to copy: your site should be designed around you.

## What's in the repo

```
portfolio-builder/
  SKILL.md        how the agent works with you
  references/     interview questions, design composition, field reference, layout checks
  scripts/        build.py, which turns profile.json into index.html
  assets/         styles, animation script and examples
examples/         the three built sample sites
docs/             test guide, screenshots and the sample rebuild script
index.html        landing page for the live samples
dist/             the packaged skill
AGENTS.md         pointer for agents working inside this repo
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

After changing the skill or an example profile, rebuild the matching sample too:

```bash
python3 docs/build_examples.py
```

## License

[MIT](LICENSE)
