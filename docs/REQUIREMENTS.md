# ELECTRO-HOBBY-3D-UPDATER: requirements

This register is the single source of the state of each capability: `STATUS.md` and the README files cite it and never state a state that it does not. A state is one of `planned`, `prototype`, `implemented` and `validated`. `validated` means that a person has run the capability on a real machine and the evidence of the manifest says `bench` or `field`; nothing here is validated, because the runs that the maintainer made by hand on his own computer are not tied to a test that anybody can repeat, so no row is marked from memory.

The register has 67 requirements: 62 implemented, 1 prototype, 4 planned and 0 validated. By progress: 62 done, 1 partial, 0 pending and 4 blocked. High coverage is not proof of correctness, so each row says how it is checked: the test that names it, and what it shows.

## How to read the register

* **ID:** `EHUP-NNN`, never reused and never renumbered; a new capability takes the next number.
* **State:** `implemented` is code that is complete and tested on a computer, `prototype` is part of the capability, `planned` is not written.
* **Progress:** `done`, `partial`, `pending` (can be written without hardware) or `blocked` (waits for hardware or for another program of the suite).
* **Evidence:** `simulator` when the test runs against a fake process runner in place of the updaters, `host-test` when it checks a calculation, a reader or a screen-less piece, `none` when nothing is written yet.
* **Test:** the acceptance criterion: `file::name` is the test `name` of `tests/file.py`; a name with a slash, such as `tools/file::name`, is the path from the root without the extension. The test must exist. For a capability that is not written the cell says `planned:` and the name of the test that will show it; the day that test exists, the row must change.
* **Limits:** what is not done or not proven; a row that is `partial` or `blocked` always says it.

The check is `tests/test_requirements.py`: it reads this table, finds each test and fails when a state, a test or a count does not agree.

## Dispatching to the updaters

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-001 | The registry holds the ecosystems this tool has by itself. | implemented | done | host-test | `test_main::test_ecosystems_registry_has_exactly_the_ecosystems_of_this_tool` | - |
| EHUP-002 | `status` for one ecosystem runs the own module of that updater. | implemented | done | host-test | `test_main::test_status_for_one_ecosystem_runs_that_ecosystems_own_cli_module` | Against a fake runner; `status` has also run by hand on three ecosystems. |
| EHUP-003 | `--offline` is forwarded to the updater. | implemented | done | host-test | `test_main::test_status_offline_forwards_the_flag_to_the_sub_updater` | - |
| EHUP-004 | `status --ecosystem all` runs every ecosystem once and prints them in a fixed order. | implemented | done | host-test | `test_main::test_status_all_runs_every_ecosystem_once_and_prints_them_in_order` | - |
| EHUP-005 | The checks of `status --ecosystem all` run at the same time. | implemented | done | host-test | `test_main::test_status_all_really_runs_them_all_at_the_same_time` | - |
| EHUP-006 | One failed ecosystem does not stop the others and is reported. | implemented | done | host-test | `test_main::test_status_all_never_stops_at_the_first_failure_and_reports_it` | - |
| EHUP-007 | `install` needs exactly one ecosystem and one project name. | implemented | done | host-test | `test_main::test_install_requires_exactly_one_project_name_and_one_ecosystem` | - |
| EHUP-008 | `update` goes to the right ecosystem with the project name. | implemented | done | host-test | `test_main::test_update_dispatches_to_the_right_ecosystem_with_the_project_name` | Against a fake runner; `update` has not been run for real. |
| EHUP-009 | `install` and `update` refuse `--ecosystem all`. | implemented | done | host-test | `test_main::test_install_and_update_reject_ecosystem_all` | - |
| EHUP-010 | A failing updater passes its own exit code on. | implemented | done | host-test | `test_main::test_a_real_failing_sub_updater_call_propagates_its_own_exit_code` | - |
| EHUP-011 | A project name that looks like an option is refused and nothing runs. | implemented | done | host-test | `test_main::test_a_project_name_that_looks_like_an_option_is_refused_and_nothing_runs` | - |
| EHUP-012 | The names of real repositories are accepted. | implemented | done | host-test | `test_main::test_the_names_of_real_repositories_are_accepted` | - |
| EHUP-013 | The workspace is the parent folder of the tool when it is not given, and it is always forwarded. | implemented | done | host-test | `test_main::test_workspace_defaults_to_this_projects_own_parent_directory_when_not_given` | - |
| EHUP-014 | No build is forwarded to every ecosystem, and a preview only where the updater has one. | implemented | done | host-test | `test_pins::test_preview_is_forwarded_only_where_the_updater_has_it` | - |

