# ELECTRO-HOBBY-3D-UPDATER: status

## Current state

ELECTRO-HOBBY-3D-UPDATER is a thin dispatcher that works on a computer: the dispatching, the commands it builds, the versions and the pins are covered by tests against a fake process runner, with no network and no real subprocess. `status` has run against a real checkout of three of the ecosystems and `install` once from a clean environment; the maintainer has updated real programs with it, without a record of which; the hand-over to the EH3D updater has not been run through this tool against a real checkout. Extra updaters come from a list of the person (none until he writes it, each off until enabled) and, only when asked for, from the ones of the family found installed; both have only been tried with made-up ones. TOOLS is installed and updated from the releases of its repositories by a module of this tool, tested against made-up releases only: no TOOLS program has been installed with it for real. A new monitor, and a new updater from `install-updaters`, must start or the previous one stays or is put back, also after a cut run; a signature of an APK release is required unless `require_apk_signature` is set to off, and the version inside the APK must be the one of the release. `install` and `update` ask before they run. None of this has been tried on real equipment.

## Capabilities

The official state of each capability is in `REQUIREMENTS.md`. The register has 67 requirements: 62 implemented, 1 prototype, 4 planned and 0 validated. By progress: 62 done, 1 partial, 0 pending and 4 blocked. This page never states a state that `REQUIREMENTS.md` does not.

## Open questions

* Whether `update` should offer a preview in every ecosystem or only where the updater has one (today it is forwarded only where it exists).
* Whether the window should show the versions as well as the status.

## What it needs from other repositories

* The four updaters, each at the commit named in `pyproject.toml`; a newer one is reviewed before its pin moves.
* The releases of the TOOLS repositories, in the local release folders or on GitHub: the signature and `SHA256SUMS` of the monitor, `SHA256SUMS` of the Android app; the Wear OS app publishes no file yet.
* `PySide6`, for the window only.

## Known technical debt and omitted tests

* The real updates made with this tool by its maintainer are not recorded; the tests cover only the commands it builds.
* A release of an Android app that publishes no signature of its `SHA256SUMS` is refused. The signed release 0.1.4 of the monitor's Android app has been checked and downloaded with this code; nothing was installed on a phone.
* The window is tested for its texts and its thread rules, not by a person at a screen on each system.
* The updater of A.R.M.O.R. breaks its own installation when it updates itself, so it is updated by hand.
