# Changelog

All notable changes to this project are documented here.

## [Unreleased]

## [0.2.5] - Installations that ask first and recover from a cut

**Safety:** `install` and `update` ask before they run anything, an Android app is kept only when its version is the one of the release, and an update is ready only when the requested version is installed.

**New:** restore or clean the backups of the TOOLS programs, a log of what was done, and clearer failures when a download is cut or a source is not there.

### Added

- **`restore-backup` and `clean-backups` for the TOOLS programs:** an earlier version is put back (the one in use is kept) or the older copies are removed (`--keep`, `--dry-run`).
- **A log of what was done** (`actions.log` in the programs folder, bounded, with no paths), and a free space check before the monitor is copied or unpacked.
- **The window remembers its language, asks before closing while something runs, and does not change the folder then;** the copy button says what it does.
- **`status --tools-folder`** gives the folder of the TOOLS programs; `status --ecosystem all --workspace` no longer takes the folder of the checkouts for it.

### Security

- **`install` and `update` ask before they run anything:** the question names the project, its ecosystem and the folder. `--yes` (or `ELECTRO_HOBBY_3D_UPDATER_ASSUME_YES=1`) answers it for scripts; without a terminal and without it nothing is run (exit code 64). EH3D-UPDATER is then told not to ask a second time.
- **An Android app is kept only when the version inside it is the one of the release**, so an older signed app published under a newer number is refused.
- **`pip` is no longer given `GITHUB_TOKEN` or `GH_TOKEN`** by `install-updaters`: the build code of what is installed has no use for them.

### Fixed

- **`install-updaters` from a local repository no longer needs the network** when `setuptools` 70 or later is installed.
- **The record of an installation that did not finish is kept for each updater,** so a second one no longer writes over the first, and the one that last worked is the one put back.
- **A mirror that is a folder of this computer is read as a local source,** and `update_source: local` is honoured by every command.
- **GitHub is asked less and says when to try again:** the list of releases is cached and revalidated, and a used-up limit names the time.
- **Smaller ones:** `bump.py --dry-run` shows the next version, the validator runs the banner check, `build-test.bat` uses the Python launcher, updating `ARMOR-UPDATER` with itself is warned about, and some texts in the scripts and the READMEs are corrected.
- **Ctrl+C stops what was started:** the updater and everything it started are ended, and the command ends with exit code 130.
- **`install` and `update` may take 7200 seconds** (before: 1800, less than some updaters give a build alone), and a run stopped by the limit says that it may be half done.
- **`versions` and `pins` no longer end with 0 when they could not check something** (exit code 1, with the count), and `versions` also says when this tool itself is behind its source.
- **An update of the monitor is "ready" only when the requested version is installed:** an updater that ends well without changing anything, or leaves another version, is a failure.
- **After a cut update, what was written into `config` and `data` since then goes back with the previous version;** an older file it replaces is kept beside it.
- **A download cut in the middle is an error that is said**, not a crash, and `status` still shows the other programs.
- **`run.bat` keeps the exit code of the program** and passes paths with `&` whole.
- **The security policy, the support page, the contribution guide and the READMEs describe this program**, including that a signature of an APK release is required by default and that `versions` reads the local repositories by default.
- **TOOLS with the local source no longer says "no published release" when it did not find where to read:** a repository folder that is not there, or with no release folder, is now a failure (exit code 1) that names the folder and says how to read GitHub instead. A `release-X.Y.Z-github` folder is read when there is no plain one.
- **The package installs from the public repository again:** every updater it depends on can be read by anyone, and the checks of the repository run again.

### Changed

- **The pinned updaters are HYDRA-UMC-UPDATER 0.6.4, URTC-UPDATER 0.4.1, ARMOR-UPDATER 0.3.1 and EH3D-UPDATER 0.1.7.**
- **Updaters found installed are added at run time:** a `<name>-updater` package of the same maintainer gets its own card and `--ecosystem` value, and can say how it is shown with an `ecosystem.json`. `ELECTRO_HOBBY_3D_UPDATER_PLUGINS=0` or `"plugins": false` turns it off. The package depends on the updaters of HYDRA-UMC, URTC, A.R.M.O.R. and EH3D.

