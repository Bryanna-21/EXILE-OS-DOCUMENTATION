# Filesystem coordination

Drivers register explicitly and provide a bounded confidence probe plus mount factory. Highest positive confidence wins; no match returns unsupported; invalid confidence returns probe_failed. No filesystem format is bundled, so this release supports no persistent filesystem format.
