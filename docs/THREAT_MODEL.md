# Threat model - ELECTRO-HOBBY-3D-UPDATER

This note says what the program protects, who or what it does not trust, where an attacker or a mistake could enter, what stops it and what is left open. It is written from the code of the repository. It was tried against a fake process runner and test releases, and by hand by the maintainer on his own repositories, where `status` has run and `install` once.

The tool does two different things. For the other ecosystems it **hands the job to their updater**, which decides what is installed. For TOOLS it **installs releases itself**. What it protects is **that only what was asked for is run**, and, for TOOLS, **which files arrive**.

## What is protected

* The computer of the person: nothing is installed or updated by itself.
* The choice of the person: one ecosystem and one project at a time from the command line.
* The source checkouts: a TOOLS release is never installed over one, nor over a folder that holds something else.
* The updaters: they are installed at the commits this repository names.

## What is not trusted

* A project name from the command line.
* The releases of TOOLS, from a folder or from GitHub, until they are checked.
* The archive of the monitor.
* An updater that does not finish.

## Entry points

1. **Handing over** (`status`, `install`, `update`; `main.py`). The updater is one of a fixed list (`ecosystems.py`), or one the person added (`extras.py`, `plugins.py`), and is run with the Python of the tool as `python -m <module> --cli ...`, with no shell, never with the current folder on the module path (`-P`; on Python 3.10, where it does not exist, the folder is taken off the path before the module is imported) and, from the command line, from the home folder of the person; `pip` is started the same way (`children.py`). A project name has only letters, digits, `.`, `_` and `-` and does not start with `-`. There is no "update everything": `all` is only for `status`.
2. **Time.** An updater is stopped, with every process it started, after `--timeout-seconds` (900 for `status`, 1800 to install or update).
3. **Installing the updaters** (`install-updaters`; `local.py`, `pins.py`). Each pin must be a whole 40-character commit id; the source, a local repository (the default) or GitHub over HTTPS, must hold that commit; `pip` installs it with `--no-deps`. A newer installed updater is kept unless `--allow-downgrade`.
4. **The TOOLS releases** (`tools_ecosystem.py`). Read from release folders (the default, no network) or from GitHub. From GitHub only HTTPS addresses of GitHub hosts are opened, checked again after a redirect; files are limited to 300 MiB.
5. **The monitor.** `SHA256SUMS` must carry an Ed25519 signature of the key written in the tool, and every file used must match it. The zip is refused with an unsafe name, a link, more than one top folder, more than 20 000 files or 600 MiB, and a first installation checks that the version inside is that of the release. An update is done by the `monitor_updater.py` of the release, verified the same way, which asks before changing anything unless `--yes` is given; the window passes `--yes` after its own confirmation.
6. **The Android apps.** The APK is checked against `SHA256SUMS`, kept in the folder of the tool and never installed on a phone. A `SHA256SUMS.ed25519.sig` in the release must be right for the release key; a release without it installs nothing, unless `require_apk_signature` is set to off.
7. **Versions** (`versions`, `pins`). Only tell. A file read from a source is cut at 1 MiB.

## Controls that stand

* No discovery or install logic for the other ecosystems: each updater keeps its own checks.
* Local sources are the default; a source value that is not recognised is `local`.
* Pinned commits for the updaters.
* A refusal before anything runs for a wrong name or an option an updater does not have.
* A new monitor is started (version and help, with empty folders of its own) before it is used and after its update, and a new updater after `pip`; when it does not start, the previous one stays or is put back, also after a cut run (`rollback.py`).
* A module put in the current folder is not run in place of an updater (`tests/test_current_folder.py`).
* Tests: project names, timeouts, pins, the local source and the TOOLS releases (`tests/`).

## What is left open

* **With `require_apk_signature` set to off, an APK is not authenticated.** A release without a signature is then accepted with a warning: the check finds a damaged file, not one replaced together with its sum, and whoever removes the signature gets the same. The certificate the APK declares is still asked for (`require_apk_certificate`), which refuses an APK signed by someone else, but its signature is not verified by this tool: the phone does that.
* **The start check is not a test of the program.** It shows that it loads. Running it runs code of the release, which was verified first.
* **Running the monitor's updater is running code** of the release, with the rights of the person; the signature says who released it, not that it is harmless. The version inside the zip is checked.
* **A source can withhold or repeat.** An older signed release shown as the only one is installed in a new folder, if the version inside matches. A preliminary release counts, and a folder does not say that it is one.
* **Python finds the updaters by name,** in the installation and in what `PYTHONPATH` names (an entry that is relative there still means the folder of the run, which is the chosen workspace when the window opens an updater). What is installed is not compared with the pin when it is run.
* **The pin names the commit, not the whole supply chain.** `pip` builds the package and may fetch its build tools from the package index, also with a local source.
* **The environment is passed on.** The updaters receive the whole environment, including any token in it.
* **No signature check of its own for the other ecosystems:** whether a revision is good to install belongs to their updater and to the person.
* **The settings file and the environment are trusted:** they choose the sources and the folders.
* **The list of extra updaters is trusted:** `install-updaters` installs what it names, and an enabled one is run. It is only read from the home of the person (or the file the environment names); this tool ships none.
* **Not reviewed independently.**

## Not a boundary

The tool runs on the computer of the person who starts it. It does not defend against someone who already has that account, its settings file, the release folders or the Python installation.