## Time limits

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-015 | An updater that hangs is stopped with a clear message. | implemented | done | host-test | `test_main::test_a_sub_updater_that_hangs_is_stopped_with_a_clear_message` | - |
| EHUP-016 | A run that times out stops the processes it started too. | implemented | done | host-test | `test_tree_timeout_and_bump::test_a_run_that_times_out_stops_the_processes_it_started_too` | - |
| EHUP-017 | A timeout of zero means no limit. | implemented | done | host-test | `test_main::test_a_zero_timeout_means_no_limit` | - |

## Versions and pins

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-018 | `versions` reports the installed versions and flags an updater that is behind GitHub. | implemented | done | host-test | `test_main::test_versions_reports_installed_and_flags_an_updater_behind_github` | - |
| EHUP-019 | `versions --offline` never contacts GitHub. | implemented | done | host-test | `test_main::test_versions_offline_never_contacts_github` | - |
| EHUP-020 | A version with fewer numbers is padded with zeros, so 0.8.0 is not behind 0.8.0.0. | implemented | done | host-test | `test_versions_padding::test_an_installed_0_8_0_is_not_behind_a_latest_0_8_0_0` | - |
| EHUP-021 | The pins of this very project are all read with their version. | implemented | done | host-test | `test_pins::test_the_pins_of_this_very_project_are_all_read` | - |
| EHUP-022 | A pin is behind only when a higher tag exists, and the pins command exits 2 then. | implemented | done | host-test | `test_pins::test_the_pins_command_exits_2_when_one_is_behind_and_0_otherwise` | - |
| EHUP-023 | A pin by an abbreviated commit is said and fails the strict check. | implemented | done | host-test | `test_pins::test_check_pins_strict_fails_for_an_abbreviated_commit` | - |
| EHUP-024 | The CI script never fails without a network and fails on a late pin only when strict. | implemented | done | host-test | `test_pins::test_the_ci_script_fails_on_a_late_pin_only_with_strict` | - |

## Window and languages

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-025 | With no arguments the window opens and with arguments the command line is used. | implemented | done | host-test | `test_main::test_without_arguments_the_window_is_opened_and_with_arguments_the_cli_is_used` | - |
| EHUP-026 | Every text of the window exists in the eight languages. | implemented | done | host-test | `test_main::test_the_window_texts_exist_in_all_eight_languages` | - |
| EHUP-027 | The placeholders of a text are the same in every language. | implemented | done | host-test | `test_more::test_the_placeholders_are_the_same_in_every_language_of_a_key` | - |
| EHUP-028 | The Portuguese is the one of Portugal. | implemented | done | host-test | `test_more::test_the_portuguese_is_the_one_of_portugal_where_it_differs_from_the_brazilian_one` | - |
| EHUP-029 | The log of the window is changed only on the window thread. | prototype | partial | host-test | `test_main::test_the_window_log_is_changed_only_on_the_window_thread` | The window is tested for its texts and its thread rules; nobody has looked at it on a screen on every system. |
| EHUP-030 | The runtime version is the version of the package. | implemented | done | host-test | `test_main::test_the_runtime_version_matches_the_one_of_the_package` | - |

## Not written yet

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-031 | `update` is run for real against a real checkout and the project is updated. | planned | blocked | none | `planned:real_update::an_update_runs_for_real_against_a_real_checkout` | Needs a real checkout and a person who accepts the confirmation of the updater. |
| EHUP-032 | The hand-over to the EH3D updater is run through this tool against a real checkout. | planned | blocked | none | `planned:real_eh3d::the_eh3d_updater_is_run_through_the_dispatcher_on_a_real_checkout` | Needs a real checkout of the EH3D repositories. |
| EHUP-033 | The window is looked at on a screen on each system and matches its reference picture. | planned | blocked | none | `planned:window_screen::the_window_matches_the_reference_picture` | Needs a person at a screen on each system. |
| EHUP-034 | The updater of A.R.M.O.R. is updated from this tool without breaking its installation. | planned | blocked | none | `planned:self_update::the_armor_updater_updates_without_breaking` | Waits for that updater to update itself safely. |

