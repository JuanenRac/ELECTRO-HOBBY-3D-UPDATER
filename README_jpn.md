<!-- =============================================================================
ELECTRO-HOBBY-3D-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/ELECTRO_HOBBY_3D_BANNER.svg" alt="ELECTRO-HOBBY-3D-UPDATER banner" width="100%">
</p>

# <img src="images/brand/png/icon-64.png" alt="" width="40" height="40" align="absmiddle"> ELECTRO-HOBBY-3D-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 中文</a> | 🇯🇵 <b>日本語</b> | <a href="README_por.md">🇵🇹 Português</a></p>

### Electro Hobby 3D の各エコシステムに対する 1 つのコマンドラインと 1 つのウィンドウ：システムを選び、そのシステムがすでに持つ更新ツールでパッケージをダウンロード・更新します

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Stack-Python%203.10%2B-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/Languages-8-00E5FF.svg" alt="Languages">
  <img src="https://img.shields.io/badge/Version-0.2.5-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-4CAF50.svg" alt="Maturity">
</p>

---

**正直さの確認 - 今日実際に動くもの：** これは薄いディスパッチャーで、エコシステム検出の 5 つ目の実装ではありません。マニフェストの解析、インストール、更新の独自ロジックは持ちません。うち 4 つのエコシステムにはそれぞれ専用の更新ツールがあり、各リポジトリの `<エコシステム>.project.json` マニフェストでプロジェクトを見つけます。このツールは 4 つを固定された依存関係としてインストールし、選んだものを別プロセスとして実行します（`status` はすべてを同時に）。ディスパッチと組み立てるコマンドはテスト済みです（偽のプロセス ランナーで 291 件が通ります）。`status --ecosystem all` は 3 つのエコシステムの実際のチェックアウトに対して実際に実行し、`install` はクリーンな環境から 1 回実行しました（A.R.M.O.R. の更新ツールが 1 つのプロジェクトをクローン、ビルド、テストして反映）。保守者は本ツールで実際のプログラムを更新していますが、どれかは記録していません。EH3D 更新ツールへの引き渡しはその更新ツール自身のテストから追加したもので、このツール経由で実際のチェックアウトに対して実行したことはありません。TOOLS は例外です。専用のアップデーター パッケージがないため、このツールのモジュールが、各リリースの公開内容を確認したうえでリポジトリの最新リリースをインストールします。架空のリリースでテスト済みですが、TOOLS のプログラムを実際にインストールまたは更新したことはまだありません。

---

> **安全性とセキュリティの現状：** 実行する更新ツールを通して自分のマシン上のファイルを置き換えるため、各ツールが行うこと以上のことはせず、1 度に 1 つのプロジェクトを、本ツールが求める確認のあとに処理します（スクリプトでは `--yes`。端末がない場合、これがなければ何も実行しません）。勝手には何も実行せず、「エコシステム全体をまとめて更新」することも決してなく、機械は制御しません。各更新ツールは動くブランチではなくレビュー済みのコミットに固定されています。リビジョンに何が必要かは各更新ツールの規則で、固定された 4 つは既定で署名済みのリビジョンまたは署名済みのリリースだけをインストールします。TOOLS では本ツール自身が GitHub のリリースから専用フォルダーにダウンロードし、ソースのチェックアウトには上書きせず、公開された SHA-256（モニターは Ed25519 署名も）が一致するファイルだけを使います。

## 📋 ひと目で

| | |
|---|---|
| バージョン | `0.2.5` |
| 成熟度 | 機能する |
| 技術 | Python 3.10+ / hydra-umc-updater / urtc-updater / eh3d-updater / armor-updater |
| 対象 | 利用者の PC |
| 実機での確認 | 対象外：ここにあるものはハードウェア上では動きません |