## [0.2.4] - Electro Hobby 3D Updater: latest pins of every ecosystem updater

### Changed

- **The README and the status page say that the maintainer has updated real programs with this tool** (which ones is not recorded), in the eight languages, instead of saying that `update` was never run for real.
- **The updaters are pinned at their newest releases:** HYDRA-UMC-UPDATER 0.6.3, EH3D-UPDATER 0.1.6, SYNWAVE-UPDATER 0.0.4 and NEXUSWAVE-UPDATER 0.0.6 (URTC-UPDATER 0.4.0 and ARMOR-UPDATER 0.3.0 were already the newest).

## [0.2.3] - Android apps of TOOLS are checked against the release certificate (not tried on a phone)

### Security

- **An Android app of TOOLS is kept only when it declares the certificate of the releases:** the certificate of the APK Signing Block (schemes v2, v3 and v3.1) must be the one the published app is signed with; another one, or none that can be read, installs nothing and keeps the version. On by default: `require_apk_certificate` / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE` turns it off and `apk_certificate_sha256` / `ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256` names another. The signature itself is checked by the phone. The published app 0.1.4 declares the certificate asked for; not tried on a phone. The Android apps of EH3D are installed by EH3D-UPDATER, which has its own check.

### Changed

- **One word for one thing in the translations:** Spanish says "archivo" (it said "fichero" in places); Chinese says "机器" for the machine. The term the suite already used most was taken; no native speaker reviewed it.
- **A test that failed now and then:** the Android package of the tests was built with the time of the moment, so two calls could differ; it now has a fixed date.
- **The SYNWAVE updater is pinned at 0.0.3 and the NEXUSWAVE updater at 0.0.4:** their newest releases.
- **The EH3D updater is pinned at 0.1.5:** installing EH3D from the signed releases of GitHub (`source --set releases`) works from the general updater too.

- **The workflows are checked by zizmor, as advice:** `.github/workflows/zizmor.yml` calls the shared reusable workflow, pinned by its full commit; only a finding of high severity fails the run, and everything from low severity up is listed in the summary of the run.

### Fixed

- **The READMEs name the pins that `pyproject.toml` has:** the eight of them still gave earlier versions of the updaters (EH3D-UPDATER 0.1.3 where the pin is 0.1.4) and said that the SYNWAVE pin had no tag.

## [0.2.2] - Android releases are installed only with a valid signature, and more EH3D commands (not tried on real equipment)

### Security

- **An Android release without a signature installs nothing:** `require_apk_signature` is now on unless it is set to a clear no (0, false, no, off) in the settings or in `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE`. The signed release 0.1.4 of the monitor's Android app passes the check; a release that publishes no `SHA256SUMS.ed25519.sig` is now refused. The certificate inside the APK is not read by this tool. Not tried on a phone.

### Added

- **The other commands of EH3D-UPDATER:** `check` (exit 10 when something can be updated), `restore-backup`, `clean-backups`, `signature` and `source`, each with `--ecosystem eh3d`, handed over as they are. `source --set releases` needs an EH3D-UPDATER newer than 0.1.4. Tried against a fake runner only.

## [0.2.1] - The previous version stays when a new one does not start, and signed APK releases are checked (not tried on real equipment)

### Security

- **A signature of an Android release is checked, and can be required:** a `SHA256SUMS.ed25519.sig` in an APK release must be right for the release key, and with `require_apk_signature` (or `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE`) a release without it installs nothing. It is off, because the published APK releases are not signed yet; an unsigned one is installed with a warning and `status` says `(not signed)`.
- **A `--workspace` such as `\projects` keeps the drive of the current folder on Windows:** it was handed over as it was, and the updater, which runs from the home folder, read it on the drive of that folder.
- **A module in the current folder can no longer run in place of an updater:** the updaters and `pip` are started without the current folder on the module path (`-P`, and an equivalent on Python 3.10), and from the command line in the home folder of the person. A relative `--workspace` is made absolute first; a relative path in a setting is now read from the home folder.
- The threat model says that the Android releases publish no signature of `SHA256SUMS`, so the APK is still checked only against its SHA-256.

### Fixed

- **A failed APK update no longer damages the record of the installed version:** the record is written aside and moved into place, so a write that fails (a full disk) leaves the previous one.

### Added

- **A new monitor that does not start is not kept:** it is started from the zip before anything is touched and again after its updater; when it fails, or the update is cut, what was installed is put back at once or at the next run. The installation is copied to `.previous/` first and the failed one is moved to `.failed/`; nothing is deleted. The time limit is `start_timeout_seconds`. Tried with made-up releases, not on real equipment.
- **`install-updaters` puts the previous updater back** when the new one does not start or `pip` leaves it broken, also after a run that was cut.
- **Tests of signed APK releases, the start check and the way back** (`tests/test_rollback.py`), with failures and cuts at each step. 31 new tests.
- **Tests of the required signature of the monitor and of failed updates:** with a key made by the tests, a release signed by another key, altered or without a signature runs nothing and keeps the version; so do a monitor updater that stops with an error and an APK that cannot be written. 7 new tests.
- **A threat model** (`docs/THREAT_MODEL.md`, linked from the README files in the eight languages and listed in the Repository Structure): what the program protects, what it does not trust, the entry points (handing over to the updaters, installing them at their pins, the TOOLS releases, the monitor and the APKs), the controls that stand and what stays open, among it that the APKs are checked against an unsigned `SHA256SUMS` and that Python finds the updaters by name, the current folder first.

### Changed

- The pins of URTC-UPDATER, ARMOR-UPDATER, EH3D-UPDATER and SYNWAVE-UPDATER are their latest releases, 0.4.0, 0.3.0, 0.1.4 and 0.0.2 (the commits their tags point to).
- The pin of NEXUSWAVE-UPDATER is its release 0.0.2 (the commit its tag points to).
- The README now starts with the name and e-mail of the author.
- The pin of ARMOR-UPDATER is its latest release, 0.2.9 (the commit its tag points to), instead of 0.2.8.

## [0.2.0] - TOOLS as the seventh ecosystem, SYNWAVE and NEXUSWAVE covered, updated pins

- **TOOLS is the seventh ecosystem and installs from releases:** `status`, `install` and `update` cover the GitHub Actions monitor, its Android app and its Wear OS app, from the latest release of each repository. The monitor is used only with a valid Ed25519 signature of `SHA256SUMS` and matching SHA-256 sums, and is updated by its own published updater, which asks before changing anything; the APK is checked and kept, to be installed on the phone by hand; a release that publishes nothing installable is shown as such. The programs go to `~/ElectroHobby3D/tools` (`tools_folder`, `ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER` or `--workspace`), never over a source checkout.
- **The window has seven cards in four columns;** the TOOLS card has a button that installs or updates its programs after a confirmation.
- **TOOLS releases can come from a local folder:** they follow `update_source` as the other ecosystems do. With `local`, the default, they are read from `<local_root>/<repository>/dist/release-X.Y.Z/` or `<local_root>/<repository>/release-X.Y.Z/` and nothing is asked of GitHub; the signature and SHA-256 checks are the same. A local folder does not say whether a release is preliminary.
- **SYNWAVE and NEXUSWAVE are covered, with their own updaters and no published releases yet:** they follow EH3D in the registry, the command line and the window (HYDRA-UMC, URTC, A.R.M.O.R., EH3D, SYNWAVE, NEXUSWAVE). `pyproject.toml` pins SYNWAVE-UPDATER and NEXUSWAVE-UPDATER 0.0.1 (skeletons) by commit, and `status`, `install`, `update`, `versions`, `install-updaters` and the window hand them the job like the other updaters. No repository of either family has a release and their updaters hold no release key, so on their default channel nothing is installed; this tool says so before each of their actions, in the `versions` report and on their cards. Neither has `--preview`, which is refused with exit code 64.
- **The pins of the HYDRA-UMC, URTC and A.R.M.O.R. updaters are their latest releases (0.6.2, 0.3.9 and 0.2.8).**
- **`pins` no longer says a repository is not reachable when it only has no version tag:** the message names both causes.
- **The two new ecosystems have their own colours** (SYNWAVE: white, silver, red and black; NEXUSWAVE: white, silver and blue), and the window has a larger minimum size.

## [0.1.9] - Pinned to the latest releases of the four updaters

- **No workflow runs on a timer any more:** the scheduled triggers (and the notice sent to the central dashboard, where there was one) are removed, so GitHub Actions only works on the software of this repository when it changes or when a person starts it.

- **The four updaters of the umbrella are pinned to their latest releases:** HYDRA-UMC-UPDATER 0.6.1, URTC-UPDATER 0.3.7, ARMOR-UPDATER 0.2.7 and EH3D-UPDATER 0.1.3 (the commit its tag points to).

- **The folder of releases, `dist`, is not part of git.**

## [0.1.8] - Work without GitHub: local source, updaters installed from the local repositories

- **The pin of EH3D-UPDATER is its release 0.1.3,** which installs and updates from a folder of signed releases. Its commit is in the local repository, so `install-updaters` installs it; GitHub does not have it yet.

- **It works without GitHub by default (changes where `versions` and `pins` look):** the new setting `update_source` is `local` unless it is set to `github` (a `source_base_url` that was already set keeps being used): `versions` and `pins` read the repositories of `local_root`, by default the folder that holds this one, and ask no network.
- **New command `install-updaters`:** installs each of the four updaters from its local repository at exactly the commit `pyproject.toml` pins, fetching no other dependency; `--dry-run` shows what it would do, and an updater newer than its pin is kept unless `--allow-downgrade`. Tried with a fake `pip`, not for real.
- **The workspace is no longer forced on an EH3D-UPDATER that installs releases:** from its 0.1.3 on, with its default source, `--workspace` is passed to it only when you give one (it would otherwise install into the folder of the source checkouts).
- **The validation of the repository refuses the address of a real machine of the workshop** in a tracked file, as the other repositories of the suite do.

- **Every code file carries the header of authorship with the mail of the author:** the name of the repository and the path of the file, the author with his mail and the licence; `tools/headers.py` writes it (`--write`) and `tools/ci_validate.py` fails on a code file without it.
- **The source of `versions` is a setting:** `source_base_url` in `~/.electro_hobby_3d_updater_settings.json` (or `ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE`) reads the version of each updater from a mirror, an `https://` address or a folder of this computer, instead of GitHub, which stays the default; any other value is not used. The README says how git sends the pinned dependencies to a mirror (`url.<mirror>.insteadOf`), the pinned commit still has to match. 9 new tests.

