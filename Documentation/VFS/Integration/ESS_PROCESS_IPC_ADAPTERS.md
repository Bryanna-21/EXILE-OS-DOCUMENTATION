# ESS, process, and IPC adapter boundary

ESS lifecycle policy, PEM process creation/termination, GUARDIAN authorization, and D6 IPC/capability transport are separate owners. The VFS core only accepts a host `Credentials` value and local `Handle` values; neither is a production identity or kernel capability.

A production adapter must:

1. derive caller identity from kernel-owned process state, never request payload;
2. authorize mount, unmount, open, and filesystem administration through GUARDIAN policy and D6 capabilities;
3. bind descriptor tables to D5 process identity and close them on process exit;
4. expose the service through a reviewed IPC/syscall ABI;
5. let ESS supervise the VFS service without implementing its data plane;
6. revoke service/device capabilities and clean open descriptions on teardown.

The repository's current K-Service/D6 work does not provide a complete general user-service file ABI. No production adapter is included here.
