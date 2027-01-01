<!-- =============================================================================
ELECTRO-HOBBY-3D-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/ELECTRO_HOBBY_3D_BANNER.svg" alt="ELECTRO-HOBBY-3D-UPDATER banner" width="100%">
</p>

# <img src="images/brand/png/icon-64.png" alt="" width="40" height="40" align="absmiddle"> ELECTRO-HOBBY-3D-UPDATER

<p align="center">🇺🇸 <b>English</b> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### One command line and one window for the Electro Hobby 3D ecosystems: pick a system, download and update its packages through the updater that system already has

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Stack-Python%203.10%2B-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/Languages-8-00E5FF.svg" alt="Languages">
  <img src="https://img.shields.io/badge/Version-0.2.5-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-4CAF50.svg" alt="Maturity">
</p>

---

**Honesty check - what actually runs today:** this is a thin dispatcher, not a fifth implementation of ecosystem discovery: it holds no manifest-parsing, install or update logic of its own. Four of the ecosystems have their own updater, which finds its projects through the `<ecosystem>.project.json` manifest of every repository; this tool installs the four as pinned dependencies and runs the one you pick as a separate process (`status` for all of them at once). The dispatching and the commands it builds are tested (291 tests pass, with a fake process runner). `status --ecosystem all` has been run for real against a real checkout of three of the ecosystems and `install` once from a clean environment (one project cloned, built, tested and promoted by the A.R.M.O.R. updater); the maintainer has updated real programs with it, without a record of which; the hand-over to the EH3D updater was added from that updater's own tests and has not been run through this tool against a real checkout. TOOLS is the exception: it has no updater package, so a module of this tool installs the latest release of its repositories after checking what each release publishes; that is tested against made-up releases, and no TOOLS program has been installed or updated with it for real.

---

> **Safety and security status:** it replaces files on your machine through the updaters it runs, so it does only what each of them does, one project at a time and after a confirmation this tool asks for (`--yes` for scripts; without a terminal nothing is run without it). It does not run anything by itself, never updates "everything across the ecosystems", and controls no machine. Each updater is pinned to a reviewed commit, never to a moving branch; what a revision must carry to be installed is each updater's own rule, and by default the four pinned ones install only signed revisions or signed releases. For TOOLS, this tool itself downloads from GitHub releases into its own folder, never over a source checkout, and uses a file only when its published SHA-256 (and, for the monitor, the Ed25519 signature) matches.

## 📋 At a glance

| | |
|---|---|
| Version | `0.2.5` |
| Maturity | Functional |
| Stack | Python 3.10+ / hydra-umc-updater / urtc-updater / eh3d-updater / armor-updater |
| Target | The PC of the person using it |
| On real hardware | Not applicable: nothing here runs on hardware |