## [0.1.7] - The pins of the latest updaters and clear messages for cut or damaged data

- **The README says that URTC-UPDATER does not install an unsigned revision by default,** unlike the other updaters it runs.

- **The README no longer names an old release as the latest one**, in its eight languages.

- **The pins of the URTC, A.R.M.O.R. and EH3D updaters are their latest releases (0.3.4, 0.2.5 and 0.1.2):** they refuse or report damaged and cut answers, read files in another encoding and keep local files with any name across an update on Windows.
- **Names outside ASCII no longer break the report of an updater on Windows:** each updater is asked to write UTF-8 when its output is captured and to replace what the console cannot hold otherwise, and what comes back (and what `git` writes) is read without failing on a character that cannot be decoded.
- **A download cut in the middle is an unknown version, not an error:** `versions` says that GitHub could not be reached.
- **A damaged or differently encoded `pyproject.toml` is reported by `pins`:** it ends with a message and exit code 64 instead of an error or an empty all-clear; a byte-order mark is accepted. The window says so when an updater cannot be started.

## [0.1.6] - The pins of the four updaters are their latest releases, the project documents and a register of requirements with their tests, and safer names and workflows

- **The dashboard notifier reads the repository, ref and commit from environment variables:** the workflow no longer expands them inside the shell script, so the step has nothing to inject into and passes the workflow security scan.

