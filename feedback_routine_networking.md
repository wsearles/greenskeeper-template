# Feedback: no network egress configuration for /schedule routines

**Drafted:** 2026-08-24, for submission via `/feedback` or Anthropic support.

## Summary

Scheduled cloud agents created via `/schedule` (routines) run in a cloud
sandbox whose outbound network access is restricted by default, blocking
ordinary public APIs (confirmed: `api.open-meteo.com`, `api.weather.gov`,
`api.zippopotam.us` — all free, key-less, plain HTTPS GET endpoints). There
is no documented or accessible way to change this for a routine.

The Managed Agents / Developer API product *does* expose a `networking`
config (`unrestricted` or `limited` + `allowed_hosts`) on its Environments
resource — but that system is entirely separate from the one backing
`/schedule` routines, and the two are not interoperable.

## Reproduction

1. Create a routine via `/schedule` (or the `RemoteTrigger` API) that runs
   a task needing outbound HTTPS to an arbitrary public API.
2. The task's `Bash`-tool network calls to that host fail with `curl: (56)
   CONNECT tunnel failed, response 403`. Querying the in-sandbox agent
   proxy status endpoint (`$HTTPS_PROXY/__agentproxy/status`) confirms
   `recentRelayFailures` with `"kind":"connect_rejected","detail":"gateway
   answered 403 to CONNECT (policy denial or upstream failure)"` for the
   target host, while other hosts (e.g. `pypi.org`) succeed — i.e. this is
   an allowlist-based policy, not a general outage.
3. Look for a way to fix it:
   - Console → Environments shows no environment for the routine's
     `environment_id` at all ("no environment configured").
   - The Managed Agents API confirms this directly: `GET
     /v1/environments/{routine's environment_id}` returns 404 "not found."
   - Creating a new Managed Agents environment with the correct
     `networking.allowed_hosts`, then attempting to point the existing
     routine at its ID via the routine-update API, is rejected: "Environment
     ... does not exist — select a valid environment for this routine."
4. No further documented options remain — the routine's environment isn't
   a Managed Agents resource, and Managed Agents environments aren't valid
   routine environments. Dead end.

## Impact

Any routine that needs to call an external API beyond the small default
package-registry allowlist (npm, PyPI, etc.) is currently blocked, with no
workaround, for a very ordinary use case (e.g. this project's daily report:
pulling a public weather API for a scheduled report). This makes
`/schedule` routines unusable for a broad, unremarkable class of automation
tasks — anything that talks to an external API that isn't a package
registry.

## Suggested fix

Either:
- Expose the same `networking`/`allowed_hosts` configuration that Managed
  Agents environments already have, on routine environments too (ideally
  via the same Console UI path used to set up the routine, e.g. an
  "allowed hosts" field during/after routine creation), or
- Let a routine's `job_config.ccr.environment_id` reference a Managed
  Agents environment directly, so existing tooling/API already covers both
  cases without duplicating the config surface.

## Context

Found while building a scheduled routine for a personal lawncare-agent
project (`greenskeeper`) that publishes a daily report (weather + soil
data) as a Claude Artifact for mobile viewing. Full writeup of the
investigation is in that project's `CLAUDE.md` under "Cloud routine (mobile
daily report)".
