# Checking the design

## Look at these widths
| Width x height | Look for |
|---|---|
| 1280 x 800 | Hero reads at a glance; art stays clear of text; a slider pins and slides |
| 920 x 800 | Headline and art do not collide |
| 630 x 930 | No lone card leaving a gap |
| 375 x 812 | `scrollWidth - innerWidth` is 0; photo badge on screen |

Try the other theme once and read the console. Reload before judging entrance effects. Background preview panes may draw very few frames, so a half-faded screenshot can be timing; wait or check computed opacity before changing code, and ask the person to judge smoothness in their own browser.

## Principles
- Decoration never sits behind text, and should not be so hidden that it looks like a mistake.
- Check long headlines, long names and sparse sections: they break layouts first.
- A visual element should look like what it represents; if it reads as a placeholder, redesign or remove it.
- Two brand colours and their shades hold an identity together better than many unrelated ones.
- When matching a banner or brand, borrow its energy (light, shape, movement) as well as its colours.
- If it feels flat, add contrast, scale or one meaningful motion. If it feels busy, drop `motion` to `calm`, then remove tickers and art.
- Keep reduced-motion support and readable content without JavaScript in any custom code.

## After content changes
- Menu order matches section order, and the current section highlights as you scroll.
- Search the visible text for wording the change made stale ("now", "current", old dates, old labels), including graphics and small cards.
- Titles with arrows or several parts wrap cleanly in narrow timeline columns.