- **A project name that starts with a hyphen or has odd characters is refused before anything runs:** `install` and `update` stop with exit code 64 instead of passing it to the sub-updater, where it could be read as an option.
- **A pin by an abbreviated commit id is reported, and fails the check before a release:** `tools/check_pins.py --strict` needs the whole 40-character commit.
- **The version read from the repository is limited in size** (one mebibyte) like the other network reads.
- **The Real hardware row of Project status is no longer green:** it said "not applicable" with a green light, the only hardware row in green; it uses the light the family uses for a row that does not apply (in the eight languages).
- **The validation of the manifest, versions and documents is the shared one of the suite:** the CI calls the reusable validation workflow (pinned by commit) instead of carrying its own copy of the steps; the checks of this repository stay as they were.

- **The pins of the four updaters are their latest releases** (HYDRA-UMC 0.5.9, URTC 0.3.2, A.R.M.O.R. 0.2.4, EH3D 0.1.1), so a new installation brings the repositories and versions published since.
- **Requirements with identifiers and tests that name them:** `docs/REQUIREMENTS.md` is the register of what the program must do, one row for each capability with an identifier (`EHUP-001` on), its state (planned, prototype, implemented or validated), how far it is (done, partial, pending or blocked), its evidence and the test that shows it; a capability that is not written names the test that will show it. `tests/test_requirements.py` reads the table and fails when a test does not exist, when a state does not agree with the progress or the evidence, when `docs/STATUS.md` does not say the same numbers, when a README does not link the documents or when a document holds a date or a private reference. The five documents of the family (`docs/SCOPE.md`, `docs/REQUIREMENTS.md`, `docs/STATUS.md`, `docs/NOT_YET.md` and `AGENTS.md`) are in the repository and are linked from the eight READMEs.

