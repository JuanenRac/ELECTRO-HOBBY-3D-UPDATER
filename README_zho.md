<!-- =============================================================================
ELECTRO-HOBBY-3D-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/ELECTRO_HOBBY_3D_BANNER.svg" alt="ELECTRO-HOBBY-3D-UPDATER banner" width="100%">
</p>

# <img src="images/brand/png/icon-64.png" alt="" width="40" height="40" align="absmiddle"> ELECTRO-HOBBY-3D-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | 🇨🇳 <b>中文</b> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 面向 Electro Hobby 3D 各个生态系统的一个命令行和一个窗口：选择一个系统，通过该系统已有的更新器下载并更新其软件包

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Stack-Python%203.10%2B-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/Languages-8-00E5FF.svg" alt="Languages">
  <img src="https://img.shields.io/badge/Version-0.2.5-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-4CAF50.svg" alt="Maturity">
</p>

---

**诚实性核对 - 今天真正能运行的内容：** 这是一个薄的分派器，不是生态系统发现的第五种实现：它没有自己的清单解析、安装或更新逻辑。其中四个生态系统各有自己的更新器，通过每个仓库的 `<生态系统>.project.json` 清单找到其项目；本工具把这四个作为固定版本的依赖安装，并把你选择的那个作为独立进程运行（`status` 可同时运行全部）。分派及其构造的命令已测试（用模拟的进程运行器，291 个测试通过）。`status --ecosystem all` 已对其中三个生态系统的真实检出实际运行过，`install` 也在干净环境中运行过一次（一个项目由 A.R.M.O.R. 更新器克隆、构建、测试并转正）；维护者已用本工具更新过真实的程序，但未记录是哪些；对 EH3D 更新器的交接是根据该更新器自己的测试加入的，尚未通过本工具在真实检出上运行过。TOOLS 是例外：它没有更新器包，因此由本工具的一个模块在检查每个发布版本所公布的内容后，安装其仓库的最新发布版本；这部分用虚构的发布版本做过测试，还没有用它真正安装或更新过任何 TOOLS 程序。

---

> **安全（safety）与信息安全现状：** 它通过所运行的更新器来替换你机器上的文件，所以只做每个更新器各自所做的事，一次一个项目，并在本工具要求的确认之后进行（脚本使用 `--yes`；没有终端时，不带它就什么都不运行）。它不会自行运行任何东西，从不“跨生态系统更新全部”，也不控制任何机器。每个更新器都固定到经过审阅的提交，而不是移动的分支；修订需要带什么才能安装由各更新器自己决定，四个固定的更新器默认只安装已签名的修订或已签名的发布版本。对于 TOOLS，由本工具自己从 GitHub 发布版本下载到专用文件夹，绝不覆盖源代码检出，并且只有公布的 SHA-256（监视器还包括 Ed25519 签名）一致时才使用文件。

## 📋 速览

| | |
|---|---|
| 版本 | `0.2.5` |
| 成熟度 | 可用 |
| 技术栈 | Python 3.10+ / hydra-umc-updater / urtc-updater / eh3d-updater / armor-updater |
| 目标 | 使用者的电脑 |
| 真实硬件 | 不适用：这里的内容不在硬件上运行 |

