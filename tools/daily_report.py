#!/usr/bin/env python3
"""
daily_report.py

Renders the greenskeeper daily report as a self-contained HTML file and
opens it in the default browser — same "generate to temp file, webbrowser.open()"
pattern as soil_temp_reporting.py's "Preview in Browser" button.

The report has three parts:
  1. A 3-day forecast (today + next 2 days), fetched live from Open-Meteo's
     free forecast API (key-less, structured — more reliable than scraping
     weather.com, which returned placeholder/bot-blocked content when tried
     directly. weather.com/NWS text can still be pulled separately for
     narrative severe-weather advisories and folded into the brief below).
  2. A 7-day soil temperature + precipitation history chart, via
     fetch_openmeteo() reused from soil_temp_reporting.py.
  3. "The brief" — everything the on-demand chat digest already covers
     (watering plan, mowing status, standing items, next 30 days, garden
     note), supplied by the caller as a JSON file so the agent's live
     reasoning drives the content and this script only handles rendering
     + the two live data pulls above.

Note: auto-opening a browser only works in an interactive local session.
It's a no-op (or errors) in a headless/scheduled/cloud run — this script is
for the on-demand report, not a future scheduled version.

Usage:
  python daily_report.py --brief brief.json --zip 10001 --location-label "New York, NY 10001"
  python daily_report.py --brief brief.json --lat 40.7506 --lon -73.9972 --location-label "New York, NY 10001"
"""
import argparse, json, os, sys, tempfile, urllib.parse, urllib.request, webbrowser
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from soil_temp_reporting import geocode_zip, fetch_openmeteo, HEADERS

WMO_CODES = {
    0: ("Clear", False), 1: ("Mainly clear", False), 2: ("Partly cloudy", False),
    3: ("Overcast", False), 45: ("Fog", False), 48: ("Fog", False),
    51: ("Light drizzle", False), 53: ("Drizzle", False), 55: ("Dense drizzle", False),
    56: ("Freezing drizzle", False), 57: ("Freezing drizzle", False),
    61: ("Light rain", False), 63: ("Rain", False), 65: ("Heavy rain", False),
    66: ("Freezing rain", False), 67: ("Freezing rain", False),
    71: ("Light snow", False), 73: ("Snow", False), 75: ("Heavy snow", False),
    77: ("Snow grains", False), 80: ("Rain showers", False), 81: ("Rain showers", False),
    82: ("Violent rain showers", True), 85: ("Snow showers", False), 86: ("Snow showers", False),
    95: ("Thunderstorm", True), 96: ("Thunderstorm w/ hail", True), 99: ("Severe thunderstorm w/ hail", True),
}


def fetch_forecast(lat: float, lon: float, days: int = 3):
    """3-day (default) forecast via Open-Meteo's free forecast API. Returns
    a list of {date, high_f, low_f, precip_pct, precip_in, condition, severe}."""
    params = {
        "latitude": lat, "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,"
                 "precipitation_probability_max,weathercode",
        "temperature_unit": "fahrenheit", "precipitation_unit": "inch",
        "timezone": "auto", "forecast_days": days,
    }
    url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    d = payload.get("daily", {})
    out = []
    for i, day_str in enumerate(d.get("time", [])):
        code = d.get("weathercode", [None] * len(d["time"]))[i]
        cond, severe = WMO_CODES.get(code, ("Unknown", False))
        out.append({
            "date": day_str,
            "high_f": d.get("temperature_2m_max", [None])[i],
            "low_f": d.get("temperature_2m_min", [None])[i],
            "precip_pct": d.get("precipitation_probability_max", [None])[i],
            "precip_in": d.get("precipitation_sum", [None])[i],
            "condition": cond,
            "severe": severe,
        })
    return out