## [0.1.5] - The pins of the four updaters are their latest releases, a pin that is behind fails the check before a release, and the window carries the new icon

- **The test count of the README files is the one of the CI:** 60 tests pass and one more is skipped when PySide6 is not installed.
- **The window carries the new icon:** the icon files inside the package are the icon of the program, so the title bar and the task bar show it.
- **A pin that is behind fails the check before a release:** `tools/check_pins.py --strict` exits 1 when a pinned updater is behind its latest release, and the workflow runs it when it is started by hand; the normal runs still only warn.
- **Brand:** Add the application icon and the logos of the program.
- **Shared checks updated:** the validator also compares the badge and the Version row of the README with the manifest, fails when one of its checks cannot run, and the CHANGELOG step of the workflow reads the base branch from the environment.

- **A sub-updater that runs out of time is stopped with everything it started:** `--timeout-seconds` ends the whole tree of processes, not only the first one.
- **`bump.py` raises the version in one step:** the native version, the manifest and the changelog heading, like the other updaters (`--dry-run` writes nothing).
- **The pins of the four updaters are their latest releases** (HYDRA-UMC 0.5.6, URTC 0.2.7, A.R.M.O.R. 0.2.0, EH3D 0.0.8): their command lines were checked to accept the options this tool passes, and a new installation brings their fixes.
- **`versions` compares versions of different length correctly:** `0.8.0` is the same as `0.8.0.0`, so it is no longer reported as behind.
- **Monthly dependency updates:** Dependabot opens one grouped pull request a month for the GitHub Actions and the Python dependencies.
- **A line for every change:** a pull request that changes code must add a line under `[Unreleased]` of this file (`tools/changelog_pr_check.py`; the label `no-changelog` skips it).
- **Tested on the oldest and the newest Python it promises:** the CI runs the suite on Python 3.10 and 3.13, and `tools/test_python_minimum.py` reads every source with the grammar of the oldest version named in `pyproject.toml`, looks for standard-library modules newer than it and checks that the matrix of the workflow names it.
- **The workflows are hardened:** every action is pinned by its commit with its version in a comment, and the checkouts keep no credentials.
- **More tests:** the words of the window in every language (no empty text, the same markers in all), the versions and the tags, and the pins that are odd.

