# Architecture

EUK retains privileged controller access. ESM coordinates validated block devices, partition metadata, filesystem driver probing and VFS mount requests. Filesystem drivers own format semantics; VFS owns namespace and file routing. User processes require an accepted service ABI not yet present. The implementation is a portable C++17 host library.
