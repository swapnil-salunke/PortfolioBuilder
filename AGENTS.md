# Instructions for AI agents

This repository holds **portfolio-builder**, an Agent Skill that designs and builds a portfolio website around one person.

## If someone asks you to build their portfolio
Read `portfolio-builder/SKILL.md` completely and follow it. Its paths are relative to `portfolio-builder/`.

- Keep the person's files in `my-portfolio/` or another folder outside `portfolio-builder/`. This repository is public: never commit or push their profile, photo or generated site here.
- Do not publish anything unless they clearly ask.
- The people in `portfolio-builder/assets/examples/` are fictional. Never reuse their details.

## If you are changing the skill
- Keep one shared skill. Do not make a copy for each platform; put platform setup notes in `README.md`.
- Keep the instructions free of any one platform's tool names. Keep the `SKILL.md` description at 1024 characters or fewer.
- After editing `portfolio-builder/`, rebuild `dist/portfolio-builder.skill`; after changing the generator, styles, script or examples, also run `python3 docs/build_examples.py`.
- Only mark a platform as "Tested" in the README after following `docs/testing.md` on it.
