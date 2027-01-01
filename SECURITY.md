# Security Policy 🔒 (ELECTRO-HOBBY-3D-UPDATER)

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.x.x  | ✅ Yes             |

## Reporting a Vulnerability

**CRITICAL: Do not report safety-critical vulnerabilities through public GitHub issues.**

This tool runs the updater of each ecosystem as a separate process and, for the TOOLS programs, downloads their releases and installs them. What a report here can be about:

1. **A way to make it run or install something that was not asked for**, for example a project name read as an option, a module taken from a workspace instead of an updater, or a change made without the confirmation or `--yes`.
2. **A way to get a TOOLS release past its checks** (the Ed25519 signature of `SHA256SUMS`, the SHA-256 of each file, the certificate and version of an APK, the start check of the monitor) or to lose what the way back should keep.
3. **A secret or private detail** that reached a message, a file or a child process that has no use for it.

A fault inside one of the updaters (what it accepts, what it builds) belongs to that updater's repository.

How to report:

1. **Email**: send a detailed report to `electrohobby3d@gmail.com`.
2. **Response**: initial acknowledgment within 48 hours.

We follow a coordinated disclosure policy. What the tool does and does not verify is described in its README.
