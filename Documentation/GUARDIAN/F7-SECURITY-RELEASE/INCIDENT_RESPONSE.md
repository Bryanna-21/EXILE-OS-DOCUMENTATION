# Incident Response

## Preparation
Maintain an escalation path, define who may authorize lockdown, preserve exact build identity and ensure logs have bounded resource use.

## Detection and triage
Correlate events by stable subject/resource identifiers where available. Distinguish confirmed policy violations from parser errors, resource exhaustion and telemetry gaps. Preserve evidence without unbounded allocation or blocking in critical callbacks.

## Containment
Use only a reviewed response policy. Test scope, reversibility, failure mode and impact on essential recovery services before enabling automatic containment.

## Recovery
Require an authorized operator, known-good policy/configuration and explicit recovery record. Do not silently clear evidence or downgrade policy after a failed response.

This is an operational framework, not a claim that a complete production SOC or persistent tamper-resistant logging service exists.
