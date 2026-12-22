# Filesystem coordination

Drivers register explicitly and provide a bounded confidence probe plus mount factory. Identification snapshots registered driver ownership while holding the registry mutex, then releases the mutex before invoking callbacks; this permits safe registry inspection from a probe and avoids calling external driver code under an internal lock. Highest positive confidence wins; no match returns unsupported; invalid confidence returns probe_failed. No filesystem format is bundled, so this release supports no persistent filesystem format.