**跳转：** [概述](#-概述) · [架构](#-架构) · [安全与防护](#-安全与防护) · [接口](#-接口) · [配置](#-配置) · [快速开始](#-快速开始) · [测试](#-测试) · [故障排除](#-故障排除) · [仓库结构](#-仓库结构) · [相关项目](#-相关项目)

## 🚦 项目状态

每一行是本仓库的一个部分，灯号表示它今天做到了哪一步。内容依据仓库能够展示的证据（测试、构建、运行），而不是计划。

🟢 已完成并验证 · 🟡 可用，有已知限制 · 🟠 部分完成或尚未验证 · 🔴 未完成或不可用

| 领域 | 状态 | 在这里的含义 |
|---|---|---|
| 软件 | 🟡 | 一个薄的分派器：它没有自己的发现、安装或更新逻辑，把 `--ecosystem hydra-umc\|urtc\|armor\|eh3d` 交给每个生态系统的更新器，这些更新器作为固定版本的依赖被安装。TOOLS 是例外：由本工具的一个模块安装其仓库的发布版本。 |
| 测试 | 🟢 | 291 个测试通过（`pytest`），使用模拟的进程运行器；未安装 PySide6 时另有 6 个被跳过，在非 Windows 系统上还会再跳过 2 个。 |
| 真实使用 | 🟠 | `status` 已对其中三个生态系统的真实检出运行过，`install` 在干净环境中运行过一次；维护者已用本工具更新过真实的程序，但未记录是哪些。还没有用本工具安装过任何 TOOLS 发布版本。 |
| 窗口 | 🟡 | 窗口（每个生态系统一张卡片、一个日志、八种语言）会打开每个生态系统自己的更新器；其文本和线程规则已测试，其余只靠手工检查。TOOLS 没有自己的窗口：其卡片在确认后安装或更新程序。 |
| 集成 | 🟠 | 对 EH3D 更新器的交接是根据该更新器自己的测试加入的，尚未通过本分派器在真实检出上运行过。 |
| 安全 | 🟡 | 每个子更新器都固定到经过审阅的提交，而不是移动的分支；每次运行都是带时间限制的独立进程；四个固定的更新器默认只安装已签名的内容，也未经独立审查。TOOLS 的发布版本仅在 SHA-256 一致时使用，监视器还需有效签名；APK 发布版本默认必须带签名（`require_apk_signature`）。 |
| 真实硬件 | 🟡 | 维护者在自己的电脑上，对其真实仓库运行它。 |
| 文档 | 🟢 | 八种语言的 README，每次更改都会与清单和变更日志对照。 |

## 🎯 概述

* **一个工具，五个生态系统：** [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)、[URTC](https://github.com/JuanenRac/URTC-UPDATER)、[A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-UPDATER) 和 [EH3D](https://github.com/JuanenRac/EH3D-UPDATER) 各有自己的更新器，并在各自的仓库中测试。本项目不重新实现其中任何一个：它把四个都作为依赖安装，并把 `--ecosystem hydra-umc|urtc|armor|eh3d` 分派给对应的那一个。
* **发现仍由各个更新器负责：** 每个生态系统通过每个仓库的清单（`hydra-umc.project.json`、`urtc.project.json`、`armor.project.json`、`eh3d.project.json`）找到自己的项目，所以新仓库只要有清单就会出现在它的生态系统中，这个工具里没有任何项目列表。本工具自己的清单 `electro-hobby-3d.project.json` 按设计不属于任何一个生态系统。
* **固定且经过审阅的依赖：** `pyproject.toml` 把每个更新器固定到经过审阅的提交，而不是移动的 `main`。`versions` 显示每个更新器已安装的版本，并标出落后于 GitHub 的。
* **每次都是独立进程：** 每次调用都把 `python -m <该生态系统的模块> --cli ...` 作为独立解释器运行；多个都可能调用 `sys.exit()` 的 argparse 程序若放在同一进程中会互相破坏。每个进程启动时模块搜索路径中都不含当前文件夹（`-P`；Python 3.10 上以等效方式处理），从命令行运行时还以您的主文件夹为工作目录，因此放在工作区中的模块不会代替更新程序运行。
* **检测到已安装的更新器：** 本 Python 中安装的同一维护者的其他 `<名称>-updater` 包，会在运行时获得自己的卡片和 `--ecosystem` 值，并像其他更新器一样运行。除非明确要求，否则此功能关闭：`ELECTRO_HOBBY_3D_UPDATER_PLUGINS=1` 或设置文件中的 `"plugins": true` 可将其开启。仅在测试中用虚构的包试过。
* **自定义的附加更新器：** 在 `~/.electro_hobby_3d_updater_extras.json` 中列出之前没有任何附加项（`ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` 可指定另一个文件）：`{"extras": [{"name": "example-updater", "enabled": false, "source": "D:/repositories/EXAMPLE-UPDATER", "commit": "<40>", "version": "1.0.0"}]}`。`enabled` 不为 `true` 的条目处于关闭状态。提供 `source`（包含其仓库的文件夹或 `https://` 地址）、`commit`（完整的提交 ID）和 `version` 时，`install-updaters` 会安装它；否则请自行安装。`display_name`、`tags`、`accent` 和 `stripes` 决定其卡片外观。该列表会以您的权限安装代码，请只列入您信任的内容。仅在测试中用虚构的更新器试过。
* **TOOLS 从发布版本安装：**`status`、`install` 和 `update` 涵盖 GitHub Actions 监视器、其 Android 应用和 Wear OS 应用。监视器的发布版本经过检查（先验 `SHA256SUMS` 的签名，再验 SHA-256），并由其自身公布的更新器更新，改动前会先询问；APK 经检查后保存，需手动安装到手机；没有可安装内容的发布版本（目前是 Wear OS 版）会如实显示。程序安装在 `~/ElectroHobby3D/tools`。
* **无法启动的新版本不会保留：** 发布版本中的监视器在改动任何内容之前先从 zip 中启动检查（版本和帮助，使用自己的空文件夹，不启动服务器），其更新器运行之后再检查一次；如果无法启动，或更新中途中断（断电、关闭窗口），会立即或在下次运行时恢复原来的安装。安装内容会先复制到 `.previous/`，失败的版本移到 `.failed/`：不删除你的任何东西。`install-updaters` 对四个更新器做同样的处理，重新安装原来的提交。APK 不在本机运行，因此没有启动检查：旧的 APK 会保留。**APK 签名：** 发布版本中的 `SHA256SUMS.ed25519.sig` 始终会校验；没有签名的发布版本不安装任何内容。`require_apk_signature` 默认开启；关闭后，这样的发布版本在给出警告后被接受。只用虚构的发布版本试过，未在真实设备上试验。
* **保留的内容可以恢复：** `restore-backup --ecosystem tools <项目>`（`--list`、`--backup 名称`）把某个 TOOLS 程序恢复到以前的版本，并保留现有版本；`clean-backups --ecosystem tools`（`--keep N`、`--dry-run`）删除较旧的副本。复制或解压监视器之前会检查可用空间，所做的操作记录在程序文件夹的 `actions.log` 中（不含路径，大小有限），向 GitHub 请求的发布版本列表会保留几分钟，之后只询问是否有变化；每小时限额用尽时会说明何时再试。
* **`status --ecosystem all`：** 同时运行五个生态系统的状态检查，按固定顺序完整打印每份报告，并说明哪些失败了，而不是在第一个失败处停下。
* **`install` 和 `update` 始终需要一个生态系统和一个项目名称：** 没有“跨所有生态系统更新全部”，与每个更新器的立场相同。
* **窗口：** 不带参数时，Qt Quick 窗口为每个生态系统显示一张卡片和一个日志，打开每个生态系统自己的更新器并询问其状态，支持八种语言。TOOLS 没有自己的窗口：其卡片在确认后安装或更新程序。

### 📦 无需 GitHub（默认）

本工具使用本机某个文件夹或网络共享中的仓库：`versions` 和 `pins` 读取它们，不会向 GitHub 发出任何请求。

* **`install-updaters`** 从本地仓库安装四个更新器中的每一个，且严格使用 `pyproject.toml` 固定的提交（提交标识即代表其内容，因此就是经过审查的代码）。不下载其他依赖；比固定版本新的更新器保持不动，除非使用 `--allow-downgrade`。
* **EH3D** 项目由 EH3D-UPDATER（0.1.3 及以上）从已签名的发布版本安装到它自己的文件夹，因此只有在你指定时才把 `--workspace` 传给它。
* 另外三个生态系统的更新器有各自的来源；本工具只负责运行它们。以上功能尚未实际运行过，仅由测试覆盖。
* **TOOLS** 的发布版本同样遵循 `update_source`：`local` 时从 `<local_root>/<repository>/dist/release-X.Y.Z/`（或 `<local_root>/<repository>/release-X.Y.Z/`）读取，`github` 时从 GitHub 读取，校验方式相同；本地文件夹不记录某个版本是否为预发布版。`status --offline` 不做任何查询。本地文件夹不存在或其中没有任何发布版本文件夹时，视为失败并说明查找位置（而不是“没有已发布版本”）；没有不带后缀的文件夹时，也会读取 `release-X.Y.Z-github` 文件夹。

设置位于 `~/.electro_hobby_3d_updater_settings.json`：`update_source`（默认 `local`，或 `github`）和 `local_root`（默认为包含本仓库的文件夹）；`ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE` 和 `ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT` 优先。用 `source_base_url` 设置的镜像继续使用。

```bash
pip install -e . --no-deps
electro-hobby-3d-updater install-updaters --dry-run
electro-hobby-3d-updater install-updaters
electro-hobby-3d-updater versions
electro-hobby-3d-updater status --ecosystem eh3d
```

## 🧩 在 Electro Hobby 3D 中的角色

ELECTRO-HOBBY-3D-UPDATER 是 Electro Hobby 3D 更新器家族的第五个成员，位于各生态系统之上：它包装另外四个而不是取代其中任何一个。对于同时使用多个生态系统的人来说，这是能看到全部并选择要更新哪个的唯一地方。

## 🏛️ 架构

<p align="center">
  <img src="images/architecture.svg" alt="ELECTRO-HOBBY-3D-UPDATER 的架构：谁在使用、包含什么、依赖什么" width="100%">
</p>

本仓库各部分如何协作：谁在使用它、它包含什么、它依赖什么。图片由 `docs/architecture.json` 绘制，并与代码核对。

## 🔒 安全与防护

| 威胁 | 防御 |
|---|---|
| 某个更新器移动或被入侵的 `main` 传到本工具 | 每个更新器在 `pyproject.toml` 中固定到经过审阅的提交，而不是分支；要换到更新的版本，先审阅，再在这里修改固定 |
| 一个更新器干扰另一个 | 每次调用都把更新器作为独立的解释器进程运行（`python -m <模块> --cli ...`），绝不导入到本进程中，因此谁也无法改变另一个的参数、状态或退出 |
| 卡住的更新器（git 在等凭据、网络断了） | 每次运行都有时间限制：`status` 900 秒，`install` 和 `update` 7200 秒，可用 `--timeout-seconds` 修改（0 表示不限） |
| 不想要的批量更改 | `install` 和 `update` 恰好接受一个生态系统和一个项目名称，并拒绝 `--ecosystem all`；本工具在运行更新器之前先询问（`--yes` 跳过），没有终端时不带 `--yes` 就什么都不运行 |
| 看错文件夹 | 工作区总是被明确转发（默认为本工具的上级文件夹），否则已安装的更新器会去本工具的虚拟环境下查找，并悄悄地什么也找不到 |
| 来源不明的提交 | 交给每个更新器处理：四个固定的更新器默认只安装已签名的修订或已签名的发布版本 |
| 一个生态系统的失败掩盖其他的 | `status --ecosystem all` 运行全部，打印每份报告，并指出失败的那些 |
| 被篡改或不一致的 TOOLS 发布版本 | 监视器要求 `SHA256SUMS` 具有与此处固定密钥匹配的有效 Ed25519 签名且 SHA-256 一致；APK 要求 SHA-256 一致；签名必须正确，只有关闭 `require_apk_signature` 时才可以没有签名；否则不安装任何内容 |

**没有防御的内容：** 本工具以你的权限执行每个更新器所做的一切，包括你所安装项目的构建脚本；A.R.M.O.R. 的更新器在更新自身时仍会破坏自己的安装，所以请手动更新 ARMOR-UPDATER；该工具也未经独立审查。请私下报告漏洞（见 [SECURITY.md](SECURITY.md)）。APK 的可信度取决于连同校验和一起发布它的版本。

## 🔌 接口

| 接口 | 内容 | 位置 |
|---|---|---|
| 命令行 | `electro-hobby-3d-updater`，含 `status`、`install`、`update` 和 `versions`；`--version`；EH3D 另有 `check`, `restore-backup`, `clean-backups`, `signature` 和 `source`（配合 `--ecosystem eh3d`；有可更新内容时 `check` 以 10 退出）；`install` 和 `update` 会先询问（`--yes` 跳过询问）；退出码 0、1（某次运行失败或超时、回答为否，或 `versions`/`pins` 有内容无法检查）、2（`versions`/`pins`：有内容落后）、64（用法错误，或需要确认但没有终端）和 130（Ctrl+C） | `main.py`对于 `tools`，`install` 和 `update` 使用仓库名称；`--preview` 不做任何改动。 |
| 窗口 | 不带参数时打开 Qt Quick 窗口（每个生态系统一张卡片和一个日志）；需要可选的 `PySide6` 附加项 | `qt_gui.py`、`qml/Main.qml`TOOLS 没有自己的窗口：其卡片在确认后安装或更新程序。 |
| 通往每个更新器 | 独立进程：`python -m <hydra_umc_updater.main、urtc_updater.main、armor_updater.main 或 eh3d_updater.main> --cli <动作> [项目] --workspace <文件夹>` | `ecosystems.py`TOOLS：`python -m electro_hobby_3d_updater.tools_ecosystem`。 |
| GitHub | `versions` 读取每个更新器仓库在 `main` 上的 `pyproject.toml` 来比较版本；仅此而已 | `main.py` 对于 TOOLS，在 `github` 时读取每个仓库的发布版本并下载其文件。 |

## ⚙️ 配置

不需要配置；命令行选项就是全部配置，其余都属于各个更新器。

| 选项 | 默认值 | 范围 | 作用 |
|---|---|---|---|
| `--ecosystem` | 无 | `hydra-umc`、`urtc`、`armor`、`eh3d` 或 `tools`，或某个检测到已安装的更新器的名称；`all` 仅用于 `status` | 由哪个更新器来工作 |
| `--workspace` | 本工具的上级文件夹 | 一个文件夹 | 每个更新器扫描的工作区（总是被转发） |
| 设置文件中的 `tools_folder` / `ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER` / `--workspace` | `~/ElectroHobby3D/tools` | 文件夹 | TOOLS 程序的安装位置 |
| 设置文件中的 `require_apk_signature` / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE` | 开启 | 开或关；只有明确的否定（0、false、no、off）才关闭 | 没有 `SHA256SUMS` 签名的 APK 发布版本不安装任何内容 |
| 设置文件中的 `require_apk_certificate` / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE` | 开启 | 开启或关闭；只有明确的否定值（0、false、no、off）才能关闭 | 未声明发布证书的 APK 不会安装任何内容（签名本身由手机校验） |
| 设置文件中的 `apk_certificate_sha256` / `ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256` | 发布版本的证书 | 一个 SHA-256 指纹 | 要求的另一个证书，用于将来更换密钥时 |
| 设置文件中的 `start_timeout_seconds` | 60 | 秒，大于 0 且小于 3600 | 新监视器回应启动检查的时间上限 |
| `--offline`（`status`、`versions`） | 关 | 开或关 | 跳过 GitHub 检查 |
| 设置文件中的 `plugins` / `ELECTRO_HOBBY_3D_UPDATER_PLUGINS` | 关 | 开或关；仅变量中明确的是（1、true、yes、on）或文件中的 `true` 才开启 | 是否加入检测到已安装的其他更新器 |
| `~/.electro_hobby_3d_updater_extras.json` / `ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` | 无文件：没有附加项 | 含 `extras` 列表的 JSON 文件；`enabled` 不为 `true` 的条目关闭 | 您自定义的附加更新器 |
| `~/.electro_hobby_3d_updater_settings.json` 中的 `source_base_url` / `ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE` | 本地仓库 | 一个 `https://` 地址或本机的一个文件夹 | `versions` 读取各更新器 `pyproject.toml` 的位置（`<base>/<仓库>/main/pyproject.toml` 或 `<文件夹>/<仓库>/pyproject.toml`），用于镜像；其他值不会被使用。固定的依赖由 git 获取，因此 `git config url.<镜像>.insteadOf https://github.com/` 也会把它们转向镜像，而固定的提交仍须一致 |
| `--timeout-seconds` | `status` 为 900，`install` 和 `update` 为 7200 | 秒数；0 或更小表示不限 | 停止没有完成的更新器 |
| 固定版本（pin） | `pyproject.toml` 中的四个提交 | 每个更新器经过审阅的提交 | 安装哪份更新器代码；只有审阅过更新的版本后才会更改 |

本版本的固定为 HYDRA-UMC-UPDATER 0.6.4、URTC-UPDATER 0.4.1、ARMOR-UPDATER 0.3.1 和 EH3D-UPDATER 0.1.8。

## 🚀 快速开始

需要 Python 3.10 或更高版本；窗口还需要 PySide6。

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

不带参数的 `run.bat` / `run.sh` 会打开窗口。`install` 和 `update` 需要一个生态系统和一个项目名称，写法与该生态系统的清单所声明的一致。

## 🧪 测试

测试共 291 个通过（`pytest tests`），另有 6 个在未安装 PySide6 时被跳过，在非 Windows 系统上还会再跳过 2 个。它们使用模拟的进程运行器，不联网也不启动真实子进程，覆盖：注册表按顺序包含五个生态系统，检测到已安装的更新器会在不导入它的情况下加入（仅在要求时；您列表中的附加项开启后同样加入），声明尚无正式发布版本的更新器在运行前会给出提示；`status` 运行正确的模块并转发 `--offline`；`status --ecosystem all` 把每个生态系统各运行一次、同时运行、按顺序打印并且不会在第一个失败处停止；`install` 和 `update` 需要一个生态系统和一个项目并拒绝 `all`；失败的更新器会传递它自己的退出码；工作区默认是上级文件夹；`versions` 报告已安装的版本、标出落后的更新器，并且在 `--offline` 时从不联系 GitHub；卡住的更新器会被停止并给出明确消息，超时为 0 表示不限；以及窗口文本在八种语言中都存在。CI 运行 `python tools/ci_validate.py`（清单、版本、变更日志和 README 一致性），然后运行 `python tools/build_test.py`，它会编译每个源文件并运行测试。CI 还会在软件包承诺支持的最旧和最新的 Python 3.10 和 3.13 上运行测试，`tools/` 中的一个测试检查代码仍可被最旧版本的语法读取。TOOLS 的测试使用虚构的发布版本，涵盖签名与校验和检查、危险的 zip、安装、更新、预览以及拒绝覆盖源代码检出。

## 🏗️ 构建与发布

版本号位于 `pyproject.toml`、`electro-hobby-3d.project.json` 和包中，每个版本在 [CHANGELOG.md](CHANGELOG.md) 中都有条目。`build.sh` / `build.bat` 创建虚拟环境，连同四个固定版本的更新器安装本工具并做编译检查；`build-test.sh` / `build-test.bat` 做同样的事然后运行测试；`test.sh` / `test.bat` 只运行测试，都在实时面板中进行，且都不会更改版本。版本发布在 GitHub 上；该工具从本仓库安装，不在 PyPI 上。

## 🩺 故障排除

| 现象 | 处理办法 |
|---|---|
| 某个生态系统报告没有项目 | 更新器会在工作区中查找带有它清单的相邻文件夹；请用 `--workspace` 指定存放这些仓库的文件夹。 |
| `versions` 说某个更新器落后（退出码 2） | 固定版本是有意为之：审阅该更新器较新的提交，把它写入 `pyproject.toml`，提升本工具的版本并重新安装。 |
| 窗口打不开 | 需要 PySide6：`pip install -e ".[gui]"`；没有它命令行也能工作。 |
| 某个更新器运行时间太长 | 它在到达限制后被停止（`status` 900 秒，`install` 和 `update` 7200 秒）；`install` 或 `update` 可能只完成了一半，请先运行 `status`；用 `--timeout-seconds` 调高，或用 0 表示不限。 |
| ARMOR-UPDATER 在自我更新后损坏 | 它的可编辑安装指向其暂存文件夹：请手动更新 ARMOR-UPDATER，并再次运行 `build.bat` / `build.sh`。 |

## 📂 仓库结构

<p align="center">
  <img src="images/repository-structure.svg" alt="ELECTRO-HOBBY-3D-UPDATER 的仓库结构" width="100%">
</p>

<details>
<summary>目录树的文本版</summary>

```text
ELECTRO-HOBBY-3D-UPDATER/
├── src/electro_hobby_3d_updater/
│   ├── ecosystems.py                            唯一命名各生态系统的地方
│   ├── plugins.py                               检测到已安装的其他更新器
│   ├── extras.py                                用户自行列出的附加更新器
│   ├── main.py                                  命令行、分派和版本
│   ├── children.py                              更新器的文本如何写出和读取
│   ├── local.py                                 无需 GitHub：本地来源与 install-updaters
│   ├── tools_ecosystem.py                       TOOLS：校验、安装和更新其发布版本
│   ├── rollback.py                              新版本的启动检查与回退
│   ├── qt_gui.py qml/                           Qt Quick 窗口及其 QML
│   ├── i18n.py                                  八种语言的窗口文字
│   └── assets/                                  程序图标
├── tests/                                       针对模拟进程运行器的分派
├── docs/                                        架构图和结构图的数据
├── tools/                                       CI、构建、README 检查和绘图
├── images/                                      横幅图以及架构和仓库结构图片
├── .github/                                     CI 与发布工作流、Issue 和 PR 模板
├── build.sh build.bat                           在实时面板中创建虚拟环境、可编辑安装并检查
├── build-test.sh build-test.bat                 同样的步骤，然后运行真实的测试
├── run.sh run.bat                               启动窗口，带参数则为命令行
├── bump*.py                                     提升版本的脚本
├── electro-hobby-3d.project.json                清单：版本、角色和成熟度
├── pyproject.toml                               包及四个固定版本的更新器
├── CHANGELOG.md                                 每个版本的变更
├── AGENTS.md                                    修改本仓库的人需要遵守的规则
├── SECURITY.md SUPPORT.md                       如何报告漏洞及在哪里提问
└── CONTRIBUTING.md CODE_OF_CONDUCT.md LICENSE   参与贡献、行为准则和许可证
```

</details>

## 🗺️ 路线图与已知限制

**目前已知的限制**

* 维护者已用本工具更新过真实的程序，但未记录是哪些；`install` 只记录了一次；`status` 已对三个生态系统的真实检出运行过。
* 还没有用本工具真正安装或更新过任何 TOOLS 程序，本次改动的窗口也只在无屏幕环境中加载过。
* 对 EH3D-UPDATER 的交接尚未通过本工具在真实检出上运行过。
* 按设计没有“跨所有生态系统更新全部”。
* 提交是否必须签名由各个更新器决定，而 A.R.M.O.R. 的更新器在更新自身时会破坏自己的安装。
* 该工具未经独立审查，也不在 PyPI 上。

**下一步**

* 通过本工具在真实检出上运行 EH3D 项目的 `status`、`install` 和 `update`。
* 随着四个更新器发布新版本，把固定版本移到经过审阅的较新提交。
* 在某个生态系统上真实运行一次 `update`，并记录出现的问题。

## 🌍 语言

README 和文本提供英语、西班牙语、法语、意大利语、德语、汉语、日语和欧洲葡萄牙语版本。

## 🔗 相关项目

本工具是 JuanenRac（Electro Hobby 3D）更新器家族的第五个成员；它包装另外四个，而不是取代其中任何一个：

* [HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)：检测、安装和更新 HYDRA-UMC 仓库
* [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER)：检测、安装和更新 URTC 仓库
* [ARMOR-UPDATER](https://github.com/JuanenRac/ARMOR-UPDATER)：检测、安装和更新 A.R.M.O.R. 仓库
* [EH3D-UPDATER](https://github.com/JuanenRac/EH3D-UPDATER)：检测、安装和更新 EH3D 仓库
* [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)、[URTC](https://github.com/JuanenRac/URTC)、[A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-COMMON) 、[EH3D](https://github.com/JuanenRac/EH3D-DOCS)：拥有自己更新器的四个生态系统

## 📚 文档

* [变更日志](CHANGELOG.md)：每个版本、改了什么、发现了什么。
* [范围](docs/SCOPE.md)： 程序的用途、不做什么，以及永远不由它决定的事。
* [需求](docs/REQUIREMENTS.md)： 功能登记表、每项的状态以及证明它的测试。
* [状态](docs/STATUS.md)： 已有的、缺少的和仍未决定的。
* [威胁模型](docs/THREAT_MODEL.md)： 程序保护什么、不信任什么以及仍未解决的问题。
* [暂不包含](docs/NOT_YET.md)： 本版本暂不包含的好想法。
* [修改仓库的规则](AGENTS.md)： 修改本仓库的人需要遵守的规则。
* [贡献指南](CONTRIBUTING.md)、[安全政策](SECURITY.md)和[支持](SUPPORT.md)。
* 各生态系统自己的更新器的文档在它们各自的仓库中（见相关项目）。

## 🤝 参与贡献与社区

* 提交 pull request 之前请运行 `python -m pytest tests -q` 和 `python tools/ci_validate.py`，两者都必须通过。参见 [CONTRIBUTING.md](CONTRIBUTING.md) 和[行为准则](CODE_OF_CONDUCT.md)。
* README 有八种语言：修改文字时要同步修改全部八个文件，两张图片由 `tools/make_architecture.py` 和 `tools/make_structure.py` 根据 `docs/architecture.json` 和 `docs/structure.json` 绘制。
* 本工具必须保持为分派器：发现、安装或更新的逻辑属于该生态系统的更新器，而不属于这里；新增一个生态系统只需修改 `ecosystems.py` 中的一行。
* 请私下报告漏洞：[SECURITY.md](SECURITY.md)。问题、想法和报告：electrohobby3d@gmail.com（[SUPPORT.md](SUPPORT.md)）。

## 👤 作者

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 许可证

软件：GPL-3.0-or-later。见 [LICENSE](LICENSE)。套件的硬件设计使用 CERN OHL-S。
