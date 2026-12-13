# F5 — Controlled Mediation Gateway

F5 adds a mediation gateway contract and integration coordinator. It provides a common authorization entry point and explicit denial/error handling.

The gateway is not universal mediation by itself. Each production call site must invoke `IntegrationCoordinator::mediate` with trustworthy subject, operation and resource context before the protected side effect. A bypass path defeats the guarantee.

F6 runs the F5 harness and phase integration tests. This does not prove scheduler, executable loader, driver registry, IPC transport, network stack and every sensitive kernel path have adopted the gateway.