## [0.1.4] - The EH3D updater it dispatches to is the latest one, with a preview of the install, and a warning for pins that are behind

- **The pin to the EH3D updater is its latest release (0.0.4):** `install --preview` now reaches it too (the updater of that ecosystem has it from this version), and the tests counted in the README are the real ones (31).
- **`--preview` and `--no-build` for `install` and `update`:** `--no-build` is passed to the four updaters; `--preview` is passed to the ones whose own command has it and is refused with exit code 64 for the others, without running anything.
- **`pins` command and a CI warning:** compares the commits pinned in `pyproject.toml` with the latest tag of each updater's repository (exit code 2 when one is behind); the CI prints a warning for a late pin and never fails, and a repository that cannot be reached is skipped.

## [0.1.3] - The EH3D updater it dispatches to is the latest and the version it reports is the real one

- The default workspace is the parent folder only for a source checkout (otherwise the current folder), and the runtime version matches the package one.
- The updater of the EH3D ecosystem it dispatches to is pinned to its latest version (it was still the first one), so a new installation brings the weekly manifest checks, the dependencies between repositories and the safer installation.

## [0.1.2] - The README in the universal layout, the live panel of the scripts and the check of the layout in the CI

- **README in the universal layout, in eight languages:** the README has the same sections in the same order as the other repositories of the family (status, overview, architecture, features, security, interfaces, configuration, quick start, testing, structure, roadmap and known limits), with figures taken from the code and from the tests that were run. The Architecture and Repository Structure pictures are drawn from `docs/architecture.json` and `docs/structure.json` by `tools/make_architecture.py` and `tools/make_structure.py`, and the CI checks that they match.
- **The build, build-test and test scripts show a live panel:** a banner with the name and version, one line per step with its time, the number of tests that passed and a summary at the end, with the whole output kept in a log file. `test.sh` and `test.bat` run only the tests and never change the version; without `tools/pretty_run.py` the scripts behave as they always did.
- **The layout of the README is checked in the CI:** the validator runs `tools/universal_readme_check.py` and lists, as a warning, what differs from the universal layout of the README.

## [0.1.1] - Pins that match the updaters of today and build scripts that work with any python

- **The four updaters are pinned to their current commits** (HYDRA-UMC-UPDATER 0.4.8, URTC-UPDATER 0.1.7, ARMOR-UPDATER 0.1.4 and EH3D-UPDATER 0.0.1, with their build fixes). The old pins of the URTC and EH3D updaters did not know the `evidence` and `components` fields of the manifests, so every URTC and EH3D repository was reported as an invalid manifest.
- **The build scripts no longer need the venv to have an activate script:** the python first on the PATH may be a stripped one (for example the one that ESP-IDF installs) whose venv has none. The venv is made with the `py` launcher when there is one and its folder is put first on the PATH.
- **The windows of the four updaters, and this one, close without filling the console with `Cannot read property ... of null`** (the windows are deleted before the object their bindings read); the four updaters are pinned to the commits that carry it.
- **An environment made before 0.1.0 has to be rebuilt once** (`build.bat` / `build.sh`): it lacks the EH3D updater, and its old updaters print a warning for every repository they do not understand.

## [0.1.0] - The fourth ecosystem

