# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Interface texts in the eight languages: i18n.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The words of the window, in English, Spanish, German, French, Italian, Japanese, Chinese and European Portuguese.

Every key has all eight; the tests fail when one is missing, so a new text can never ship in only some of the languages.
"""
from __future__ import annotations

LANGUAGES: tuple[tuple[str, str], ...] = (
    ("en", "English"), ("es", "Español"), ("de", "Deutsch"), ("fr", "Français"), ("it", "Italiano"), ("ja", "日本語"), ("zh", "中文"), ("pt", "Português"),
)

_ROWS: dict[str, tuple[str, str, str, str, str, str, str, str]] = {
    "title": ("Electro Hobby 3D Updater", "Actualizador de Electro Hobby 3D", "Electro Hobby 3D Updater", "Mise à jour Electro Hobby 3D", "Aggiornatore Electro Hobby 3D", "Electro Hobby 3D アップデーター", "Electro Hobby 3D 更新器", "Atualizador Electro Hobby 3D"),
    "subtitle": ("One window for the four ecosystems. Each one is checked, installed and updated by its own updater.", "Una ventana para los cuatro ecosistemas. Cada uno se comprueba, instala y actualiza con su propio actualizador.", "Ein Fenster für die vier Ökosysteme. Jedes wird von seinem eigenen Updater geprüft, installiert und aktualisiert.", "Une seule fenêtre pour les quatre écosystèmes. Chacun est vérifié, installé et mis à jour par son propre outil.", "Una finestra per i quattro ecosistemi. Ciascuno viene controllato, installato e aggiornato dal proprio aggiornatore.", "4つのエコシステムを1つの画面で。各エコシステムは専用のアップデーターが確認・インストール・更新します。", "一个窗口管理四个生态系统。各自由其专用更新器检查、安装和更新。", "Uma janela para os quatro ecossistemas. Cada um é verificado, instalado e atualizado pelo seu próprio atualizador."),
    "open": ("Open its updater", "Abrir su actualizador", "Updater öffnen", "Ouvrir son outil", "Apri il suo aggiornatore", "アップデーターを開く", "打开其更新器", "Abrir o seu atualizador"),
    "check": ("Check status", "Comprobar estado", "Status prüfen", "Vérifier l'état", "Controlla lo stato", "状態を確認", "检查状态", "Verificar estado"),
    "check_all": ("Check all four", "Comprobar los cuatro", "Alle vier prüfen", "Vérifier les quatre", "Controlla tutti e quattro", "4つすべて確認", "检查全部四个", "Verificar os quatro"),
    "offline": ("Without looking for new versions", "Sin buscar versiones nuevas", "Ohne Suche nach neuen Versionen", "Sans chercher de nouvelles versions", "Senza cercare nuove versioni", "新しいバージョンを確認しない", "不查找新版本", "Sem procurar versões novas"),
    "workspace": ("Workspace folder", "Carpeta de trabajo", "Arbeitsordner", "Dossier de travail", "Cartella di lavoro", "作業フォルダー", "工作文件夹", "Pasta de trabalho"),
    "browse": ("Choose…", "Elegir…", "Wählen…", "Choisir…", "Scegli…", "選択…", "选择…", "Escolher…"),
    "log": ("What the updaters answered", "Lo que han respondido los actualizadores", "Antworten der Updater", "Réponses des outils", "Risposte degli aggiornatori", "アップデーターの応答", "更新器的回复", "O que os atualizadores responderam"),
    "clear": ("Clear", "Limpiar", "Leeren", "Effacer", "Pulisci", "消去", "清除", "Limpar"),
    "running": ("Working…", "Trabajando…", "Arbeitet…", "En cours…", "In corso…", "処理中…", "处理中…", "A trabalhar…"),
    "done": ("Finished", "Terminado", "Fertig", "Terminé", "Terminato", "完了", "已完成", "Concluído"),
    "failed": ("Failed", "Ha fallado", "Fehlgeschlagen", "Échec", "Non riuscito", "失敗", "失败", "Falhou"),
    "missing": ("This updater is not installed in this Python. Run build once, then try again.", "Este actualizador no está instalado en este Python. Ejecuta build una vez y vuelve a probar.", "Dieser Updater ist in diesem Python nicht installiert. Führen Sie einmal build aus und versuchen Sie es erneut.", "Cet outil n'est pas installé dans ce Python. Lancez build une fois, puis réessayez.", "Questo aggiornatore non è installato in questo Python. Esegui build una volta e riprova.", "このアップデーターはこの Python にインストールされていません。一度 build を実行してから再試行してください。", "此更新器未安装在当前 Python 中。请先运行一次 build 再试。", "Este atualizador não está instalado neste Python. Execute build uma vez e tente novamente."),
    "language": ("Language", "Idioma", "Sprache", "Langue", "Lingua", "言語", "语言", "Idioma"),
    "about": ("A thin dispatcher: it holds no discovery or installation logic of its own.", "Un simple despachador: no tiene lógica propia de detección ni de instalación.", "Ein dünner Verteiler: keine eigene Erkennungs- oder Installationslogik.", "Un simple répartiteur : aucune logique propre de détection ou d'installation.", "Un semplice smistatore: nessuna logica propria di rilevamento o installazione.", "薄いディスパッチャーです。検出やインストールの独自ロジックは持ちません。", "仅作分发：自身不含检测或安装逻辑。", "Um despachante fino: não tem lógica própria de deteção nem de instalação."),
    "tag_hydra-umc": ("Robots, machines and their control", "Robots, máquinas y su control", "Roboter, Maschinen und ihre Steuerung", "Robots, machines et leur commande", "Robot, macchine e il loro controllo", "ロボット・機械とその制御", "机器人、机器及其控制", "Robôs, máquinas e o seu controlo"),
    "tag_urtc": ("Tools, firmware and the Smart Rack", "Herramientas, firmware y Smart Rack", "Werkzeuge, Firmware und Smart Rack", "Outils, firmware et Smart Rack", "Strumenti, firmware e Smart Rack", "ツール、ファームウェア、スマートラック", "工具、固件与智能机架", "Ferramentas, firmware e Smart Rack"),
    "tag_armor": ("Perimeter security, solar and electrical", "Seguridad perimetral, solar y eléctrica", "Perimeterschutz, Solar und Elektrik", "Sécurité périmétrique, solaire et électrique", "Sicurezza perimetrale, solare ed elettrica", "境界警備・太陽光・電気", "周界安防、太阳能与电气", "Segurança perimetral, solar e elétrica"),
    "tag_eh3d": ("Fabrication: CAM, CNC and machine control", "Fabricación: CAM, CNC y control de máquinas", "Fertigung: CAM, CNC und Maschinensteuerung", "Fabrication : FAO, CNC et commande de machines", "Fabbricazione: CAM, CNC e controllo delle macchine", "ファブリケーション：CAM、CNC、機械制御", "制造：CAM、CNC 与机器控制", "Fabrico: CAM, CNC e controlo de máquinas"),
    "menu_about": ("About", "Acerca de", "Info", "À propos", "Informazioni", "バージョン情報", "关于", "Acerca de"),
    "about_tagline": ("One window for the four ecosystems", "Una ventana para los cuatro ecosistemas", "Ein Fenster für die vier Ökosysteme", "Une fenêtre pour les quatre écosystèmes", "Una finestra per i quattro ecosistemi", "4つのエコシステムをひとつの画面で", "一个窗口管理四个生态系统", "Uma janela para os quatro ecossistemas"),
    "about_description": ("Opens the updater of HYDRA-UMC, URTC, A.R.M.O.R. or EH3D and asks each one for its status. It holds no discovery or installation logic of its own: each ecosystem keeps doing that with its own updater.", "Abre el actualizador de HYDRA-UMC, URTC, A.R.M.O.R. o EH3D y le pide su estado. No tiene lógica propia de detección ni de instalación: cada ecosistema sigue haciéndolo con su propio actualizador.", "Öffnet den Updater von HYDRA-UMC, URTC, A.R.M.O.R. oder EH3D und fragt dessen Status ab. Er enthält keine eigene Erkennungs- oder Installationslogik: Jedes Ökosystem erledigt das weiterhin mit seinem eigenen Updater.", "Ouvre l'outil de mise à jour de HYDRA-UMC, URTC, A.R.M.O.R. ou EH3D et lui demande son état. Il n'a aucune logique propre de détection ni d'installation : chaque écosystème continue de s'en charger avec son propre outil.", "Apre l'aggiornatore di HYDRA-UMC, URTC, A.R.M.O.R. o EH3D e ne chiede lo stato. Non ha una logica propria di rilevamento o installazione: ogni ecosistema continua a occuparsene con il proprio aggiornatore.", "HYDRA-UMC、URTC、A.R.M.O.R.、EH3D のアップデーターを開き、それぞれの状態を問い合わせます。検出やインストールの処理は持たず、各エコシステムが自身のアップデーターで行います。", "打开 HYDRA-UMC、URTC、A.R.M.O.R. 或 EH3D 的更新器并查询各自的状态。它本身不包含检测或安装逻辑：每个生态系统仍由自己的更新器负责。", "Abre o atualizador do HYDRA-UMC, do URTC, do A.R.M.O.R. ou do EH3D e pede-lhe o estado. Não tem lógica própria de deteção nem de instalação: cada ecossistema continua a fazê-lo com o seu próprio atualizador."),
    "about_version_label": ("Version", "Versión", "Version", "Version", "Versione", "バージョン", "版本", "Versão"),
    "about_author_label": ("Author", "Autor", "Autor", "Auteur", "Autore", "作者", "作者", "Autor"),
    "about_email_label": ("Email", "Correo", "E-Mail", "E-mail", "Email", "メール", "邮箱", "E-mail"),
    "about_license_label": ("License", "Licencia", "Lizenz", "Licence", "Licenza", "ライセンス", "许可证", "Licença"),
    "about_license": ("GNU General Public License v3.0 (GPL-3.0)", "Licencia Pública General de GNU v3.0 (GPL-3.0)", "GNU General Public License v3.0 (GPL-3.0)", "Licence publique générale GNU v3.0 (GPL-3.0)", "GNU General Public License v3.0 (GPL-3.0)", "GNU General Public License v3.0 (GPL-3.0)", "GNU 通用公共许可证 v3.0 (GPL-3.0)", "Licença Pública Geral GNU v3.0 (GPL-3.0)"),
    "open_github": ("Open on GitHub", "Abrir en GitHub", "Auf GitHub öffnen", "Ouvrir sur GitHub", "Apri su GitHub", "GitHub で開く", "在 GitHub 上打开", "Abrir no GitHub"),
    "close": ("Close", "Cerrar", "Schließen", "Fermer", "Chiudi", "閉じる", "关闭", "Fechar"),
}
MISSING_LANGUAGE = "en"


def keys() -> tuple[str, ...]:
    return tuple(_ROWS)


def text(language: str, key: str) -> str:
    """The text for a key in a language; English when the language is unknown, and the key itself when nothing matches."""
    row = _ROWS.get(key)
    if row is None:
        return key
    index = {code: position for position, (code, _name) in enumerate(LANGUAGES)}.get(language, 0)
    return row[index]