## Without GitHub

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-035 | The local repositories are the source unless GitHub or a mirror is chosen. | implemented | done | host-test | `test_local::test_the_source_is_local_unless_github_or_a_mirror_is_chosen` | - |
| EHUP-036 | `install-updaters` installs an updater from its local repository at exactly the pinned commit. | implemented | done | simulator | `test_local::test_install_updaters_takes_the_local_repository_at_exactly_the_pinned_commit` | With a fake pip: the updaters have not been installed this way for real. |
| EHUP-037 | An installed updater newer than its pin is not replaced unless the downgrade is asked for. | implemented | done | host-test | `test_local::test_a_newer_installed_updater_is_kept_unless_the_downgrade_is_asked_for` | - |
| EHUP-038 | The validation refuses the address of a real machine in a tracked file. | implemented | done | host-test | `test_private_address::test_a_tracked_file_with_the_real_address_is_refused` | It knows one address. |

## Ecosystems without a release

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-039 | Add-on updaters found installed go before TOOLS and are offered by the command line. | implemented | done | host-test | `test_plugins::test_plugins_go_before_tools_and_are_offered_by_the_command_line` | Tried with made-up packages. |
| EHUP-040 | An add-on updater is run like the others, and one that says it has no published release is announced first. | implemented | done | simulator | `test_plugins::test_a_plugin_is_run_like_the_others_and_says_when_it_has_no_release` | Against a fake runner. |
| EHUP-041 | An installed updater of the family is found at run time without importing it. | implemented | done | host-test | `test_plugins::test_an_installed_updater_of_the_family_is_found_without_importing_it` | Tried with made-up packages. |
| EHUP-042 | The discovery of add-on updaters can be turned off. | implemented | done | host-test | `test_plugins::test_it_can_be_turned_off` | - |

## The TOOLS ecosystem

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-043 | A release of the monitor is used only when the signature of its `SHA256SUMS` and the SHA-256 of every file used are right. | implemented | done | simulator | `test_tools::test_a_file_that_does_not_match_installs_nothing` | Against made-up releases; no release has been installed through this tool for real. |
| EHUP-044 | A first install of the monitor unpacks the verified zip and refuses one with an unsafe path. | implemented | done | simulator | `test_tools::test_a_zip_with_an_unsafe_member_is_refused` | Against made-up releases. |
| EHUP-045 | An update of the monitor is done by its own published updater, which keeps its confirmation on the command line. | implemented | done | simulator | `test_tools::test_an_update_hands_the_verified_zip_to_the_published_updater` | With a fake process runner: the published updater has not been run through this tool. |
| EHUP-046 | An APK is kept only with the published SHA-256, and earlier versions are not removed. | implemented | done | simulator | `test_tools::test_install_update_and_already_latest` | Installing on a phone is done by hand. |
| EHUP-047 | A release that publishes nothing installable is said so and nothing is downloaded. | implemented | done | simulator | `test_tools::test_what_publishes_nothing_installable_is_said_and_nothing_is_downloaded` | - |
| EHUP-048 | Releases are never installed over a source checkout or a folder with other files. | implemented | done | simulator | `test_tools::test_a_source_checkout_is_never_installed_over` | - |
| EHUP-049 | A preview and an offline status change nothing and ask nothing they need not. | implemented | done | simulator | `test_tools::test_a_preview_and_an_offline_status_change_and_ask_nothing` | A preview reads the release list. |
| EHUP-050 | TOOLS releases are read from the local release folders or from GitHub as `update_source` says, with the same checks. | implemented | done | simulator | `test_tools::test_the_local_releases_are_installed_with_the_same_checks` | With made-up release folders; a local folder does not say whether a release is preliminary. |
| EHUP-051 | No updater, nor `pip`, takes a module from the current folder. | implemented | done | host-test | `test_current_folder::test_a_module_in_the_current_folder_is_not_run` | What `PYTHONPATH` names is trusted. |