def fmt_day(d: str, today: str) -> str:
    dt = datetime.strptime(d, "%Y-%m-%d")
    if d == today:
        return "Today"
    if d == (datetime.strptime(today, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d"):
        return "Tomorrow"
    return dt.strftime("%a %-m/%-d") if os.name != "nt" else dt.strftime("%a %#m/%#d")


# Fragment template: no <!doctype>/<html>/<head>/<body> wrapper. This is
# intentional -- the same fragment is used two ways:
#   1. Local/browser mode (default): main() wraps it in a minimal HTML shell
#      before writing to a temp file and opening it, same as before.
#   2. Artifact mode (--for-artifact): the Artifact tool supplies its own
#      <!doctype>/<html>/<head>/<body> wrapper and expects page content
#      (title/style/body) directly -- passing a full document would double-wrap.
# <title> and the Google Fonts <link> tags work here per the Artifact tool's
# own documented convention (title read from the first 8KB; Google Fonts is
# the one external-stylesheet exception), even without an explicit <head>.
_FRAGMENT_TEMPLATE = """<title>__TITLE__</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,440;9..144,560;9..144,650&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    color-scheme: dark;
    --page: #0d0d0d; --surface: #1a1a19; --surface-alt: rgba(255,255,255,0.035);
    --ink: #ffffff; --ink-2: #c3c2b7; --ink-3: #8f8d87;
    --grid: #2c2c2a; --baseline: #383835; --border: rgba(255,255,255,0.10);
    --soil: #c99a5b; --precip: #199e70; --warn: #d95926; --ok: #4caf7d;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--page); color: var(--ink);
    font-family: 'IBM Plex Sans', system-ui, sans-serif; -webkit-font-smoothing: antialiased; }
  .wrap { max-width: 880px; margin: 0 auto; padding: 40px 24px 72px; }
  .eyebrow { font-family: 'IBM Plex Mono', ui-monospace, monospace; font-size: 12px; font-weight: 500;
    letter-spacing: 0.11em; text-transform: uppercase; color: var(--soil); margin: 0 0 12px; }
  h1 { font-family: 'Fraunces', ui-serif, Georgia, serif; font-weight: 560; font-optical-sizing: auto;
    font-size: clamp(26px, 4.2vw, 36px); line-height: 1.1; letter-spacing: -0.01em; margin: 0 0 28px; }
  h2 { font-family: 'Fraunces', ui-serif, Georgia, serif; font-weight: 560; font-size: 19px;
    margin: 0 0 12px; display: flex; align-items: center; gap: 8px; }
  section { margin-bottom: 32px; }
  .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 18px 20px; }
  .forecast-row { display: grid; grid-template-columns: repeat(__NDAYS__, 1fr); gap: 1px;
    background: var(--border); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }
  .fday { background: var(--surface); padding: 16px 14px; text-align: center; }
  .fday.severe { background: rgba(217,89,38,0.12); }
  .fday .label { font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: var(--ink-3);
    text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 8px; }
  .fday .temps { font-family: 'Fraunces', serif; font-size: 22px; font-weight: 560; margin-bottom: 4px; }
  .fday .temps .lo { color: var(--ink-3); font-size: 15px; font-weight: 440; }
  .fday .cond { font-size: 12.5px; color: var(--ink-2); margin-bottom: 6px; }
  .fday .precip { font-family: 'IBM Plex Mono', monospace; font-size: 11.5px; color: var(--precip); }
  .fday .severe-tag { font-size: 11px; color: var(--warn); font-weight: 600; margin-top: 6px; }
  .chart-scroll { overflow-x: auto; }
  svg.chart { display: block; width: 100%; min-width: 520px; height: auto; overflow: visible; }
  .tick-label { font-family: 'IBM Plex Mono', monospace; font-size: 10px; fill: var(--ink-3); }
  .legend { display: flex; gap: 16px; margin-bottom: 10px; font-size: 12.5px; color: var(--ink-2); }
  .legend-item { display: flex; align-items: center; gap: 6px; }
  .swatch { width: 9px; height: 9px; border-radius: 50%; }
  .swatch.sq { border-radius: 2px; }
  .headline { font-size: 14.5px; line-height: 1.6; color: var(--ink-2); margin: 0 0 4px; }
  .headline.severe { color: var(--warn); font-weight: 600; }
  ul.brief-list { margin: 0; padding-left: 20px; }
  ul.brief-list li { margin-bottom: 7px; font-size: 14px; line-height: 1.55; color: var(--ink-2); }
  ul.brief-list li b { color: var(--ink); }
  .standing li::marker { color: var(--warn); }
  .zone-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; margin-bottom: 8px; }
  .zone { background: var(--surface-alt); border-radius: 8px; padding: 10px 12px; }
  .zone .zname { font-size: 11px; color: var(--ink-3); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 3px; }
  .zone .zplan { font-family: 'IBM Plex Mono', monospace; font-size: 13px; color: var(--ink); }
  .note { font-size: 13px; color: var(--ink-3); margin-top: 8px; font-style: italic; }
  footer { margin-top: 36px; padding-top: 18px; border-top: 1px solid var(--border);
    font-size: 11.5px; color: var(--ink-3); line-height: 1.7; }
</style>
<div class="wrap">
  <p class="eyebrow">Greenskeeper &middot; __LOCATION__</p>
  <h1>__TITLE__</h1>

  <section>
    <h2>&#9728;&#65039; 3-Day Forecast</h2>
    <div class="forecast-row">__FORECAST_CARDS__</div>
  </section>

  <section>
    <h2>&#127807; 7-Day Soil Temp &amp; Precipitation</h2>
    <div class="card chart-scroll">
      <div class="legend">
        <span class="legend-item"><span class="swatch" style="background:var(--soil)"></span>Soil temp (0&ndash;7cm)</span>
        <span class="legend-item"><span class="swatch sq" style="background:var(--precip)"></span>Precipitation</span>
      </div>
      __SOIL_CHART__
    </div>
  </section>

  <section>
    <h2>&#128203; The Brief</h2>
    <div class="card">
      <p class="headline __HEADLINE_CLASS__">__HEADLINE__</p>
      <h2 style="font-size:15px;margin-top:18px;">&#128167; Watering</h2>
      <div class="zone-grid">__ZONE_CARDS__</div>
      __WATERING_NOTE__
      <h2 style="font-size:15px;margin-top:18px;">&#9986;&#65039; Mowing</h2>
      <p class="headline">__MOWING__</p>
      __STANDING_SECTION__
      __NEXT30_SECTION__
      __GARDEN_SECTION__
    </div>
  </section>

  <footer>
    Forecast &amp; soil/precip history: Open-Meteo (free, key-less). Generated __GENERATED__.
  </footer>
</div>
"""


def render_forecast_cards(forecast, today):
    cards = []
    for f in forecast:
        sev = f["severe"]
        cards.append(f"""
        <div class="fday{' severe' if sev else ''}">
          <div class="label">{fmt_day(f['date'], today)}</div>
          <div class="temps">{round(f['high_f']) if f['high_f'] is not None else '&ndash;'}&deg;<span class="lo">/{round(f['low_f']) if f['low_f'] is not None else '&ndash;'}&deg;</span></div>
          <div class="cond">{f['condition']}</div>
          <div class="precip">{f['precip_pct'] if f['precip_pct'] is not None else 0}% rain</div>
          {'<div class="severe-tag">&#9888; SEVERE RISK</div>' if sev else ''}
        </div>""")
    return "".join(cards)


def render_soil_chart(dates, temps, precips):
    n = len(dates)
    if n == 0:
        return "<p class='note'>No soil temp/precip data available for this range.</p>"
    W, H = 640, 200
    marginL, marginR, marginT, marginB = 36, 10, 10, 26
    plotW, plotH = W - marginL - marginR, H - marginT - marginB

    def xat(i):
        return marginL + (plotW / 2 if n <= 1 else (i / (n - 1)) * plotW)

    valid_temps = [t for t in temps if t is not None]
    tmin, tmax = (min(valid_temps), max(valid_temps)) if valid_temps else (0, 100)
    tspan = max(tmax - tmin, 1)
    pmax = max([p for p in precips if p is not None] + [0.1])

    def ytemp(v):
        return marginT + plotH - ((v - tmin) / tspan) * plotH * 0.85

    def yprecip_h(v):
        return (v / pmax) * plotH * 0.4 if pmax else 0

    bars, points, labels, path = [], [], [], []
    barw = max(6, (plotW / n) * 0.5)
    for i, d in enumerate(dates):
        x = xat(i)
        if precips[i] is not None:
            h = yprecip_h(precips[i])
            bars.append(f'<rect x="{x - barw/2:.1f}" y="{marginT+plotH-h:.1f}" width="{barw:.1f}" height="{h:.1f}" rx="1.5" fill="var(--precip)" opacity="0.55"/>')
        if temps[i] is not None:
            y = ytemp(temps[i])
            path.append(f"{'M' if not points else 'L'}{x:.1f},{y:.1f}")
            points.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="var(--soil)"/>')
            labels.append(f'<text x="{x:.1f}" y="{y-9:.1f}" text-anchor="middle" class="tick-label" fill="var(--soil)">{temps[i]:.0f}&deg;</text>')
        dlabel = datetime.strptime(d, "%Y-%m-%d").strftime("%m/%d")
        labels.append(f'<text x="{x:.1f}" y="{H-6}" text-anchor="middle" class="tick-label">{dlabel}</text>')

    svg = f'''<svg class="chart" viewBox="0 0 {W} {H}">
      {"".join(bars)}
      <path d="{" ".join(path)}" fill="none" stroke="var(--soil)" stroke-width="2" stroke-linejoin="round"/>
      {"".join(points)}
      {"".join(labels)}
    </svg>'''
    return svg


def render_brief(brief):
    zone_cards = "".join(
        f'<div class="zone"><div class="zname">{z["zone"]}</div><div class="zplan">{z["plan"]}</div></div>'
        for z in brief.get("watering", [])
    )
    watering_note = f'<p class="note">{brief["watering_note"]}</p>' if brief.get("watering_note") else ""

    standing = brief.get("standing_items", [])
    if standing:
        items = "".join(f'<li><b>{s["item"]}</b> &mdash; flagged {s["flagged"]}</li>' for s in standing)
        standing_section = f'<h2 style="font-size:15px;margin-top:18px;">&#128203; Standing Items</h2><ul class="brief-list standing">{items}</ul>'
    else:
        standing_section = ""

    next30 = brief.get("next_30_days", [])
    if next30:
        items = "".join(f'<li><b>{n["when"]}</b> &mdash; {n["what"]}</li>' for n in next30)
        next30_section = f'<h2 style="font-size:15px;margin-top:18px;">&#128197; Next 30 Days</h2><ul class="brief-list">{items}</ul>'
    else:
        next30_section = ""

    garden = brief.get("garden_note")
    garden_section = f'<h2 style="font-size:15px;margin-top:18px;">&#127806; Garden</h2><p class="headline">{garden}</p>' if garden else ""

    return zone_cards, watering_note, standing_section, next30_section, garden_section


def build_report(brief, forecast, soil_dates, soil_temps, soil_precips, location):
    """Returns the page-content fragment (title/style/body, no document
    wrapper) -- see _FRAGMENT_TEMPLATE for why."""
    today = brief["date"]
    zone_cards, watering_note, standing_section, next30_section, garden_section = render_brief(brief)

    html = _FRAGMENT_TEMPLATE
    html = html.replace("__NDAYS__", str(len(forecast)))
    html = html.replace("__TITLE__", f"Daily Report &mdash; {datetime.strptime(today, '%Y-%m-%d').strftime('%A, %B %-d' if os.name != 'nt' else '%A, %B %#d')}")
    html = html.replace("__LOCATION__", location)
    html = html.replace("__FORECAST_CARDS__", render_forecast_cards(forecast, today))
    html = html.replace("__SOIL_CHART__", render_soil_chart(soil_dates, soil_temps, soil_precips))
    html = html.replace("__HEADLINE__", brief.get("headline", ""))
    html = html.replace("__HEADLINE_CLASS__", "severe" if brief.get("severe") else "")
    html = html.replace("__ZONE_CARDS__", zone_cards)
    html = html.replace("__WATERING_NOTE__", watering_note)
    html = html.replace("__MOWING__", brief.get("mowing", ""))
    html = html.replace("__STANDING_SECTION__", standing_section)
    html = html.replace("__NEXT30_SECTION__", next30_section)
    html = html.replace("__GARDEN_SECTION__", garden_section)
    html = html.replace("__GENERATED__", datetime.now().strftime("%Y-%m-%d %H:%M"))
    return html


def main():
    p = argparse.ArgumentParser(description="Render + open the greenskeeper daily report.")
    p.add_argument("--brief", required=True, help="path to a JSON file with the day's brief content")
    p.add_argument("--zip", help="US ZIP for geocoding (or use --lat/--lon)")
    p.add_argument("--lat", type=float)
    p.add_argument("--lon", type=float)
    p.add_argument("--location-label", required=True, help="e.g. \"City, ST ZIP\" — shown on the report")
    p.add_argument("--out", help="optional path to also save the HTML (besides opening it)")
    p.add_argument("--no-open", action="store_true", help="render without opening a browser")
    p.add_argument("--for-artifact", action="store_true",
                    help="write the page-content fragment only (no <!doctype>/<html>/<head>/<body> "
                         "wrapper), for passing to the Artifact tool. Implies --no-open.")
    a = p.parse_args()

    with open(a.brief, "r", encoding="utf-8") as f:
        brief = json.load(f)

    if a.lat is not None and a.lon is not None:
        lat, lon = a.lat, a.lon
    elif a.zip:
        lat, lon = geocode_zip(a.zip)
    else:
        p.error("provide --zip or both --lat and --lon")

    forecast = fetch_forecast(lat, lon, days=3)

    today = date.today()
    start = (today - timedelta(days=7)).strftime("%Y-%m-%d")
    end = today.strftime("%Y-%m-%d")
    soil_temp_map, precip_map = fetch_openmeteo(lat, lon, start, end)
    soil_dates = sorted(set(soil_temp_map) | set(precip_map))
    if not soil_dates:
        soil_dates = [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
    soil_temps = [soil_temp_map.get(d) for d in soil_dates]
    soil_precips = [precip_map.get(d) for d in soil_dates]

    fragment = build_report(brief, forecast, soil_dates, soil_temps, soil_precips, a.location_label)

    out_path = a.out or os.path.join(tempfile.gettempdir(), f"greenskeeper_daily_{brief['date']}.html")
    if a.for_artifact:
        # Artifact tool supplies its own <!doctype>/<html>/<head>/<body> --
        # write the fragment as-is, don't wrap it.
        html = fragment
    else:
        # Local/browser mode: needs a complete, standalone HTML document.
        # The fragment's head-ish content (title/links/style) ends right
        # before the first body element (<div class="wrap">) -- split there
        # so <head>/<body> close/open correctly rather than relying on
        # browsers' HTML5 parse-error recovery to do it implicitly.
        head_content, _, body_content = fragment.partition('<div class="wrap">')
        html = (
            "<!doctype html>\n<html>\n<head>\n<meta charset=\"utf-8\">\n"
            + head_content
            + "</head>\n<body>\n<div class=\"wrap\">"
            + body_content
            + "\n</body>\n</html>\n"
        )
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Wrote report to {out_path}")
    if not a.no_open and not a.for_artifact:
        webbrowser.open("file://" + os.path.abspath(out_path).replace(os.sep, "/"))


if __name__ == "__main__":
    main()