- **EH3D is the fourth ecosystem:** `--ecosystem eh3d` dispatches to EH3D-UPDATER (pinned to its first release, 0.0.1), `status --ecosystem all` runs the four at the same time and prints them in the fixed order HYDRA-UMC / URTC / A.R.M.O.R. / EH3D, and `versions` lists the fourth updater too.
- **Window:** a fourth card for EH3D with its own accent and description, "Check all four" and the texts of the subtitle, the tagline and the About window, in the eight languages.
- **Documents:** the eight README files, the manifest and the keywords name the four ecosystems; the EH3D updater has been added from its own tests and has not been run through this dispatcher against a real checkout yet.
- **Tests:** the registry, the order of the report, the simultaneous run and `versions` are covered for four ecosystems (19 tests).

## [0.0.9] - Window threads, time limits, the right workspace for the sub-updater windows

- **Window:** the worker thread that runs a check used to change the log and the busy flag of an object that belongs to the window's thread, and two fast clicks could start two workers because the flag was set inside the worker. The worker now only emits signals that Qt delivers to the window's thread, and the busy flag is set before the worker starts.
- **Sub-updater windows:** "open" started the window of an updater without telling it which folder holds the projects, so an updater installed in this tool's virtual environment looked for them inside that environment. The window now starts in the chosen workspace and receives it through `HYDRA_UMC_WORKSPACE` and `ARMOR_WORKSPACE` (URTC-UPDATER uses the current folder).
- **Time limits:** `status`, `install` and `update` stop a sub-updater that has not finished after `--timeout-seconds` (900 for status, 1800 for install and update, 0 for no limit) and say so, instead of waiting for ever for a git prompt.
- **`versions`:** the hint for an updater that is behind the main branch now says to update the pinned commit in `pyproject.toml` (reinstalling would install the same pin again).
- **Scripts:** `build.sh` and `build-test.sh` find the virtual environment of Windows under Git Bash (`.venv/Scripts`) as well as `.venv/bin`.
- **Tests:** timeouts and the thread hand-over are covered (19 tests).

## [0.0.8] - Functional

- Maturity moves from scaffolding to functional: `install` has now been run for real from a clean environment (ARMOR-COMMON cloned, built, tested and promoted by the ARMOR updater), on top of the real `status` and `versions` runs.
- The URTC updater is pinned to its current commit (0.1.2), which installs an unsigned revision with a warning instead of refusing it.
- The READMEs in the eight languages say what has run for real and that `update` has not yet.

## [0.0.7] - Portuguese, updaters pinned to current commits

- European Portuguese is the eighth language: the window texts (`i18n.py`), the language selector and a full `README_por.md`; every README links to it from its language bar, and the documentation checks now require it.
- The three sub-updaters are pinned to their current commits (HYDRA-UMC-UPDATER 0.4.7, URTC-UPDATER 0.1.1, ARMOR-UPDATER 0.1.4).
- The log has a small copy button (an icon of two sheets) that copies the whole log, so it can be pasted into a message; it turns green for a moment when it has copied.

## [0.0.6] - Pinned sub-updaters, `versions`, parallel `status all`

- **Pinned dependencies:** the three sub-updaters are pinned to reviewed
  commits (HYDRA-UMC-UPDATER 0.4.6, URTC-UPDATER 0.0.7, ARMOR-UPDATER 0.0.7)
  instead of `@main`, so an install always gets exactly what was reviewed.
- **`versions` (new):** shows the installed version of each sub-updater and
  flags one that is behind its GitHub `main` (exit code 2); `--offline`
  shows only what is installed.
- **`status --ecosystem all` runs the three at the same time** and prints
  each report whole, in the fixed HYDRA-UMC / URTC / A.R.M.O.R. order.
- **build-test.sh/.bat** install the dependencies only when `pyproject.toml`
  changed since the last run (16 s -> 2 s on a repeat run); otherwise they
  only relink this project.
- **Tests:** 16 (new: parallel run, output order, `versions` online and
  offline).
- READMEs in all 7 languages: real repository counts from a fresh
  `status --ecosystem all` (55 HYDRA-UMC, 7 URTC, 17 A.R.M.O.R.), the
  pinned dependencies, `versions`, and the limits inherited from the
  sub-updaters (ARMOR-UPDATER breaking itself when it updates itself; only
  URTC-UPDATER verifies commit signatures).