## Signed APKs and the way back

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-052 | A signature of an APK release must be right, and a release without one is refused unless `require_apk_signature` is set to off. | implemented | done | simulator | `test_rollback::test_an_apk_release_is_used_only_with_the_signature_that_is_asked_for` | With keys and releases made by the tests. The requirement is on unless it is set to off. |
| EHUP-053 | A new monitor that does not start is not handed to its updater, and a first installation of it installs nothing. | implemented | done | simulator | `test_rollback::test_a_new_version_that_does_not_start_is_not_even_handed_to_the_updater` | The check loads the program and reads its version and help; it starts no server and does not read the configuration of the person. |
| EHUP-054 | An installation that does not start after its update gets the previous one back, without deleting data. | implemented | done | simulator | `test_rollback::test_an_installation_that_does_not_start_after_the_update_gets_the_previous_one_back` | A stand-in for the published updater. Folders of data kept outside the installation are not copied. Not tried on a real installation. |
| EHUP-055 | An update that is cut at any step is undone by the next run. | implemented | done | simulator | `test_rollback::test_a_cut_while_the_updater_works_is_undone_by_the_next_run` | Cuts are made by the test, not by a real power loss. |
| EHUP-056 | `install-updaters` puts the previous updater back when the new one does not start. | implemented | done | simulator | `test_rollback::test_an_updater_that_does_not_start_is_replaced_by_the_one_that_was_there` | With a fake pip. An updater installed without a recorded commit cannot be put back. |
| EHUP-057 | An APK of TOOLS is kept only when the certificate it declares is the one of the releases, unless the requirement is switched off. | implemented | done | simulator | `test_tools::test_an_apk_without_the_certificate_of_the_releases_is_not_kept` | Apps made by the test; the signature itself is checked by the phone. |
| EHUP-058 | `install` and `update` run nothing until the person answers yes or gives `--yes`. | implemented | done | host-test | `test_hardening::test_without_a_terminal_and_without_yes_nothing_is_run` | The updater that is run may ask again. |
| EHUP-059 | Ctrl+C ends the updater that was started and everything it started. | implemented | done | simulator | `test_hardening::test_ctrl_c_ends_the_updater_that_was_started` | The interruption is made by the test; not tried with a real console on each system. |
| EHUP-060 | `versions` and `pins` do not end with 0 when something could not be checked. | implemented | done | host-test | `test_hardening::test_versions_that_checked_nothing_does_not_end_well` | - |
| EHUP-061 | An APK is kept only when its own version is the one of the release. | implemented | done | simulator | `test_hardening::test_an_old_apk_published_with_a_new_number_is_not_kept` | Apps made by the test. |
| EHUP-062 | An update of the monitor is reported as done only when the requested version is installed. | implemented | done | simulator | `test_hardening::test_an_updater_that_ends_well_without_updating_is_not_reported_as_ready` | With a fake process runner. |
| EHUP-063 | Configuration and data written after a cut update go back with the previous version. | implemented | done | simulator | `test_hardening::test_data_written_after_a_cut_update_stays_with_the_person` | Only the `config` and `data` folders of the installation. |

## Extra updaters of the person

| ID | Requirement | State | Progress | Evidence | Test | Limits |
|---|---|---|---|---|---|---|
| EHUP-064 | The discovery of add-on updaters is off until it is asked for. | implemented | done | host-test | `test_plugins::test_it_is_off_until_asked_for` | - |
| EHUP-065 | There are no extra updaters until the person lists them, and each one is off until `enabled` is true. | implemented | done | host-test | `test_extras::test_an_entry_is_off_until_it_says_true` | Tried with made-up entries. |
| EHUP-066 | A wrong entry of the list of extra updaters is left out and said. | implemented | done | host-test | `test_extras::test_a_wrong_entry_is_left_out_and_said` | - |
| EHUP-067 | `install-updaters` installs a listed extra updater from its own source at its whole commit id. | implemented | done | simulator | `test_extras::test_install_updaters_takes_an_extra_from_its_own_folder_at_its_commit` | Dry run: no real extra updater has been installed this way. |
