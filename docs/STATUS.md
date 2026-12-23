# ELECTRO-HOBBY-3D-UPDATER: status

## Current state

ELECTRO-HOBBY-3D-UPDATER is a thin dispatcher that works on a computer: the dispatching, the commands it builds, the versions and the pins are covered by tests against a fake process runner, with no network and no real subprocess. `status` has run against a real checkout of three of the ecosystems and `install` once from a clean environment; `update` has not been run for real, and the hand-over to the EH3D updater has not been run through this tool against a real checkout. SYNWAVE and NEXUSWAVE have updaters of their own, pinned at version 0.0.1, but no repository of either family has a published release: on their default channel those updaters install nothing, which this tool says before each of their actions; an `install` of a SYNWAVE repository run by hand through this tool was refused by its updater for lack of a signed release, and nothing was installed; the NEXUSWAVE one has only answered an offline `status`. TOOLS is installed and updated from the releases of its repositories by a module of this tool, tested against made-up releases only: no TOOLS program has been installed with it for real. A new monitor, and a new updater from `install-updaters`, must start or the previous one stays or is put back, also after a cut run; a signature of an APK release is checked, and can be required (off). None of this has been tried on real equipment.

## Capabilities

The official state of each capability is in `REQUIREMENTS.md`. The register has 56 requirements: 51 implemented, 1 prototype, 4 planned and 0 validated. By progress: 51 done, 1 partial, 0 pending and 4 blocked. This page never states a state that `REQUIREMENTS.md` does not.

## Open questions

* Whether `update` should offer a preview in every ecosystem or only where the updater has one (today it is forwarded only where it exists).
* Whether the window should show the versions as well as the status.

## What it needs from other repositories

* The six updaters, each at the commit named in `pyproject.toml`; a newer one is reviewed before its pin moves.
* Published, signed releases of the SYNWAVE and NEXUSWAVE repositories and a release key in their updaters, before anything of them can be installed by default.
* The releases of the TOOLS repositories, in the local release folders or on GitHub: the signature and `SHA256SUMS` of the monitor, `SHA256SUMS` of the Android app; the Wear OS app publishes no file yet.
* For the Android app, a `SHA256SUMS` that names the published APK and its signature `SHA256SUMS.ed25519.sig`, before `require_apk_signature` can be turned on by default.
* `PySide6`, for the window only.

## Known technical debt and omitted tests

* `update` has never been run for real through this tool; only the commands it builds are tested.
* The Android app publishes no signature of its release, and the `SHA256SUMS` of 0.1.4 names the unsigned build and not the published APK, so that release is refused.
* The window is tested for its texts and its thread rules, not by a person at a screen on each system.
* The updater of A.R.M.O.R. breaks its own installation when it updates itself, so it is updated by hand.
