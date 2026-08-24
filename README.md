# greenskeeper

A Claude Code subagent that acts as a lawncare/gardening subject-matter
expert for *your* property. Built to run inside Claude Code / VS Code.
Every property-specific fact (address, soil, equipment, chemicals on hand,
sprinkler zones, garden layout) lives in `CLAUDE.md` and `state/*.md`,
which you fill in — the agent persona and scripts don't hardcode any
particular property.

## Setup

1. Fill in [CLAUDE.md](CLAUDE.md) with your property's details — address,
   USDA hardiness zone, yard/garden size, soil profile, equipment,
   chemicals on hand, preferred vendors, and regional extension service(s).
   It ships blank; [CLAUDE.md.template](CLAUDE.md.template) is kept as a
   reference copy in case you want to reset it later.
2. `state/current_state.md`, `state/zones.md`, and `state/garden_layout.md`
   also ship blank — fill in what you know now and let the agent update
   them as you report completed actions (an application, a mowing, a
   harvest). `.template` copies of each are kept for the same reset
   purpose.
3. `pip install -r tools/requirements.txt` (only needed for
   `soil_temp_reporting.py`'s optional GUI date pickers — everything else
   is Python standard library).
4. From a Claude Code session with this repo open (or via the Agent tool
   with `subagent_type: "greenskeeper"`), ask about watering, mowing,
   fertilizing, herbicide timing, aeration/dethatching scheduling,
   overseeding, or equipment.

## What's here

- [CLAUDE.md](CLAUDE.md) — your property profile (soil, equipment,
  chemicals, vendors, data sources). Auto-loaded by Claude Code for any
  session working in this repo. See [CLAUDE.md.template](CLAUDE.md.template)
  for the blank version with inline guidance on what to fill in.
- [.claude/agents/greenskeeper.md](.claude/agents/greenskeeper.md) — the
  agent's persona, principles, and the seven output areas it covers
  (watering, mowing height, fertilization, herbicide timing, tool
  recommendations, infrequent-task scheduling, overseeding/grass-type
  decisions). Property-agnostic — it reads `CLAUDE.md`/`state/` for every
  specific rather than hardcoding one.
- [state/](state/) — dynamic, frequently-updated status: current lawn/
  garden state and action log (`current_state.md`), sprinkler zone layout
  and exposure (`zones.md`), garden bed layout (`garden_layout.md`).
- [tools/soil_temp_reporting.py](tools/soil_temp_reporting.py) — pulls
  daily soil temperature (GreenCast/ClearAg + Open-Meteo cross-check) and
  precipitation for an arbitrary ZIP/date range.
- [tools/daily_report.py](tools/daily_report.py) — renders the daily
  report as a self-contained HTML file and opens it in the default
  browser. Fetches a live 3-day forecast and 7-day soil temp/precipitation
  history itself (both via Open-Meteo's free API); the rest of the report
  (watering plan, mowing status, standing items, next 30 days, garden
  note) is passed in as a JSON "brief" file that the agent writes each
  time from current state. See `--help` or the "Daily report" section in
  `.claude/agents/greenskeeper.md` for the JSON schema.
- [feedback_routine_networking.md](feedback_routine_networking.md) — a
  writeup of a product-gap investigation (scheduled `/schedule` routines
  currently have no way to configure outbound network access), kept here
  as reference if you attempt the same cloud-routine/mobile-report path
  this project explored.

## Using the agent

Ask about watering, mowing, fertilizing, herbicide timing,
aeration/dethatching scheduling, overseeding, or equipment — e.g. "what
should I water today" or "give me this week's checkup."

Ask for "today's report" (or similar) and the agent writes a brief JSON
file and runs `tools/daily_report.py`, which opens a full HTML report —
3-day forecast, 7-day soil temp/precipitation chart, watering plan, mowing
status, standing items (carry over daily until you say they're done), a
rolling 30-day look-ahead, and garden notes — directly in your browser.

The agent reads `CLAUDE.md` and `state/*.md` for context and updates
`state/current_state.md` when you confirm an action was taken, so it
doesn't need to be re-briefed each session.

## Status

On-demand only for now — the daily report is generated and opened when you
ask for it, in an interactive local session. A scheduled/automated version
(no browser to open in a headless run, so it'd need a different delivery
mechanism — push notification, email, an Artifact publish, etc.) is
possible but not wired up here; see `feedback_routine_networking.md` for
what was learned attempting it.

## License

Licensed under the [MIT License](LICENSE) — free to use, copy, modify, and
distribute.
