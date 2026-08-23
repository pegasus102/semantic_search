# Engineering Guide: On-Call Runbook

## On-Call Rotation
Engineers are on-call for one week at a time, rotating every Monday at 10 AM IST. The primary on-call engineer is paged first; if there is no acknowledgment within 5 minutes, the secondary on-call engineer is paged automatically via PagerDuty.

## Incident Severity Levels
Sev-1 incidents involve complete service outage or data loss and require immediate response with a incident commander assigned within 10 minutes. Sev-2 incidents involve significant degraded performance affecting a subset of users. Sev-3 incidents are minor issues with workarounds available and do not require immediate paging.

## Rollback Procedure
If a recent deployment is suspected to be the cause of an incident, the on-call engineer should immediately roll back to the previous stable release using the deployment dashboard's one-click rollback button, rather than attempting a forward fix under pressure. Forward fixes during active incidents should only be attempted for Sev-3 issues.

## Post-Incident Process
Every Sev-1 and Sev-2 incident requires a blameless postmortem document within 48 hours of resolution. The postmortem must include a timeline, root cause analysis, and concrete action items with owners and due dates. Postmortems are reviewed in the weekly engineering sync.

## Database Migration Safety
All schema migrations must be backward compatible for at least one deployment cycle. Never drop a column in the same release that stops writing to it — always deploy the code change first, verify in production, then remove the column in a subsequent release.
