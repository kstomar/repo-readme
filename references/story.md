# story.json

The hero: a pixel-art side-scroller about 30 seconds long. A robot, a fox and a drone carry one thing the project handles (a message, an order, a file) through 2 to 6 levels, ideally 4 or 5. Each level is a real problem that the code solves.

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
  "score": { "label": "Your order", "start": "Unpaid" },
  "levels": [
    {
      "name": "PAY ONCE", "hint": "No double charges",
      "obstacle": "slime", "count": 2, "action": "stomp",
      "problem": "Double charge", "move": "Idempotency stomp",
      "panel": { "title": "payments", "before": "✗ charged twice", "after": "✓ charged once" },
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
| `panel.before`, `panel.after` | One line of evidence, red then green | 22 |
| `fix` | What was achieved | 24 |

`finale.cards` takes 2 to 6 cards. `theme` is optional and can set `accent` and `background` as six-digit hex, to match the project's brand.

## Obstacles

| `obstacle` | Good for | `action` |
|---|---|---|
| `impostor` | Forged, untrusted or unauthorised input | `scan` |
| `slime` | Duplicates, clutter. `count: 2` draws twins | `stomp` |
| `bug` | Wrong output, invalid data | `zap` |
| `storm` | The hardest problem. Save it for the last level | `zap` |
| `gap` | Something that would get lost. The crew builds a bridge | not needed |
| `gate` | Something locked: permissions, rate limits. The drone opens it | not needed |

Actions: `scan` is the drone's beam, `stomp` is the fox's jump, `zap` is the robot's bolts. Vary them so every crew member gets a turn.

Do not put invented numbers on the scoreboard or cards.
