# profile.json

Required: `person`, `design`, `theme`, `hero`, `sections`, `contact`. Optional: `meta` (`title`, `description`, `lang`).
A "link" is `{"label", "url"}` (https, http or mailto). Text is plain text. Image paths are relative to profile.json (jpg, png, webp).

- `person`: `name`*, `role`, `photo`
- `design`* (all five required): `hero` split|centered|type, `art` globe|orbit|rings|waves|particles|none, `fonts` tech|editorial|friendly|classic, `motion` lively|calm|none, `corners` round|soft|sharp
- `theme`*: `primary`*, `accent`* (#rrggbb), `mode` auto (default)|light|dark, `dark_background`
- `hero`*: `headline`* (`[[x]]` first accent, `{{x}}` second, `|` line break), `summary`*, `badge`, `rotating` `{label*, items*}`, `buttons` (3), `tags` (8), `photo_badge` `{value, label}`. The `type` hero shows no photo.
- `contact`*: `title`*, `text`, `buttons` (3), `email`, `year`, `nav`. Needs a button or an email.

## sections (ordered list)
Every section has `type`*. All but `ticker` need `title`*, and accept `eyebrow`, `intro`, `nav` (menu label; without it the section is not in the menu) and `stage` (true puts it on a framed dark panel; suits media).

| type | fields |
|---|---|
| `ticker` | `rows`: 1-2 lists of short tags that scroll |
| `text` | `paragraphs` (6) |
| `stats` | `cards` 1-3: `{title*, tag, text, stats: [{value*, label*}] (2)}`; `note` |
| `work` | `variant`* slider (one per page, 8 items)\|grid\|list; `items`: `{name*, description*, tag, date, private, links, image, image_alt, diagram: [{label, detail}] (4), diagram_is_sequence}` |
| `gallery` | `items` (12): `{image*, alt*, caption}` |
| `skills` | `variant`* tee\|pillars\|levels. pillars: `groups` 1-4 `{title*, text, skills}`. levels: `items` `{name*, level*, evidence}`. tee: `breadth` 2-6 `{name*, level*, evidence*}` and `depth` `{name*, eyebrow, groups 2-4 {title*, skills*}, stats (3), device: "phone" only for mobile specialists}` |
| `timeline` | `items` (12): `{when*, title*, text, link}`; 2-4 lay out in a row |
| `steps` | `items` 1-5 `{title*, text*}`; `proof` |
| `cards` | `variant`* tiles\|list; `items` (8) `{title*, text}` (text required for list) |
| `quotes` | `items` (6) `{quote*, by*}` |
| `media` | `embed` `{provider: spotify\|youtube\|vimeo, id}` (spotify id like `artist/…` or `playlist/…`), `link`, `audio_waveform` (decorative; only for audio work) |