**Jump to:** [Overview](#-overview) · [Architecture](#-architecture) · [Security & Safety](#-security--safety) · [Interfaces](#-interfaces) · [Configuration](#-configuration) · [Quick start](#-quick-start) · [Testing](#-testing) · [Troubleshooting](#-troubleshooting) · [Repository Structure](#-repository-structure) · [Related Projects](#-related-projects)

## 🚦 Project status

Each line is one part of this repository and the light says how far it is today. It is written from what the repository can show (tests, builds, runs), not from what is planned.

🟢 Done and verified · 🟡 Works, with known limits · 🟠 Partly done or not verified yet · 🔴 Not done or not working

| Area | State | What it means here |
|---|---|---|
| Software | 🟡 | A thin dispatcher: it holds no discovery, install or update logic of its own and hands `--ecosystem hydra-umc\|urtc\|armor\|eh3d` over to the updater of each ecosystem, which it installs as pinned dependencies. TOOLS is the exception: a module of this tool installs the releases of its repositories. |
| Tests | 🟢 | 291 tests pass (`pytest`) against a fake process runner; six more are skipped when PySide6 is not installed, and two more outside Windows. |
| Real use | 🟠 | `status` has run against a real checkout of three of the ecosystems and `install` has run once from a clean environment; the maintainer has updated real programs with it, without a record of which. No TOOLS release has been installed with this tool yet. |
| Window | 🟡 | The window (a card per ecosystem, a log, eight languages) opens each ecosystem's own updater; its texts and its thread rules are tested, the rest only by hand. TOOLS has no window of its own: its card installs or updates its programs after a confirmation. |
| Integration | 🟠 | The hand-over to the EH3D updater was added from that updater's own tests and has not been run through this dispatcher against a real checkout. |
| Security | 🟡 | Each sub-updater is pinned to a reviewed commit, never to a moving branch; every run is its own process with a time limit; by default the four pinned updaters install only what is signed, and there has been no independent review. TOOLS releases are used only with a matching SHA-256, and the monitor also with a valid signature; the signature of an APK release is required by default (`require_apk_signature`). |
| Real hardware | 🟡 | Run by the maintainer on his own computer against his real repositories. |
| Documentation | 🟢 | README in eight languages, checked against the manifest and the changelog on every change. |

## 🎯 Overview

* **One tool, five ecosystems:** [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC-UPDATER), [URTC](https://github.com/JuanenRac/URTC-UPDATER), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-UPDATER) and [EH3D](https://github.com/JuanenRac/EH3D-UPDATER) each have their own updater, tested in its own repository. This project re-implements none of that: it installs all four as dependencies and dispatches `--ecosystem hydra-umc|urtc|armor|eh3d` to the matching one.
* **Discovery stays with each updater:** every ecosystem finds its projects through the manifest of each repository (`hydra-umc.project.json`, `urtc.project.json`, `armor.project.json`, `eh3d.project.json`), so a new repository appears in its ecosystem by having a manifest and nothing in this tool lists the projects. This tool's own manifest, `electro-hobby-3d.project.json`, belongs to none of the ecosystems by design.
* **Pinned, reviewed dependencies:** `pyproject.toml` pins each updater to a reviewed commit, never to a moving `main`. `versions` shows the installed version of each one and flags any that is behind GitHub.
* **A separate process every time:** each call runs `python -m <that ecosystem's module> --cli ...` as its own interpreter; several argparse programs that may each call `sys.exit()` would corrupt each other if composed in one process. Each one is started without the current folder on the module path (`-P`; the same by hand on Python 3.10) and, from the command line, in your home folder, so a module put in a workspace is not run in place of an updater.
* **Updaters found installed:** another `<name>-updater` package of the same maintainer that is installed in this Python gets its own card and `--ecosystem` value at run time, and is run like the others. This is off until asked for: `ELECTRO_HOBBY_3D_UPDATER_PLUGINS=1` or `"plugins": true` in the settings file turns it on. Tried only with made-up packages in the tests.
* **Extra updaters of your own:** there are none until you list them in `~/.electro_hobby_3d_updater_extras.json` (`ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` names another file): `{"extras": [{"name": "example-updater", "enabled": false, "source": "D:/repositories/EXAMPLE-UPDATER", "commit": "<40>", "version": "1.0.0"}]}`. An entry is off until `enabled` is `true`. With `source` (a folder that holds its repository, or an `https://` address), `commit` (a whole commit id) and `version`, `install-updaters` installs it; without them you install it yourself. `display_name`, `tags`, `accent` and `stripes` say how its card looks. The list installs code with your rights, so put in it only what you trust. Tried only with made-up updaters in the tests.
* **TOOLS installs from releases:** `status`, `install` and `update` cover the GitHub Actions monitor, its Android app and its Wear OS app. The monitor's release is checked (signature of `SHA256SUMS`, then SHA-256) and updated by its own published updater, which asks before changing anything; the APK is checked and kept, to be installed on the phone by hand; a release that publishes nothing installable (today the Wear OS one) is shown as such. The programs go to `~/ElectroHobby3D/tools`.
* **A new version that does not start is not kept:** the monitor of a release is started from the zip before anything is touched (its version and help, with empty folders of its own, no server), and again after its updater has run; if it does not start, or the update is cut (power, a closed window), what was installed is put back at once or at the next run. The installation is copied to `.previous/` first and the version that failed is moved to `.failed/`: nothing of yours is deleted. `install-updaters` does the same for the four updaters, installing again the commit that was there. An APK is not run on this computer, so there is nothing to start: earlier APKs stay. **APK signatures:** `SHA256SUMS.ed25519.sig` in a release is always checked; a release without it installs nothing. `require_apk_signature` is on by default; set to off, such a release is accepted with a warning. Tried only with made-up releases, not on real equipment.
* **What is kept can be put back:** `restore-backup --ecosystem tools <project>` (`--list`, `--backup NAME`) puts an earlier version of a TOOLS program back and keeps the one that was there; `clean-backups --ecosystem tools` (`--keep N`, `--dry-run`) removes the older copies. Free space is checked before a monitor is copied or unpacked, what is done is written to `actions.log` in the programs folder (no paths, bounded size), and the list of releases asked of GitHub is kept for a few minutes and then asked only whether it changed; a used-up hourly limit says when to try again.
* **`status --ecosystem all`:** runs the status checks of the five ecosystems at the same time, prints each report whole in a fixed order and says which failed without stopping at the first.
* **`install` and `update` always need one ecosystem and one project name:** there is no "update everything across every ecosystem", the same stance each updater takes.
* **A window:** with no arguments a Qt Quick window shows a card per ecosystem and a log, opens each ecosystem's own updater and asks it for its status, in eight languages. TOOLS has no window of its own: its card installs or updates its programs after a confirmation.

### 📦 Without GitHub (the default)

The tool works from the repositories of a folder of this computer, or of a network share: `versions` and `pins` read them, and nothing asks GitHub.

* **`install-updaters`** installs each of the four updaters from its local repository at exactly the commit `pyproject.toml` pins (a commit id names its content, so it is the reviewed code). It fetches no other dependency, and an updater newer than its pin is left as it is unless `--allow-downgrade`.
* **EH3D** projects are installed by EH3D-UPDATER (0.1.3 or later) from their signed releases into its own folder, so `--workspace` is only passed to it when you give one.
* The updaters of the other three ecosystems have their own sources; this tool only runs them. Nothing of this has been run for real yet: it is covered by tests.
* **TOOLS** releases follow `update_source` too: with `local` they are read from `<local_root>/<repository>/dist/release-X.Y.Z/` (or `<local_root>/<repository>/release-X.Y.Z/`), with `github` from GitHub, and are checked in the same way; a local folder does not say whether a release is preliminary. `status --offline` asks nothing. A local folder that is not there, or that holds no release folder, is a failure that names where it looked (not "no published release"); a `release-X.Y.Z-github` folder is read too when there is no plain one.

Settings in `~/.electro_hobby_3d_updater_settings.json`: `update_source` (`local`, the default, or `github`) and `local_root` (by default the folder that holds this one); `ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE` and `ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT` win over them. A mirror set with `source_base_url` keeps being used.

```bash
pip install -e . --no-deps
electro-hobby-3d-updater install-updaters --dry-run
electro-hobby-3d-updater install-updaters
electro-hobby-3d-updater versions
electro-hobby-3d-updater status --ecosystem eh3d
```

## 🧩 Role in Electro Hobby 3D

ELECTRO-HOBBY-3D-UPDATER is the fifth piece of the updater family of Electro Hobby 3D and sits above the ecosystems: it wraps the other four rather than replacing any of them. It is the one place where a person who works with more than one ecosystem can see all of them and pick the one to update.

## 🏛️ Architecture

<p align="center">
  <img src="images/architecture.svg" alt="ELECTRO-HOBBY-3D-UPDATER architecture: who uses it, what it holds and what it depends on" width="100%">
</p>

How the parts of this repository fit together: who uses it, what it holds and what it depends on. The picture is drawn from `docs/architecture.json` and checked against the code.

## 🔒 Security & Safety

| Threat | Defense |
|---|---|
| A moving or compromised `main` of an updater reaching this tool | each updater is pinned in `pyproject.toml` to a reviewed commit, never to a branch; to move to a newer one it is reviewed first and the pin changed here |
| One updater breaking another | each call runs the updater as its own interpreter process (`python -m <module> --cli ...`), never imported into this one, so none can change another's arguments, state or exit |
| An updater that hangs (a git prompt waiting for a credential, a dead network) | a time limit on every run: 900 s for `status` and 7200 s for `install` and `update`, changeable with `--timeout-seconds` (0 means no limit) |
| An unwanted bulk change | `install` and `update` take exactly one ecosystem and one project name and refuse `--ecosystem all`; this tool asks before running the updater (`--yes` to skip), and without a terminal it runs nothing without `--yes` |
| Looking at the wrong folder | the workspace is always forwarded explicitly (by default the parent of this tool), because an installed updater would otherwise search under this tool's virtual environment and silently find nothing |
| A commit of unknown origin | left to each updater: by default the four pinned ones install only signed revisions or signed releases |
| Failure of one ecosystem hiding the others | `status --ecosystem all` runs all of them, prints every report and names the ones that failed |
| A TOOLS release that was altered or does not match | the monitor needs a valid Ed25519 signature of `SHA256SUMS` against the key pinned here and matching SHA-256 sums; the APK needs a matching SHA-256, a right signature, which may be missing only when `require_apk_signature` is set to off; otherwise nothing is installed |

**What is not defended:** this tool runs whatever each updater does, with your rights, including the build script of the project you install; the updater of A.R.M.O.R. still breaks its own installation when it updates itself, so update ARMOR-UPDATER by hand; and the tool has had no independent review. Report a vulnerability privately (see [SECURITY.md](SECURITY.md)). The APK is only as trustworthy as the release that publishes it and its checksum.

## 🔌 Interfaces

| Interface | What it is | Where |
|---|---|---|
| Command line | `electro-hobby-3d-updater` with `status`, `install`, `update` and `versions`; for EH3D also `check`, `restore-backup`, `clean-backups`, `signature` and `source` (with `--ecosystem eh3d`; `check` exits 10 when something can be updated); `--version`; `install` and `update` ask first (`--yes` skips the question); exit codes 0, 1 (a run failed or timed out, the answer was no, or `versions`/`pins` could not check something), 2 (`versions`/`pins`: something is behind), 64 (wrong use, or a confirmation was needed and there is no terminal) and 130 (Ctrl+C) | `main.py` For `tools`, `install` and `update` take the repository name; `--preview` changes nothing. |
| Window | no arguments opens a Qt Quick window (a card per ecosystem and a log); it needs the optional `PySide6` extra | `qt_gui.py`, `qml/Main.qml` TOOLS has no window of its own: its card installs or updates its programs after a confirmation. |
| To each updater | a separate process: `python -m <hydra_umc_updater.main, urtc_updater.main, armor_updater.main or eh3d_updater.main> --cli <action> [project] --workspace <folder>` | `ecosystems.py` For TOOLS: `python -m electro_hobby_3d_updater.tools_ecosystem`. |
| GitHub | `versions` reads the `pyproject.toml` of each updater's repository on `main` to compare versions; nothing else | `main.py` For TOOLS, with `github`, it reads the releases of each repository and downloads their files. |

## ⚙️ Configuration

Nothing has to be configured; the options of the command line are the whole configuration, and everything else belongs to each updater.

| Option | Default | Range | What it does |
|---|---|---|---|
| `--ecosystem` | none | `hydra-umc`, `urtc`, `armor`, `eh3d` or `tools`, or the one of an updater found installed; `all` only for `status` | which updater does the work |
| `--workspace` | the parent folder of this tool | a folder | the workspace that every updater scans (always forwarded) |
| `tools_folder` in the settings file / `ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER` / `--workspace` | `~/ElectroHobby3D/tools` | a folder | where the TOOLS programs are installed |
| `require_apk_signature` in the settings file / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE` | on | on or off; only a clear no (0, false, no, off) turns it off | an APK release without a signature of `SHA256SUMS` installs nothing |
| `require_apk_certificate` in the settings file / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE` | on | on or off; only a clear no (0, false, no, off) turns it off | an APK that does not declare the certificate of the releases installs nothing (the signature itself is checked by the phone) |
| `apk_certificate_sha256` in the settings file / `ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256` | the certificate of the releases | a SHA-256 fingerprint | another certificate to ask for, for the day the key changes |
| `start_timeout_seconds` in the settings file | 60 | seconds, above 0 and below 3600 | how long a new monitor may take to answer the start check |
| `--offline` (`status`, `versions`) | off | on or off | skip the GitHub check |
| `plugins` in the settings file / `ELECTRO_HOBBY_3D_UPDATER_PLUGINS` | off | on or off; only a clear yes (1, true, yes, on) in the variable, or `true` in the file | whether other updaters found installed are added |
| `~/.electro_hobby_3d_updater_extras.json` / `ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` | no file: nothing extra | a JSON file with an `extras` list; each entry off unless `enabled` is `true` | your own extra updaters |
| `source_base_url` in `~/.electro_hobby_3d_updater_settings.json` / `ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE` | the local repositories | an `https://` address or a folder of this computer | where `versions` reads the `pyproject.toml` of each updater (`<base>/<repository>/main/pyproject.toml`, or `<folder>/<repository>/pyproject.toml`), for a mirror; any other value is not used. The pinned dependencies are fetched by git, so `git config url.<mirror>.insteadOf https://github.com/` sends them to a mirror too, and the pinned commit still has to match |
| `--timeout-seconds` | 900 for `status`, 7200 for `install` and `update` | a number of seconds; 0 or less means no limit | stop an updater that has not finished |
| the pins | four commits in `pyproject.toml` | a reviewed commit of each updater | which updater code is installed; changed only after reviewing a newer one |

The pins of this release are HYDRA-UMC-UPDATER 0.6.4, URTC-UPDATER 0.4.1, ARMOR-UPDATER 0.3.1 and EH3D-UPDATER 0.1.8.

## 🚀 Quick start

You need Python 3.10 or newer; the window also needs PySide6.

```bash
build.bat                                   # ./build.sh on Linux: a venv and an editable install (pulls the four pinned updaters)
pip install -e ".[dev]"                     # the same by hand; add ".[gui]" for the window
python -m pytest tests -q
electro-hobby-3d-updater status --ecosystem all
electro-hobby-3d-updater versions
electro-hobby-3d-updater install --ecosystem urtc URTC-TESTER
electro-hobby-3d-updater update  --ecosystem hydra-umc HYDRA-UMC-SERVER
electro-hobby-3d-updater status  --ecosystem tools
electro-hobby-3d-updater install --ecosystem tools TOOLS-GITHUB-ACTIONS-MONITOR
```

`run.bat` / `run.sh` with no arguments open the window. `install` and `update` need one ecosystem and one project name, spelled as that ecosystem's own manifest declares it.

## 🧪 Testing

The suite has 291 tests that pass (`pytest tests`), and six more that are skipped when PySide6 is not installed, and two more outside Windows. They run against a fake process runner, with no network and no real subprocess, and cover: the registry has the five ecosystems in order, an updater found installed is added without being imported (only when asked for), so is an extra of your own list once it is turned on, and one that says it has no published release is announced before it is run; `status` runs the right module and forwards `--offline`; `status --ecosystem all` runs every ecosystem once, prints them in order, runs them at the same time and never stops at the first failure; `install` and `update` need one ecosystem and one project and reject `all`; a failing updater passes its own exit code on; the workspace defaults to the parent folder; `versions` reports the installed versions, flags an updater that is behind and never contacts GitHub with `--offline`; an updater that hangs is stopped with a clear message and a zero timeout means no limit; and the texts of the window exist in all eight languages. The CI runs `python tools/ci_validate.py` (manifest, version, changelog and README parity) and then `python tools/build_test.py`, which compiles every source and runs the suite. The CI also runs the suite on Python 3.10 and 3.13, the oldest and the newest the package promises, and a test in `tools/` checks that the code is still read by the grammar of the oldest one. The TOOLS tests use made-up releases and cover the signature and checksum checks, unsafe zips, install, update, preview and the refusal to install over a source checkout.

## 🏗️ Build & Release

The version lives in `pyproject.toml`, in `electro-hobby-3d.project.json` and in the package, and each version has its entry in [CHANGELOG.md](CHANGELOG.md). `build.sh` / `build.bat` make a virtual environment, install this tool with its four pinned updaters and compile-check it; `build-test.sh` / `build-test.bat` do the same and then run the suite; `test.sh` / `test.bat` run only the tests, each in a live panel, and none changes the version. Releases are published on GitHub; the tool is installed from this repository and is not on PyPI.

## 🩺 Troubleshooting

| Symptom | What to do |
|---|---|
| An ecosystem reports no projects | The updater scans the workspace for sibling folders with its manifest; pass `--workspace` with the folder that holds the repositories. |
| `versions` says an updater is BEHIND (exit code 2) | The pins are deliberate: review the newer commit of that updater, put it in `pyproject.toml`, bump this tool's version and reinstall. |
| The window does not open | It needs PySide6: `pip install -e ".[gui]"`; the command line works without it. |
| An updater ran for too long | It was stopped after the limit (900 s for `status`, 7200 s for `install` and `update`); an `install` or `update` may be half done, so run `status` first; raise it with `--timeout-seconds`, or 0 for no limit. |
| ARMOR-UPDATER breaks after updating itself | Its editable install points at its staging folder: update ARMOR-UPDATER by hand and run `build.bat` / `build.sh` again. |

## 📂 Repository Structure

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of ELECTRO-HOBBY-3D-UPDATER" width="100%">
</p>

<details>
<summary>Text version of the tree</summary>

```text
ELECTRO-HOBBY-3D-UPDATER/
├── src/electro_hobby_3d_updater/
│   ├── ecosystems.py                            the one place that names the ecosystems
│   ├── plugins.py                               the other updaters found installed
│   ├── extras.py                                the extra updaters listed by the person
│   ├── main.py                                  the command line, the dispatch and the versions
│   ├── children.py                              how the text of the updaters is written and read
│   ├── local.py                                 working without GitHub: the local source and install-updaters
│   ├── tools_ecosystem.py                       TOOLS: verifies, installs and updates its releases
│   ├── rollback.py                              start check of a new version and the way back
│   ├── qt_gui.py qml/                           the Qt Quick window and its QML
│   ├── i18n.py                                  the words of the window in eight languages
│   └── assets/                                  the icon of the program
├── tests/                                       the dispatching against a fake process runner
├── docs/                                        the data of the Architecture and Repository Structure pictures
├── tools/                                       CI check, build check, README check, picture tools
├── images/                                      banner and the Architecture and Repository Structure pictures
├── .github/                                     CI and release workflows, issue and pull-request templates
├── build.sh build.bat                           venv, editable install and compile check in a live panel
├── build-test.sh build-test.bat                 the same, then the real test suite
├── run.sh run.bat                               start the window, or the command line with arguments
├── bump*.py                                     the scripts that raise the version
├── electro-hobby-3d.project.json                the manifest: version, role and maturity
├── pyproject.toml                               the package and the four pinned updaters
├── CHANGELOG.md                                 what changed in each version
├── AGENTS.md                                    the rules for anyone who changes the repository
├── SECURITY.md SUPPORT.md                       how to report a vulnerability and where to ask
└── CONTRIBUTING.md CODE_OF_CONDUCT.md LICENSE   how to contribute, the code of conduct and the licence
```

</details>

## 🗺️ Roadmap & Known limits

**Known limits today**

* the maintainer has updated real programs with it, without a record of which; `install` is recorded once; `status` has run against a real checkout of three ecosystems.
* No TOOLS program has been installed or updated with this tool for real, and the window of this change has only been loaded without a screen.
* The hand-over to EH3D-UPDATER has not been run through this tool against a real checkout.
* There is no "update everything across the ecosystems", by design.
* Whether a commit must be signed is up to each updater, and the A.R.M.O.R. updater breaks its own installation when it updates itself.
* The tool has had no independent review, and it is not on PyPI.

**Next**

* Run `status`, `install` and `update` for the EH3D projects through this tool on a real checkout.
* Move the pins to newer reviewed commits of the four updaters as they release.
* Run `update` for real on an ecosystem and record what shows up.

## 🌍 Languages

README and texts exist in English, Spanish, French, Italian, German, Chinese, Japanese and European Portuguese.

## 🔗 Related Projects

This tool is the fifth piece of the updater family of JuanenRac (Electro Hobby 3D); it wraps the other four rather than replacing any of them:

* [HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER): detects, installs and updates the HYDRA-UMC repositories
* [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER): detects, installs and updates the URTC repositories
* [ARMOR-UPDATER](https://github.com/JuanenRac/ARMOR-UPDATER): detects, installs and updates the A.R.M.O.R. repositories
* [EH3D-UPDATER](https://github.com/JuanenRac/EH3D-UPDATER): detects, installs and updates the EH3D repositories
* [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC), [URTC](https://github.com/JuanenRac/URTC), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-COMMON), [EH3D](https://github.com/JuanenRac/EH3D-DOCS): the four ecosystems with an updater of their own

## 📚 Documentation

* [Changelog](CHANGELOG.md): every version, what changed and what was found.
* [Scope](docs/SCOPE.md): what the program is for, what it will not do and what it never decides.
* [Requirements](docs/REQUIREMENTS.md): the register of capabilities, the state of each and the test that shows it.
* [Status](docs/STATUS.md): what exists, what is missing and what is still open.
* [Threat model](docs/THREAT_MODEL.md): what the program protects, what it does not trust and what stays open.
* [Not yet](docs/NOT_YET.md): good ideas that are left out of this version.
* [Rules for changing the repository](AGENTS.md): the rules for anyone who changes the repository.
* [Contributing](CONTRIBUTING.md), [Security policy](SECURITY.md) and [Support](SUPPORT.md).
* The documentation of each ecosystem's own updater lives in its repository (see Related Projects).

## 🤝 Contributing & Community

* Before a pull request run `python -m pytest tests -q` and `python tools/ci_validate.py`: both must pass. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md).
* The README exists in eight languages: a change to the text is made in all eight files, and the two pictures are drawn from `docs/architecture.json` and `docs/structure.json` by `tools/make_architecture.py` and `tools/make_structure.py`.
* This tool must stay a dispatcher: logic that discovers, installs or updates belongs in the updater of the ecosystem, not here, and a new ecosystem is a one-line change in `ecosystems.py`.
* Report a vulnerability privately: [SECURITY.md](SECURITY.md). Questions, ideas and reports: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTHOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENSE

Software: GPL-3.0-or-later. See [LICENSE](LICENSE). Hardware designs of the suite use CERN OHL-S.