**移動：** [概要](#-概要) · [アーキテクチャ](#-アーキテクチャ) · [セキュリティと安全](#-セキュリティと安全) · [インターフェース](#-インターフェース) · [設定](#-設定) · [クイックスタート](#-クイックスタート) · [テスト](#-テスト) · [トラブルシューティング](#-トラブルシューティング) · [リポジトリの構成](#-リポジトリの構成) · [関連プロジェクト](#-関連プロジェクト)

## 🚦 プロジェクトの状況

各行はこのリポジトリの一部分で、信号は今日どこまで進んでいるかを示します。計画ではなく、リポジトリが示せるもの（テスト、ビルド、実行）に基づいて書かれています。

🟢 完了・検証済み · 🟡 動作する（既知の制限あり） · 🟠 一部のみ、または未検証 · 🔴 未実装または動作しない

| 領域 | 状態 | ここでの意味 |
|---|---|---|
| ソフトウェア | 🟡 | 薄いディスパッチャーです。独自の検出・インストール・更新ロジックを持たず、`--ecosystem hydra-umc\|urtc\|armor\|eh3d` を各エコシステムの更新ツールへ引き渡します。更新ツールは固定された依存関係としてインストールされます。TOOLS は例外で、本ツールのモジュールがリポジトリのリリースをインストールします。 |
| テスト | 🟢 | 偽のプロセス ランナーに対して 291 件のテストが通ります（`pytest`）。PySide6 が未インストールの場合は、もう 6 件がスキップされ、Windows 以外ではさらに 2 件がスキップされます。 |
| 実使用 | 🟠 | `status` は 3 つのエコシステムの実際のチェックアウトに対して、`install` はクリーンな環境から 1 回実行しました。保守者は本ツールで実際のプログラムを更新していますが、どれかは記録していません。TOOLS のリリースを本ツールでインストールしたことはまだありません。 |
| ウィンドウ | 🟡 | ウィンドウ（エコシステムごとのカード、ログ、8 言語）は各エコシステム自身の更新ツールを開きます。文言とスレッドの規則はテスト済みで、残りは手作業の確認のみです。TOOLS には専用ウィンドウがなく、カードから確認のうえプログラムをインストールまたは更新します。 |
| 連携 | 🟠 | EH3D 更新ツールへの引き渡しはその更新ツール自身のテストから追加したもので、このディスパッチャー経由で実際のチェックアウトに対して実行したことはありません。 |
| セキュリティ | 🟡 | 各サブ更新ツールは動くブランチではなくレビュー済みのコミットに固定され、実行はそれぞれ時間制限付きの別プロセスです。固定された 4 つの更新ツールは既定で署名されたものだけをインストールし、独立したレビューは受けていません。TOOLS のリリースは SHA-256 が一致する場合だけ使い、モニターは有効な署名も必要です。APK のリリースの署名は既定で必須です（`require_apk_signature`）。 |
| 実機 | 🟡 | メンテナーが自分の PC 上で、実際のリポジトリに対して使っています。 |
| ドキュメント | 🟢 | 8 言語の README。変更のたびにマニフェストと変更履歴と照合します。 |

## 🎯 概要

* **1 つのツール、5 つのエコシステム：** [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)、[URTC](https://github.com/JuanenRac/URTC-UPDATER)、[A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-UPDATER)、[EH3D](https://github.com/JuanenRac/EH3D-UPDATER) にはそれぞれのリポジトリでテストされた専用の更新ツールがあります。このプロジェクトはそれらを再実装せず、4 つを依存関係としてインストールし、`--ecosystem hydra-umc|urtc|armor|eh3d` を該当するものへ引き渡します。
* **検出は各更新ツールの役目：** 各エコシステムは、各リポジトリのマニフェスト（`hydra-umc.project.json`、`urtc.project.json`、`armor.project.json`、`eh3d.project.json`）でプロジェクトを見つけます。新しいリポジトリはマニフェストを持つだけで自分のエコシステムに現れ、このツールにプロジェクトの一覧はありません。このツール自身のマニフェスト `electro-hobby-3d.project.json` は、設計上どのエコシステムにも属しません。
* **固定されレビュー済みの依存関係：** `pyproject.toml` は各更新ツールをレビュー済みのコミットに固定し、動く `main` には固定しません。`versions` は各更新ツールのインストール済みバージョンを示し、GitHub より古いものに印を付けます。
* **毎回別プロセス：** 各呼び出しは `python -m <そのエコシステムのモジュール> --cli ...` を独立したインタープリターとして実行します。それぞれ `sys.exit()` を呼びうる 複数の argparse プログラムを 1 つのプロセスに組み合わせると互いに干渉します。いずれもモジュール検索パスに現在のフォルダーを含めずに起動し（`-P`、Python 3.10 では同等の処理を独自に行います）、コマンドラインからはホームフォルダーで実行するため、ワークスペースに置かれたモジュールがアップデーターの代わりに実行されることはありません。
* **インストール済みとして見つかる更新ツール：** この Python にインストールされた、同じ保守者の別の `<名前>-updater` パッケージは、実行時に専用のカードと `--ecosystem` の値を持ち、他と同じように実行されます。これは指定しない限り無効です。`ELECTRO_HOBBY_3D_UPDATER_PLUGINS=1` または設定ファイルの `"plugins": true` で有効にします。テスト内の架空のパッケージでのみ試しています。
* **自分で追加する更新ツール：** `~/.electro_hobby_3d_updater_extras.json` に書くまでは何もありません（`ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` で別のファイルを指定できます）：`{"extras": [{"name": "example-updater", "enabled": false, "source": "D:/repositories/EXAMPLE-UPDATER", "commit": "<40>", "version": "1.0.0"}]}`。`enabled` が `true` でない項目は無効です。`source`（そのリポジトリを含むフォルダー、または `https://` アドレス）、`commit`（完全なコミット ID）、`version` があれば `install-updaters` がインストールし、なければ自分でインストールします。`display_name`、`tags`、`accent`、`stripes` はカードの表示を決めます。この一覧はあなたの権限でコードをインストールするため、信頼できるものだけを書いてください。テスト内の架空の更新ツールでのみ試しています。
* **TOOLS はリリースからインストールします：** `status`、`install`、`update` は GitHub Actions モニターと、その Android アプリ、Wear OS アプリを対象にします。モニターのリリースは確認され（`SHA256SUMS` の署名、次に SHA-256）、公開されている専用アップデーターが更新します（変更前に確認を求めます）。APK は確認して保存するだけで、電話へのインストールは手動です。インストールできるものを公開していないリリース（現在は Wear OS 版）はそのように表示します。プログラムは `~/ElectroHobby3D/tools` に入ります。
* **起動しない新しいバージョンは残しません：** リリースのモニターは、何かに触れる前に zip から起動して確認し（バージョンとヘルプ、専用の空フォルダー、サーバーは起動しません）、専用アップデーターの実行後にもう一度確認します。起動しない場合や更新が途中で切れた場合（停電、ウィンドウを閉じた）は、その場または次回の実行で元の状態に戻します。インストールは先に `.previous/` にコピーし、失敗したバージョンは `.failed/` に移します。あなたのものは何も削除しません。`install-updaters` も 6 つの更新ツールについて同様で、以前のコミットを入れ直します。APK はこのコンピューターでは実行しないので起動確認はなく、以前の APK は残ります。**APK の署名：** リリースの `SHA256SUMS.ed25519.sig` は常に確認し、署名のないリリースは何もインストールしません。`require_apk_signature` は既定でオンです。オフにすると、そのようなリリースは警告付きで受け入れます。架空のリリースでのみ試しており、実機では未確認です。
* **保存した内容は元に戻せます：** `restore-backup --ecosystem tools <プロジェクト>`（`--list`、`--backup 名前`）は TOOLS のプログラムの以前のバージョンを戻し、現在のものも保存します。`clean-backups --ecosystem tools`（`--keep N`、`--dry-run`）は古いコピーを削除します。モニターをコピーまたは展開する前に空き容量を確認し、行った操作はプログラムのフォルダーの `actions.log` に記録します（パスは含めず、サイズに上限があります）。GitHub に問い合わせたリリース一覧は数分間保持し、その後は変更の有無だけを確認します。1 時間あたりの上限に達した場合は、再試行できる時刻を示します。
* **`status --ecosystem all`：** 5 つのエコシステムの状態確認を同時に実行し、各レポートを固定の順序で全文表示し、最初で止まらずにどれが失敗したかを報告します。
* **`install` と `update` は常に 1 つのエコシステムと 1 つのプロジェクト名が必要：** 「全エコシステムをまとめて更新」はなく、各更新ツールと同じ方針です。
* **ウィンドウ：** 引数なしで起動すると、Qt Quick ウィンドウがエコシステムごとのカードとログを表示し、各エコシステム自身の更新ツールを開いて状態を尋ねます（8 言語）。TOOLS には専用ウィンドウがなく、カードから確認のうえプログラムをインストールまたは更新します。

### 📦 GitHub なし（既定）

このツールは、このコンピューターのフォルダーまたはネットワーク共有にあるリポジトリを使います。`versions` と `pins` はそれらを読み、GitHub には問い合わせません。

* **`install-updaters`** は 4 つのアップデーターをそれぞれローカルのリポジトリから、`pyproject.toml` が固定するコミットそのものでインストールします（コミット ID は内容を指すので、レビュー済みのコードです）。他の依存関係は取得せず、固定より新しいアップデーターは `--allow-downgrade` がなければそのままです。
* **EH3D** のプロジェクトは EH3D-UPDATER（0.1.3 以降）が署名済みリリースから専用フォルダーにインストールするため、`--workspace` は指定した場合のみ渡します。
* 他の 3 つのエコシステムのアップデーターはそれぞれ独自の取得元を持ち、このツールは実行するだけです。いずれもまだ実運用しておらず、テストで確認した段階です。
* **TOOLS** のリリースも `update_source` に従います。`local` では `<local_root>/<repository>/dist/release-X.Y.Z/`（または `<local_root>/<repository>/release-X.Y.Z/`）から、`github` では GitHub から読み、同じ方法で検証します。ローカルのフォルダーには、リリースが暫定版かどうかの情報はありません。`status --offline` は何も問い合わせません。ローカルのフォルダーがない場合や、リリースのフォルダーが一つもない場合は「公開リリースなし」ではなく失敗となり、探した場所が示されます。接尾辞のないフォルダーがないときは `release-X.Y.Z-github` フォルダーも読みます。

設定は `~/.electro_hobby_3d_updater_settings.json` にあります：`update_source`（既定は `local`、または `github`）と `local_root`（既定はこのフォルダーの親）。`ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE` と `ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT` が優先します。`source_base_url` で設定したミラーは引き続き使われます。

```bash
pip install -e . --no-deps
electro-hobby-3d-updater install-updaters --dry-run
electro-hobby-3d-updater install-updaters
electro-hobby-3d-updater versions
electro-hobby-3d-updater status --ecosystem eh3d
```

## 🧩 Electro Hobby 3D での役割

ELECTRO-HOBBY-3D-UPDATER は Electro Hobby 3D の更新ツール ファミリーの 5 つ目で、各エコシステムの上に位置します。他の 4 つを置き換えるのではなく包み込みます。複数のエコシステムを扱う人が、すべてを見て更新するものを選べる唯一の場所です。

## 🏛️ アーキテクチャ

<p align="center">
  <img src="images/architecture.svg" alt="ELECTRO-HOBBY-3D-UPDATER のアーキテクチャ：誰が使い、何を持ち、何に依存するか" width="100%">
</p>

このリポジトリの各部分の関係：誰が使い、何を持ち、何に依存するか。図は `docs/architecture.json` から描かれ、コードと照合されます。

## 🔒 セキュリティと安全

| 脅威 | 防御 |
|---|---|
| 更新ツールの動く、または侵害された `main` がこのツールに届く | 各更新ツールは `pyproject.toml` でブランチではなくレビュー済みのコミットに固定されます。新しいものへ移るには、先にレビューしてからここの固定を変更します |
| ある更新ツールが別の更新ツールを壊す | 各呼び出しは更新ツールを独立したインタープリター プロセス（`python -m <モジュール> --cli ...`）として実行し、このプロセスには決してインポートしないため、他の引数・状態・終了を変えられません |
| 固まる更新ツール（git の資格情報待ち、通信断） | すべての実行に時間制限があります。`status` は 900 秒、`install` と `update` は 7200 秒で、`--timeout-seconds` で変更できます（0 は無制限） |
| 望まない一括変更 | `install` と `update` は 1 つのエコシステムと 1 つのプロジェクト名だけを受け取り、`--ecosystem all` を拒否します。本ツールが更新ツールを実行する前に確認し（`--yes` で省略）、端末がなければ `--yes` なしでは何も実行しません |
| 違うフォルダーを見てしまう | ワークスペースは常に明示的に転送されます（既定はこのツールの親フォルダー）。そうしないとインストールされた更新ツールがこのツールの仮想環境の下を探し、黙って何も見つけられなくなるためです |
| 出所不明のコミット | 各更新ツールに任されます。固定された 4 つは既定で署名済みのリビジョンまたは署名済みのリリースだけをインストールします |
| 1 つのエコシステムの失敗が他を隠す | `status --ecosystem all` はすべてを実行し、すべてのレポートを表示し、失敗したものの名前を挙げます |
| 改ざんされた、または一致しない TOOLS のリリース | モニターは、ここで固定した鍵に対する `SHA256SUMS` の有効な Ed25519 署名と一致する SHA-256 が必要です。APK は一致する SHA-256 が必要で、署名も正しくなければなりません。署名がなくてもよいのは `require_apk_signature` をオフにした場合だけです。そうでなければ何もインストールしません |

**防御していないこと：** このツールは、各更新ツールが行うことを、あなたの権限で、インストールするプロジェクトのビルド スクリプトを含めて実行します。A.R.M.O.R. の更新ツールは自分自身を更新するとき、まだ自分のインストールを壊すので、ARMOR-UPDATER は手作業で更新してください。ツールは独立したレビューを受けていません。脆弱性は非公開で報告してください（[SECURITY.md](SECURITY.md) 参照）。APK の信頼性は、それをチェックサムとともに公開するリリース以上にはなりません。

## 🔌 インターフェース

| インターフェース | 内容 | 場所 |
|---|---|---|
| コマンドライン | `electro-hobby-3d-updater`：`status`、`install`、`update`、`versions`、`--version`。EH3D には `check`, `restore-backup`, `clean-backups`, `signature`、`source` もあります（`--ecosystem eh3d`。更新できるものがあると `check` は 10 で終了）。`install` と `update` は先に確認します（`--yes` で省略）。終了コードは 0、1（実行の失敗または時間切れ、回答が「いいえ」、`versions`/`pins` が確認できないものがある）、2（`versions`/`pins`：古いものがある）、64（使い方の誤り、または確認が必要なのに端末がない）、130（Ctrl+C） | `main.py``tools` では `install` と `update` にリポジトリ名を指定します。`--preview` は何も変更しません。 |
| ウィンドウ | 引数なしで Qt Quick ウィンドウ（エコシステムごとのカードとログ）を開きます。任意の `PySide6` エクストラが必要です | `qt_gui.py`、`qml/Main.qml`TOOLS には専用ウィンドウがなく、カードから確認のうえプログラムをインストールまたは更新します。 |
| 各更新ツールへ | 別プロセス：`python -m <hydra_umc_updater.main、urtc_updater.main、armor_updater.main、eh3d_updater.main のいずれか> --cli <アクション> [プロジェクト] --workspace <フォルダー>` | `ecosystems.py`TOOLS の場合：`python -m electro_hobby_3d_updater.tools_ecosystem`。 |
| GitHub | `versions` が、各更新ツールのリポジトリの `main` の `pyproject.toml` を読んでバージョンを比較します。それ以外はありません | `main.py` TOOLS では、`github` の場合に各リポジトリのリリースを読み、そのファイルをダウンロードします。 |

## ⚙️ 設定

設定は不要です。コマンドラインのオプションが設定のすべてで、それ以外は各更新ツールのものです。

| オプション | 既定値 | 範囲 | 内容 |
|---|---|---|---|
| `--ecosystem` | なし | `hydra-umc`、`urtc`、`armor`、`eh3d`、`tools`、またはインストール済みとして見つかった更新ツールの名前。`all` は `status` のみ | どの更新ツールが作業するか |
| `--workspace` | このツールの親フォルダー | フォルダー | 各更新ツールが走査するワークスペース（常に転送されます） |
| 設定ファイルの `tools_folder` / `ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER` / `--workspace` | `~/ElectroHobby3D/tools` | フォルダー | TOOLS のプログラムのインストール先 |
| 設定ファイルの `require_apk_signature` / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE` | オン | オンまたはオフ。明確な否定（0、false、no、off）だけがオフ | `SHA256SUMS` の署名がない APK リリースは何もインストールしない |
| 設定ファイルの `require_apk_certificate` / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE` | オン | オンまたはオフ。明確な否定（0、false、no、off）だけがオフ | リリースの証明書を宣言しない APK は何もインストールしない（署名そのものは端末が検証します） |
| 設定ファイルの `apk_certificate_sha256` / `ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256` | リリースの証明書 | SHA-256 指紋 | 要求する別の証明書。鍵が変わる日のためのもの |
| 設定ファイルの `start_timeout_seconds` | 60 | 秒（0 より大きく 3600 未満） | 新しいモニターが起動確認に応答するまでの上限 |
| `--offline`（`status`、`versions`） | オフ | オンまたはオフ | GitHub の確認を省略 |
| 設定ファイルの `plugins` / `ELECTRO_HOBBY_3D_UPDATER_PLUGINS` | 無効 | 有効または無効。変数の明確な肯定（1、true、yes、on）か、ファイルの `true` のみが有効にします | インストール済みとして見つかった他の更新ツールを追加するか |
| `~/.electro_hobby_3d_updater_extras.json` / `ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` | ファイルなし：追加なし | `extras` の一覧を持つ JSON ファイル。`enabled` が `true` でない項目は無効 | 自分で追加する更新ツール |
| `~/.electro_hobby_3d_updater_settings.json` の `source_base_url` / `ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE` | ローカルのリポジトリ | `https://` のアドレスまたはこのコンピューターのフォルダー | `versions` が各アップデーターの `pyproject.toml` を読む場所（`<base>/<リポジトリ>/main/pyproject.toml` または `<フォルダー>/<リポジトリ>/pyproject.toml`）。ミラー向けで、それ以外の値は使われません。固定された依存関係は git が取得するため、`git config url.<ミラー>.insteadOf https://github.com/` でそれらもミラーに向けられ、固定されたコミットは引き続き一致する必要があります |
| `--timeout-seconds` | `status` は 900、`install` と `update` は 7200 | 秒数。0 以下は無制限 | 終わらない更新ツールを止める |
| 固定（ピン） | `pyproject.toml` の 4 つのコミット | 各更新ツールのレビュー済みコミット | インストールされる更新ツールのコード。新しいものをレビューしてからのみ変更 |

このリリースの固定は、HYDRA-UMC-UPDATER 0.6.4、URTC-UPDATER 0.4.1、ARMOR-UPDATER 0.3.1、EH3D-UPDATER 0.1.8 です。

## 🚀 クイックスタート

Python 3.10 以降が必要です。ウィンドウには PySide6 も必要です。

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

引数なしの `run.bat` / `run.sh` はウィンドウを開きます。`install` と `update` には、そのエコシステムのマニフェストが宣言する綴りのとおり、エコシステム 1 つとプロジェクト名 1 つが必要です。

## 🧪 テスト

テストは 291 件が通ります（`pytest tests`）。PySide6 が未インストールの場合にスキップされるテストがもう 6 件あり、Windows 以外ではさらに 2 件がスキップされます。偽のプロセス ランナーに対して、ネットワークも実際のサブプロセスも使わずに動き、次を網羅します：レジストリが 5 つのエコシステムを順に持つこと、インストール済みとして見つかった更新ツールがインポートされずに追加され（指定した場合のみ。自分の一覧の項目も有効にすると同様に追加され）、公開リリースがないと自己申告するものは実行前にそう表示されること、`status` が正しいモジュールを実行して `--offline` を転送すること、`status --ecosystem all` が各エコシステムを 1 回ずつ同時に実行して順に表示し最初の失敗で止まらないこと、`install` と `update` が 1 つのエコシステムと 1 つのプロジェクトを必要とし `all` を拒否すること、失敗した更新ツールの終了コードを引き継ぐこと、ワークスペースの既定が親フォルダーであること、`versions` がインストール済みバージョンを報告し古い更新ツールに印を付け `--offline` では GitHub に接続しないこと、固まった更新ツールが明確なメッセージで止められ時間制限 0 が無制限を意味すること、ウィンドウの文言が 8 言語すべてにあること。CI は `python tools/ci_validate.py`（マニフェスト、バージョン、変更履歴、README の整合）に続いて、すべてのソースをコンパイルしてテストを実行する `python tools/build_test.py` を実行します。CI はパッケージが約束する最も古い Python 3.10 と最も新しい 3.13 でもテストを実行し、`tools/` のテストが、コードが最も古い版の文法で今も読めることを確認します。TOOLS のテストは架空のリリースを使い、署名とチェックサムの確認、危険な zip、インストール、更新、プレビュー、ソースのチェックアウトへのインストール拒否を対象にします。

## 🏗️ ビルドとリリース

バージョンは `pyproject.toml`、`electro-hobby-3d.project.json`、パッケージにあり、各バージョンには [CHANGELOG.md](CHANGELOG.md) の項目があります。`build.sh` / `build.bat` は仮想環境を作り、固定された 4 つの更新ツールとともにこのツールをインストールしてコンパイル検査します。`build-test.sh` / `build-test.bat` は同じことをしてからテストを実行し、`test.sh` / `test.bat` はテストだけを実行します。いずれもライブ パネルで動き、バージョンは変えません。リリースは GitHub で公開されます。ツールはこのリポジトリからインストールし、PyPI にはありません。

## 🩺 トラブルシューティング

| 症状 | 対処 |
|---|---|
| あるエコシステムがプロジェクトなしと報告する | 更新ツールは、自分のマニフェストを持つ隣のフォルダーをワークスペースから探します。リポジトリを置いたフォルダーを `--workspace` で指定してください。 |
| `versions` が更新ツールの遅れを示す（終了コード 2） | 固定は意図したものです。その更新ツールの新しいコミットをレビューして `pyproject.toml` に入れ、このツールのバージョンを上げて再インストールしてください。 |
| ウィンドウが開かない | PySide6 が必要です：`pip install -e ".[gui]"`。コマンドラインはなくても動きます。 |
| 更新ツールが長く動きすぎた | 制限（`status` は 900 秒、`install` と `update` は 7200 秒）で止められました。`install` や `update` は途中で終わっている可能性があるので、まず `status` を実行してください。`--timeout-seconds` で延ばすか、0 で無制限にしてください。 |
| ARMOR-UPDATER が自己更新のあとに壊れる | 編集可能インストールがステージング フォルダーを指しています。ARMOR-UPDATER を手作業で更新し、`build.bat` / `build.sh` をもう一度実行してください。 |

## 📂 リポジトリの構成

<p align="center">
  <img src="images/repository-structure.svg" alt="ELECTRO-HOBBY-3D-UPDATER のリポジトリ構成" width="100%">
</p>

<details>
<summary>ツリーのテキスト版</summary>

```text
ELECTRO-HOBBY-3D-UPDATER/
├── src/electro_hobby_3d_updater/
│   ├── ecosystems.py                            エコシステムの名前を定める唯一の場所
│   ├── plugins.py                               インストール済みとして見つかる他の更新ツール
│   ├── extras.py                                利用者が一覧に書く追加の更新ツール
│   ├── main.py                                  コマンドライン、ディスパッチ、バージョン
│   ├── children.py                              各アップデーターの出力の書き方と読み方
│   ├── local.py                                 GitHub なし：ローカル取得元と install-updaters
│   ├── tools_ecosystem.py                       TOOLS：リリースの検証、インストール、更新
│   ├── rollback.py                              新バージョンの起動確認と元に戻す処理
│   ├── qt_gui.py qml/                           Qt Quick ウィンドウとその QML
│   ├── i18n.py                                  8 言語のウィンドウの文言
│   └── assets/                                  プログラムのアイコン
├── tests/                                       偽のプロセス ランナーに対するディスパッチ
├── docs/                                        アーキテクチャ図と構成図のデータ
├── tools/                                       CI・ビルド・README のチェックと図
├── images/                                      バナーとアーキテクチャ・リポジトリ構成の図
├── .github/                                     CI とリリースのワークフロー、Issue と PR のテンプレート
├── build.sh build.bat                           仮想環境、編集可能インストール、検査をライブ パネルで
├── build-test.sh build-test.bat                 同じことをして、続けて実際のテスト スイート
├── run.sh run.bat                               ウィンドウを起動（引数があればコマンドライン）
├── bump*.py                                     バージョンを上げるスクリプト
├── electro-hobby-3d.project.json                マニフェスト：バージョン、役割、成熟度
├── pyproject.toml                               パッケージと固定された 4 つの更新ツール
├── CHANGELOG.md                                 各バージョンの変更点
├── AGENTS.md                                    リポジトリを変更する人のための規則
├── SECURITY.md SUPPORT.md                       脆弱性の報告方法と問い合わせ先
└── CONTRIBUTING.md CODE_OF_CONDUCT.md LICENSE   貢献方法、行動規範、ライセンス
```

</details>

## 🗺️ ロードマップと既知の制限

**現時点で分かっている制限**

* 保守者は本ツールで実際のプログラムを更新していますが、どれかは記録していません。`install` の記録は 1 回です。`status` は 3 つのエコシステムの実際のチェックアウトに対して実行しました。
* TOOLS のプログラムを本ツールで実際にインストールまたは更新したことはまだなく、今回の変更のウィンドウは画面なしで読み込んだだけです。
* EH3D-UPDATER への引き渡しは、このツール経由で実際のチェックアウトに対して実行していません。
* 設計上、「全エコシステムをまとめて更新」はありません。
* コミットの署名を必須にするかどうかは各更新ツールに任されており、A.R.M.O.R. の更新ツールは自己更新のときに自分のインストールを壊します。
* ツールは独立したレビューを受けておらず、PyPI にもありません。

**次のステップ**

* EH3D のプロジェクトの `status`、`install`、`update` を、このツール経由で実際のチェックアウトに対して実行する。
* 4 つの更新ツールが新しいリリースを出すたびに、固定をレビュー済みの新しいコミットへ移す。
* いずれかのエコシステムで `update` を実際に実行し、見つかったことを記録する。

## 🌍 言語

README とテキストは、英語、スペイン語、フランス語、イタリア語、ドイツ語、中国語、日本語、ヨーロッパポルトガル語で提供されています。

## 🔗 関連プロジェクト

このツールは JuanenRac（Electro Hobby 3D）の更新ツール ファミリーの 5 つ目で、他の 4 つを置き換えるのではなく包み込みます。

* [HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)：HYDRA-UMC のリポジトリを検出・インストール・更新
* [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER)：URTC のリポジトリを検出・インストール・更新
* [ARMOR-UPDATER](https://github.com/JuanenRac/ARMOR-UPDATER)：A.R.M.O.R. のリポジトリを検出・インストール・更新
* [EH3D-UPDATER](https://github.com/JuanenRac/EH3D-UPDATER)：EH3D のリポジトリを検出・インストール・更新
* [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)、[URTC](https://github.com/JuanenRac/URTC)、[A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-COMMON)、[EH3D](https://github.com/JuanenRac/EH3D-DOCS)：専用の更新ツールを持つ 4 つのエコシステム

## 📚 ドキュメント

* [変更履歴](CHANGELOG.md)：各バージョン、変更点、見つかったこと。
* [スコープ](docs/SCOPE.md)： このプログラムの目的、行わないこと、決して判断しないこと。
* [要件](docs/REQUIREMENTS.md)： 機能の一覧、それぞれの状態、それを示すテスト。
* [状況](docs/STATUS.md)： 存在するもの、足りないもの、まだ未決のこと。
* [脅威モデル](docs/THREAT_MODEL.md)： プログラムが守るもの、信頼しないもの、未解決の点。
* [まだ対象外](docs/NOT_YET.md)： このバージョンに含めなかった良いアイデア。
* [リポジトリ変更の規則](AGENTS.md)： リポジトリを変更する人のための規則。
* [コントリビュート](CONTRIBUTING.md)、[セキュリティ ポリシー](SECURITY.md)、[サポート](SUPPORT.md)。
* 各エコシステム自身の更新ツールのドキュメントは、それぞれのリポジトリにあります（関連プロジェクトを参照）。

## 🤝 コントリビュートとコミュニティ

* プルリクエストの前に `python -m pytest tests -q` と `python tools/ci_validate.py` を実行し、どちらも通してください。[CONTRIBUTING.md](CONTRIBUTING.md) と[行動規範](CODE_OF_CONDUCT.md)を参照してください。
* README は 8 言語あります。文章を変更するときは 8 つのファイルすべてを変更し、2 つの図は `docs/architecture.json` と `docs/structure.json` から `tools/make_architecture.py` と `tools/make_structure.py` で描画します。
* このツールはディスパッチャーであり続けなければなりません。検出・インストール・更新のロジックはエコシステムの更新ツールに置き、ここには置きません。新しいエコシステムの追加は `ecosystems.py` の 1 行の変更です。
* 脆弱性は非公開で報告してください：[SECURITY.md](SECURITY.md)。質問、アイデア、報告：electrohobby3d@gmail.com（[SUPPORT.md](SUPPORT.md)）。

## 👤 作者

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 ライセンス

ソフトウェア：GPL-3.0-or-later。[LICENSE](LICENSE) を参照。スイートのハードウェア設計には CERN OHL-S を使います。
