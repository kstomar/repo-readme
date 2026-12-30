# story.json

The hero: a pixel-art side-scroller about 30 seconds long. By default, a robot, a fox and a drone carry one thing the project handles (a message, an order, a file) through 2 to 6 levels, ideally 4 or 5. Each level is a real problem that the code solves.

## Find the story first

1. **What travels?** The one thing users care about. It names the scoreboard: "Customer message", "Your order", "Pull request".
2. **What could go wrong on the way?** Look for guards in the code: signature checks, unique indexes, retries, locks, validation, rate limits, permission checks. Each good one is a level.
3. **What does the user have at the end?** Those are the finale cards.

A level needs a real guard in the code, with the file that contains it as `source`. If you cannot name the file, drop the level. If the project has fewer than two such problems, write the README without a visual rather than inventing some.

## Format

```json
{
  "eyebrow": "Short category line",
  "title": "repo-name",
  "tagline": "What it does. In a few words.",
  "alt": "The whole story in two sentences, for screen readers",
  "style": "space",
  "characters": "astronauts",
  "speed": "normal",
  "theme": { "preset": "web" },
  "screen": { "type": "browser", "title": "Orders", "url": "example.com/orders", "start": [{ "row": "Order 1042", "status": "Unpaid", "tone": "bad" }] },
  "score": { "label": "Your order", "start": "Unpaid" },
  "levels": [
    {
      "name": "PAY ONCE", "hint": "No double charges",
      "obstacle": "slime", "count": 2, "action": "stomp",
      "problem": "Double charge", "move": "Idempotency stomp",
      "screen": { "after": [{ "row": "Order 1042", "status": "Paid", "tone": "good" }] },
      "fix": "Duplicate ignored", "source": "charge.rb", "status": "Paid"
    }
  ],
  "finale": { "label": "Order delivered", "cards": [{ "title": "Receipt sent", "sub": "by email" }] }
}
```

| Field | Meaning | Keep under |
|---|---|---|
| `title` | Repo name | 21 characters |
| `score.start`, `status` | Scoreboard text before and after each level | 13 |
| `name` / `hint` | Level banner | 16 / 24 |
| `problem` / `move` | Name of the obstacle / of the special move. Pixel font: A-Z, 0-9 and simple punctuation | 14 / 18 |
| `panel.before`, `panel.after` | One line of evidence, red then green. Only without a `screen` | 22 |
| `fix` | What was achieved | 24 |

`finale.cards` takes 2 to 6 cards, or 2 to 4 beside a window screen (all types except `chat` and `call`).

## Screen: show the product

A visitor should see at a glance what kind of project this is. The screen stands on the right through the whole story and changes as each level is won. Pick the one that looks like what the user really sees:

| `screen.type` | Use for | Events |
|---|---|---|
| `chat` | WhatsApp, Telegram and other message bots | `{ "from": "customer", "text": "..." }`, also `agent` and `system`. `{ "typing": true }` shows dots until the next event. `{ "read": true }` turns the ticks blue |
| `call` | Phone and voice agents | The same, with `caller` in place of `customer`, and no `read` |
| `browser` | Web apps, dashboards | `{ "row": "Order 1042", "status": "Paid" }`. A row that is already there changes its status |
| `editor` | Libraries, linters, code tools | `{ "line": 4, "text": "new code" }` replaces a line, `{ "status": "No problems" }` sets the bar below |
| `terminal` | Command-line tools, plugins, skills | `{ "command": "..." }`, `{ "output": "..." }`, `{ "note": "..." }` |
| `api` | Backends, webhooks | `{ "request": "POST /orders" }`, `{ "response": 201, "text": "created" }` |

- `screen.title` is the contact, page, file or tool name. `browser` also needs `url`, and `editor` needs `lines`, the 3 to 12 lines of code it opens with.
- `screen.start` lists up to 2 events that are there from the beginning. Each level can have `screen.before`, up to 2 events when the crew meets the problem, and `screen.after`, up to 3 when it is solved.
- `"tone": "good"` or `"bad"` turns `system` messages, statuses, code and output green or red.
- The builder names any text that is too long. Rewrite it shorter, do not drop the meaning.

What the screen shows must match the code: a status the app really has, a route that exists, a reply the agent could give. Use made-up people and data, never real customers. The screen is labelled as an example for that reason.

A terminal looks like a recording, so `output` needs `screen.recorded_from`, naming the run it was copied from. The rules are in `terminal.md`. Without a recorded run, use `command` and `note`.

If no screen fits, leave `screen` out and give each level a `panel` instead: `{ "title": "payments", "before": "✗ charged twice", "after": "✓ charged once" }`. A large scoreboard then takes the place of the screen.

## Animation and crew

Choose these optional top-level fields independently. Keep the alt text and README description consistent with the chosen crew. All combinations retain the level actions and the still finale for reduced motion.

| Field | Default | Options |
|---|---|---|
| `style` | `pixel` | `pixel` scrolls past city towers, `space` adds planets and shooting stars, `circuit` sends pulses along board traces |
| `characters` | `robots` | `robots` uses a robot, fox and drone. `astronauts` uses an astronaut, rover and satellite. `woodland` uses a bear, rabbit and owl |
| `speed` | `normal` | `slow` extends the story by 25%, `normal` keeps the original timing, `fast` shortens it by 25% |

The first character fires bolts, the second jumps, and the third scans and opens gates. The theme controls colours separately from these settings.

## Theme: use the project's colours

Two colours, `accent` and `background`, decide the whole scene: sky, buildings, ground, panels and screen. Choose them in this order:

1. The project's own brand, from its CSS variables, Tailwind config, web manifest `theme_color` or logo: `"theme": { "accent": "#e4572e", "background": "#1d1420" }`. For the background take a very dark shade of a brand colour.
2. The platform it runs on: preset `whatsapp` (green) or `telegram` (blue).
3. The kind of project: preset `voice`, `web`, `code`, `terminal` or `api`.

`"theme": { "preset": "whatsapp" }` can be combined with your own `accent` or `background`. Without a theme you get the original night city, which makes every project look the same, so always set one.

Use a platform's colours, not its logo, and do not suggest that the project is official.

## Obstacles

| `obstacle` | Good for | `action` |
|---|---|---|
| `impostor` | Forged, untrusted or unauthorised input | `scan` |
| `slime` | Duplicates, clutter. `count: 2` draws twins | `stomp` |
| `bug` | Wrong output, invalid data | `zap` |
| `storm` | The hardest problem. Save it for the last level | `zap` |
| `gap` | Something that would get lost. The crew builds a bridge | not needed |
| `gate` | Something locked: permissions, rate limits. The flying character opens it | not needed |

Use `scan` for the beam, `stomp` for the jump and `zap` for bolts. Vary them so every crew member gets a turn.

Do not put invented numbers on the scoreboard or cards.