## [0.0.5] - The logo shows when the updater is opened from Electro Hobby 3D Updater

- The window icon and the emblem at the top of the window are now looked for inside the package (`assets/`), so they also show when it is installed and not run from its own folder.

## [0.0.4] - The check box, an About window and the icon

- **The check box *Without asking GitHub* no longer sits on top of its text:** it had no text of its own, so Qt centred its box over the label; the text now belongs to the check box.
- **About window**, like the one of the HYDRA-UMC, URTC and A.R.M.O.R. updaters: emblem, name, what it does, version, author, email, license and a button to open the project on GitHub, in the seven languages. It opens from the button next to the version at the bottom of the window.
- **Icon:** the window and the taskbar show the emblem of Electro Hobby 3D (`images/ELECTRO_HOBBY_3D_ICON.svg` and an `.ico` with seven sizes made from it), and the emblem also heads the window. The window is given its icon itself and the process its own identity on Windows, so it does not depend on the application-wide icon being picked up.

## [0.0.3] - A window, like the other updaters

- **A Qt Quick window** (same family as the HYDRA-UMC, URTC and A.R.M.O.R. updaters): one card per ecosystem that opens that ecosystem's own updater or asks it for its status, a "check all three" button, an offline switch, the workspace folder, a log of what the updaters answered, and the seven languages. It is still only a dispatcher: nothing in it discovers, installs or updates by itself.
- **No arguments opens the window** (a double click on `run.bat` / `run.sh`); with arguments it is the command line exactly as before. The window needs the optional `gui` extra (`pip install -e ".[gui]"`, done by `build`); without it a clear hint is printed.
- 2 new tests (12 in all).

## [0.0.2] - run.bat/run.sh errored out when double-clicked with no arguments

- **Real bug, reported by the user:** `action` is a required argparse subcommand, so running `run.bat`/`run.sh` with zero arguments - exactly what a double-click does - always failed immediately with a raw `the following arguments are required: action` error instead of doing anything useful. Both launchers now default to the tool's own first documented example, `status --ecosystem all` (a real, read-only check of all three ecosystems), when given no arguments; any real argument list, right or wrong, is still passed through unchanged, so a genuine CLI mistake still gets argparse's own real error. `main.py` itself is untouched - the default lives in the convenience launcher, not the CLI contract.

## [0.0.1] - First release: one updater for all three ecosystems

- **New project.** ELECTRO-HOBBY-3D-UPDATER is a thin dispatcher over JuanenRac's (Electro Hobby 3D) three real, independent ecosystem updaters - hydra-umc-updater, urtc-updater and armor-updater - each installed as a real dependency straight from its own GitHub repository. `--ecosystem hydra-umc|urtc|armor` picks which one actually runs; `status --ecosystem all` runs all three in sequence and reports which one(s) failed without stopping at the first.
- Deliberately holds no manifest-parsing, discovery or install/update logic of its own: every `status`/`install`/`update` call runs the chosen ecosystem's own `python -m <module> --cli ...` as a real, separate subprocess - the same isolation a person gets typing each command by hand.
- **Real bug found and fixed while first exercising this end to end:** every sub-updater's own `default_workspace_root()` resolves relative to its OWN installed package location, correct only when it runs from its own local sibling checkout. Installed as a regular dependency of this project instead (pulled straight from GitHub), that heuristic silently resolved to somewhere under this project's own `.venv` and found zero projects, no error. Fixed by always forwarding an explicit `--workspace` to every dispatched call, defaulting to this project's own parent directory. Verified for real afterward: `status --ecosystem all` correctly found all 55 HYDRA-UMC, 7 URTC and 15 A.R.M.O.R. repositories on a real checkout.
- 10 tests, all against a fake subprocess runner so the suite never actually needs the three real ecosystem updaters installed or a real network call.
