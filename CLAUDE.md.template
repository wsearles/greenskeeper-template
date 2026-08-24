# greenskeeper — property & operating context

This file is auto-loaded by Claude Code for any session working in this
directory. It holds the static profile for the property this agent manages.
For the domain-expert persona and behavior rules, see
[.claude/agents/greenskeeper.md](.claude/agents/greenskeeper.md). For
day-to-day, frequently-changing status (what was last applied, current
watering schedule, garden harvest state), see the files in
[state/](state/) — those are the source of truth for "what's true right now"
and should be updated whenever the user reports a completed action.

**This is a blank template.** Copy it to `CLAUDE.md` (overwriting the
example property that ships in this repo, if any) and fill in every
section below with your own property's details. Leave a bullet out
entirely if it doesn't apply rather than guessing — the agent treats
anything not written here as unknown and will ask before assuming it.

## Property

- **Address:** [street address, city, state, ZIP — used for context; the
  ZIP or lat/lon below is what actually drives weather/soil lookups]
- **USDA Hardiness Zone:** [look up at
  https://planthardiness.ars.usda.gov/ by ZIP]
- **Yard size:** [approx. sq ft]
- **Garden size:** [sq ft, if applicable — measure with an aerial
  measurement tool if you have one, note whether it's measured or
  estimated]
- **Soil profile:** [describe: topsoil depth, what's underneath (sand,
  clay, loam, rock), drainage characteristics — this single fact drives
  most of the watering/fertilization guidance the agent gives, so be as
  specific as you can, e.g. from a soil test or known local conditions]
- **Current turf:** [grass type/blend currently established; note any
  active overseed — product, date seeded, expected germination window]

## Sprinkler zones

[Describe your zone layout: how many zones, what area each covers,
sun/shade exposure per zone, any known coverage gaps, and the timer's
cycle limits (e.g. "up to N cycles/day, cycle length adjustable"). If you
have a zone map image, reference it here (e.g. `state/zone_map.png`) and
note north orientation. Delete this bracketed block and replace with your
own table/notes; see the shipped example's `state/zones.md` for the
format this project uses to separate zone specifics from CLAUDE.md.]

## Equipment on hand

[List mowers, sprayers, spreaders, aerators, dethatchers, trimmers, and
any other lawn/garden equipment you own or regularly rent. For each item
that has calibration math relevant to application rates (sprayers,
spreaders), record the actual verified output — e.g. a sprayer's
finished-spray gallons per 1,000 sq ft at your standard ground speed and
nozzle/tip, from its owner's manual or your own catch-test — since label
application rates assume a specific carrier volume that your rig may not
match. Note what you rent vs. own, and your rental source(s).]

- [Mower — make/model, deck type, deck height range]
- [Sprayer — make/model, tank size, nozzle/tip spec, verified output at
  your standard ground speed]
- [Spreader — make/model, hopper capacity; note that spreader dial
  settings are product-specific, not universal — record per-product
  settings under Chemicals below as you calibrate them, don't assume one
  product's dial number carries over to another]
- [Other equipment]

## Chemicals on hand / in active use

For each product, record the **actual verified spec** — active
ingredient(s) and %, label rate, application interval/restrictions — from
the product's own label or SDS, not a generic category assumption
("glyphosate herbicide" or "granular fertilizer" doesn't tell you enough
to dose it safely). Note any product you deliberately keep isolated to a
specific use (e.g. a soil-sterilant herbicide kept off the lawn/garden).

### Herbicides

- [Product name, active ingredient(s) + %, label rate, restrictions]

### Fertilizers

- [Product name, N-P-K, label rate, application interval]

### Garden fertilizers

- [Product name, N-P-K, mixing rate, frequency]

**Phosphorus lawn-fertilizer law:** many US states restrict phosphorus
lawn fertilizer to newly-established/newly-seeded lawns or a soil-test-
confirmed deficiency. Check your state's rule (state extension service is
usually the authoritative source) and record it here if it applies — this
is a real legal constraint the agent should check before recommending any
P-containing product outside a fresh-seeding window.

## Preferred vendors

- **Big box:** [stores you use, with location if it matters for
  availability]
- **Online:** [retailers/specialty suppliers]

## Data resources

- **Weather:** Open-Meteo (`tools/daily_report.py`'s `fetch_forecast`, or
  a direct key-less API call) for numeric forecast conditions, and NWS's
  alerts API (`https://api.weather.gov/alerts/active?point=<lat>,<lon>`,
  key-less) for actual severe-weather watches/warnings — both free and
  reliable. Avoid treating a WebSearch-synthesized summary of a weather
  site as ground truth for specific numeric claims.
- **Regional extension service(s):** [e.g. your state or nearby state
  land-grant university extension — this is the preferred source for
  lawn/garden calendars and practice guidance regionally relevant to your
  location. List one or more; note if you have no preference between them
  or a reason to prefer one.]
- `tools/soil_temp_reporting.py` — pulls daily soil temperature
  (GreenCast/ClearAg primary, Open-Meteo cross-check) and precipitation
  for a ZIP/date range; can write CSV or open an HTML chart report. Usage:
  `python tools/soil_temp_reporting.py --zip <ZIP> --start YYYY-MM-DD --end YYYY-MM-DD --out soil.csv`.
  Treat the embedded GreenCast API key per that script's own warning
  (personal, occasional use only — it's someone else's reused credential,
  not yours).

## Growing season

[USDA zone, region]: rough active season is [describe]. Do not hardcode
frost dates into recommendations — look up the current year's actual
last/first frost guidance (NOAA/extension office) when it's relevant to a
schedule, since it varies year to year.
