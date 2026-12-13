# Lockdown and Recovery

Lockdown must be explicit, bounded and fail-safe. Define protected resources, permitted emergency operations, timeout behaviour, administrative authority and recovery prerequisites before enabling automatic lockdown.

Recovery must authenticate and authorize the operator; validate target policy/configuration; reject stale/replayed requests; preserve triggering and recovery evidence; avoid partial state changes where possible; and report incomplete rollback rather than claiming success.

Test power-loss/restart, unavailable storage, repeated commands, partial rollback and loss of the initiating service. Recovery interfaces alone do not prove system recoverability.
