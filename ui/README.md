# ui

Builds and fixes web and React Native or Expo interfaces. It follows the product's own style, keeps the change to what was asked, and checks the result rendered in a browser or simulator before it hands off.

```bash
npx skills add anolilab/skills --skill ui
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install ui@anolilab
```

## With and without the skill

Same model, same one-paragraph brief, nothing else changed. The left page was built with no skill loaded, the right page with `ui`. Each is sample 1 for that arm and brief, fixed before any page was scored. The other samples are in the table below.

### Operations dashboard

> Build an operations dashboard for a freight forwarder's dispatch team. It shows today's shipments in a sortable, filterable table, a few headline numbers (on-time rate, delayed shipments, open exceptions), and a detail panel for the selected shipment. People keep it open all day and scan it quickly.

| Without the skill | With `ui` |
| --- | --- |
| ![Dispatch dashboard built without the skill](docs/before-after/dashboard-without.jpg) | ![Dispatch dashboard built with the skill](docs/before-after/dashboard-with.jpg) |

Without it, the status is a coloured pill and nothing else, the four headline numbers sit in separate boxes with "Click to filter" filler, and the detail panel is a plain list of fields and a timeline. With it, status carries a shape as well as a colour, the numbers read as one band, the filters are labelled and counted, and the detail panel offers the actions a dispatcher would take.

### Account settings

> Build the account settings page for a developer API platform. Sections: profile, API keys (create, copy, revoke), notification preferences, team members and roles, and a danger zone with account deletion. It must work well on a phone as well as on a desktop.

| Without the skill | With `ui` |
| --- | --- |
| ![Settings page built without the skill](docs/before-after/settings-without.jpg) | ![Settings page built with the skill](docs/before-after/settings-with.jpg) |

### Landing page

> Build a landing page for Tidepool, a small tool that turns a team's Slack threads into a weekly changelog that customers can read. Audience: engineering managers at 20 to 200 person software companies. Include what it does, how it works, pricing with three plans, a short FAQ, and a sign-up call to action.

| Without the skill | With `ui` |
| --- | --- |
| ![Landing page built without the skill](docs/before-after/landing-without.jpg) | ![Landing page built with the skill](docs/before-after/landing-with.jpg) |

The dashboard is listed first because its gap was the easiest to see, not because of its score.

## How it was measured

Each page was written by a headless Claude Code run on the same model, with user settings, other skills, and `CLAUDE.md` files switched off. The no-skill run has no skills at all. The `ui` run has only this plugin loaded, and a deny rule stops unrelated built-in skills from firing. Both runs can only read and write files, so neither can open a browser, and each ends with one `index.html` that has inline CSS and JavaScript and no network requests.

Every page was then scored two ways, using a rubric written before any page existed:

- **19 scripted checks** in headless Chromium: no horizontal overflow at 320, 375 and 1440 wide, text contrast, a visible keyboard focus ring, labelled controls, `prefers-reduced-motion`, a dark colour scheme, tap-target size, input font size, heading order, and the banned patterns (gradient text, purple-to-blue gradients, thick coloured side borders, `transition: all`, `100vh`, emoji as icons).
- **A blind judge**: a separate model saw only screenshots (desktop first screen, full desktop page, full phone page, dark mode) under shuffled labels, with no arm names. It scored hierarchy, typography, colour, spacing and layout, how un-generated the page looks, polish, and phone fit, from 1 to 5.

Final round, same judge session for both arms, three briefs. The no-skill arm has two pages per brief and `ui` has two on the dashboard and settings briefs and four on the landing brief.

| | Without the skill | With `ui` |
| --- | --- | --- |
| Scripted checks passed, of 19 (mean of the three briefs) | 14.8 | 17.9 |
| Blind judge, 1 to 5 (mean of the three briefs) | 2.7 | 3.9 |
| Landing page, judge | 3.1, 3.3 | 4.1, 4.4, 4.4, 4.4 |
| Dashboard, judge | 2.4, 2.5 | 3.4, 3.5 |
| Settings, judge | 2.4, 2.6 | 3.9, 3.9 |

On every brief, every page built with the skill scored above every page built without it. The judge scores each round on its own scale, so compare the columns within the table, not with earlier rounds.

The skill does not guarantee a good page. In earlier rounds, one settings page built with the version of the skill before these changes left the key list, notification list, and member list empty, and was ranked last of six in three rounds.

Sample sizes are small: two to four pages per cell. Gaps under about 0.4 judge points are noise, since two settings pages built by the same arm once differed by 1.6 points between themselves. Read the numbers as a direction, not a rate.

What the measurement did not show: the changes made after the first measured version of the skill (more rules on forms, dark mode, motion, and data states) raised the scripted score by about 0.4 checks, and the blind judge could not tell the two versions apart (3.86 against 3.86 on four fresh landing pages each).

## What it covers

| Path | Use |
| --- | --- |
| Fix | A bounded defect or a screenshot of one. The smallest change, with the neighbours left alone, proved by measurements. |
| Add | A new panel, dialog, sheet, or screen inside an existing app, matched to its nearest sibling. |
| Build | A new page or visual system with no product style to follow. |
| Review | Read-only: at most three findings, each with proof and one correction. |

The rules it works from are in [`skills/ui/references/craft.md`](skills/ui/references/craft.md), the rendering checks in [`skills/ui/references/verify.md`](skills/ui/references/verify.md), and the cases it is tested against in [`evals/`](evals/).
