# EUK user-space service protocol

**Status:** Proposed protocol contract. No stable wire ABI or kernel syscall implementation is claimed.

## 1. Design goals

The protocol defines a bounded, versioned message envelope for user-space services. It assumes kernel-mediated IPC and capability transfer. It must not expose kernel pointers, physical addresses, page-table entries, or unvalidated object identifiers.

The semantic protocol is transport-independent. An adapter may use the eventual EUK IPC ABI but cannot weaken ownership, bounds, or authorization rules.

## 2. Message envelope

Every message contains:

| Field | Meaning |
|---|---|
| major/minor | Protocol version |
| message_type | Closed, service-specific message kind |
| flags | Closed set; unknown bits rejected |
| request_id | Correlation value scoped to the endpoint |
| deadline | Monotonic deadline or explicit no-deadline marker |
| payload_length | Exact payload byte count |
| capability_count | Number of separately transferred handles |
| payload | Bounded, schema-validated bytes |

The transport enforces maximum message size and capability count before copying or allocating. Length arithmetic uses checked operations. Truncated fields, trailing bytes, duplicate mandatory fields, and unknown mandatory extensions are rejected.

## 3. Version negotiation

The client sends supported major versions and a minor-version range. The server selects one compatible major and the highest mutually supported minor. A major mismatch fails explicitly; compatibility is never guessed.

Minor versions may add optional fields only when older peers can safely ignore them. Changes to authorization, ownership, or message interpretation require a new major version.

## 4. Request lifecycle

A request moves through CREATED, SENT, ACCEPTED, and COMPLETED, or terminates as REJECTED, CANCELLED, TIMED_OUT, or PEER_CLOSED.

A request identifier is unique among outstanding requests on that endpoint. Duplicate active IDs are rejected. Completion after cancellation or timeout is discarded and cannot revive the request. Peer restart creates a new endpoint generation, invalidating outstanding requests.

## 5. Authorization and capability transfer

A message is not authority. Each operation is checked against caller process identity and capability rights bound to the target object.

Transferred handles are explicit out-of-band capability attachments, not integers embedded in payload data. The receiver obtains a new owner-bound handle only after the kernel validates transfer rights and destination quota. Failed transfer must not leak a usable sender handle or create a partially authorized receiver handle.

Services use least privilege and attenuate rights before delegation. Unknown rights, stale generations, wrong-owner handles, and invalid object-kind combinations fail closed.

## 6. Cancellation, backpressure, and deadlines

Queues are bounded. A sender receives an explicit backpressure result rather than silently losing a message. Blocking behavior is selected by the caller and documented per operation.

Cancellation is best-effort after acceptance. Each operation defines whether it is cancellable and how cancellation races with completion. The requester receives exactly one terminal result; late results are ignored.

Deadlines use a monotonic clock. Expired requests are rejected before expensive work where possible. A missing deadline is not unlimited authority to consume resources.

## 7. Payload schemas and errors

Each service defines required/optional fields, encoding, maximum length, valid enum values, numeric ranges, capability attachment requirements, and error mapping.

Parsing uses bounded representations. No field is trusted as a pointer, path, device address, or authorization decision without independent validation.

Stable error classes are INVALID_MESSAGE, UNSUPPORTED_VERSION, NOT_AUTHORIZED, STALE_HANDLE, RESOURCE_LIMIT, WOULD_BLOCK, TIMED_OUT, CANCELLED, PEER_CLOSED, and INTERNAL_FAILURE. Diagnostics must not disclose kernel addresses, secrets, or another process's object state.

## 8. Conformance and compatibility

Tests cover malformed lengths, integer overflow, unknown flags, duplicate request IDs, version mismatch, stale endpoint generations, unauthorized capability transfer, queue saturation, timeout/cancel races, peer restart, and oversized payloads.

This protocol does not define a stable public ABI until the kernel syscall/IPC ABI is versioned and accepted. Existing B3/D6 host-tested IPC contracts are implementation foundations, not proof of user-space runtime readiness.