import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QFileDialog,
    QGridLayout,
    QHeaderView,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QToolBox,
    QVBoxLayout,
    QWidget,
)


class GUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.concept_screening_static_rows = [
            "Sum +'s",
            "Sum 0's",
            "Sum -'s",
            "Net Score",
            "Rank",
            "Continue?",
        ]
        self.nav_buttons = []
        self.konsept_state = None
        self.kriter_state = None
        self.concept_screening_table = None
        self.concept_screening_eval_combos = {}
        self.concept_screening_continue_combos = {}
        self.concept_screening_current_kriterler = []
        self.concept_screening_current_konseptler = []
        self.concept_scoring_static_rows = ["Total Score", "Rank", "Continue?"]
        self.concept_scoring_table = None
        self.concept_scoring_continue_combos = {}
        self.concept_scoring_current_kriterler = []
        self.concept_scoring_current_konseptler = []
        self.concept_scoring_sync_in_progress = False
        self.ahp_tables_layout = None
        self.ahp_table_refs = {}
        self.ahp_table_sync_in_progress = False
        self.topsis_table = None
        self.topsis_info_label = None
        self.topsis_weights_table = None
        self.topsis_weight_sync_in_progress = False
        self.topsis_table_sync_in_progress = False
        self.topsis_current_kriterler = []
        self.topsis_current_konseptler = []
        self.topsis_criterion_type_combos = {}
        self.topsis_scores_table = None
        self.topsis_ideals_table = None
        self.criteria_weights_table = None
        self.overall_scores_table = None
        self.consistency_table = None
        self.last_ahp_criteria_weights = None
        self.sensitivity_profiles = []
        self.sensitivity_tables = {}
        self.sensitivity_column_profile_ids = {}
        self.sensitivity_toolbox = None
        self.structure_signature = (tuple(), tuple())
        (
            self.anasayfa_saves_dir,
            self.ahp_saves_dir,
            self.all_saves_dir,
            self.sensitivity_profiles_dir,
        ) = self.saves_klasorlerini_hazirla()
        self.ri_values = self.ri_tablosunu_yukle()

        self.setWindowTitle("Multicriteria Decision Support")
        self.setMinimumSize(980, 640)

        root = QWidget()
        self.setCentralWidget(root)

        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        top_bar = QWidget()
        top_bar.setObjectName("top_bar")
        top_bar.setFixedHeight(56)

        top_bar_layout = QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(12, 8, 12, 8)
        top_bar_layout.setSpacing(8)

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setObjectName("page_stack")

        self.sayfalari_olustur(top_bar_layout)

        main_layout.addWidget(top_bar)
        main_layout.addWidget(self.stacked_widget, 1)

        self.stilleri_uygula()
        self.sayfa_degistir(0)

    def sayfalari_olustur(self, top_bar_layout):
        self.stacked_widget.addWidget(self.ana_sayfa_olustur())
        self.stacked_widget.addWidget(self.ahp_sayfasi_olustur())
        self.stacked_widget.addWidget(self.topsis_sayfasi_olustur())
        self.stacked_widget.addWidget(self.concept_screening_sayfasi_olustur())
        self.stacked_widget.addWidget(self.concept_scoring_sayfasi_olustur())
        self.stacked_widget.addWidget(self.duyarlilik_analizi_sayfasi_olustur())

        self.nav_buttons.append(self.menu_butonu_olustur("Ana Sayfa", 0))
        self.nav_buttons.append(self.menu_butonu_olustur("AHP", 1))
        self.nav_buttons.append(self.menu_butonu_olustur("TOPSIS", 2))
        self.nav_buttons.append(self.menu_butonu_olustur("Concept Screening", 3))
        self.nav_buttons.append(self.menu_butonu_olustur("Concept Scoring", 4))
        self.nav_buttons.append(self.menu_butonu_olustur("Duyarlilik Analizi", 5))

        for button in self.nav_buttons:
            top_bar_layout.addWidget(button)

        top_bar_layout.addStretch()
        self.yapisal_degisim_kontrolu_ve_profilleri_sifirla(
            self.bolum_isimlerini_al(self.konsept_state),
            self.bolum_isimlerini_al(self.kriter_state),
        )
        self.ahp_tablolari_guncelle()
        self.topsis_tablosu_guncelle()
        self.concept_screening_tablosu_guncelle()
        self.concept_scoring_tablosu_guncelle()
        self.sensitivity_ui_guncelle()

    def menu_butonu_olustur(self, text, index):
        button = QPushButton(text)
        button.setObjectName("nav_button")
        button.setCheckable(True)
        button.clicked.connect(lambda _checked=False, idx=index: self.sayfa_degistir(idx))
        return button

    def ana_sayfa_olustur(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        title = QLabel("Ana Sayfa")
        title.setObjectName("page_title")
        subtitle = QLabel("Konsept ve kriterlerinizi + ile ekleyin.")
        subtitle.setObjectName("page_subtitle")

        card = QFrame()
        card.setObjectName("home_card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)
        card_layout.setSpacing(14)

        self.konsept_state = self.ekleme_bolumu_olustur(
            "Konseptler", "Konsept adi", self.konsept_ekle
        )
        self.kriter_state = self.ekleme_bolumu_olustur(
            "Kriterler", "Kriter adi", self.kriter_ekle
        )

        card_layout.addWidget(self.konsept_state["widget"])
        card_layout.addWidget(self.kriter_state["widget"])
        card_layout.addStretch()

        action_row = QHBoxLayout()
        action_row.setContentsMargins(0, 0, 0, 0)
        action_row.setSpacing(6)

        self.load_button = QPushButton("Yukle")
        self.load_button.setObjectName("mini_action_button")
        self.load_button.clicked.connect(self.verileri_yukle)

        self.save_button = QPushButton("Kaydet")
        self.save_button.setObjectName("mini_action_button")
        self.save_button.clicked.connect(self.verileri_kaydet)

        action_row.addStretch()
        action_row.addWidget(self.load_button)
        action_row.addWidget(self.save_button)
        card_layout.addLayout(action_row)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(card)
        return page

    def ekleme_bolumu_olustur(self, title_text, placeholder, add_handler):
        section = QFrame()
        section.setObjectName("input_section")
        section_layout = QVBoxLayout(section)
        section_layout.setContentsMargins(14, 14, 14, 14)
        section_layout.setSpacing(10)

        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)

        title = QLabel(title_text)
        title.setObjectName("section_title")

        toggle_button = QPushButton("+")
        toggle_button.setObjectName("toggle_button")
        toggle_button.setFixedSize(30, 30)

        header_row.addWidget(title)
        header_row.addStretch()
        header_row.addWidget(toggle_button)

        expand_panel = QFrame()
        expand_panel.setObjectName("expand_panel")
        expand_panel.setVisible(False)
        expand_layout = QHBoxLayout(expand_panel)
        expand_layout.setContentsMargins(10, 10, 10, 10)
        expand_layout.setSpacing(8)

        name_input = QLineEdit()
        name_input.setObjectName("name_input")
        name_input.setPlaceholderText(placeholder)

        add_button = QPushButton("Ekle")
        add_button.setObjectName("add_button")

        expand_layout.addWidget(name_input, 1)
        expand_layout.addWidget(add_button)

        chips_wrap = QWidget()
        chips_layout = QGridLayout(chips_wrap)
        chips_layout.setContentsMargins(0, 0, 0, 0)
        chips_layout.setHorizontalSpacing(8)
        chips_layout.setVerticalSpacing(8)

        section_layout.addLayout(header_row)
        section_layout.addWidget(expand_panel)
        section_layout.addWidget(chips_wrap)

        toggle_button.clicked.connect(
            lambda _checked=False: self.giris_panelini_degistir(expand_panel, toggle_button, name_input)
        )
        add_button.clicked.connect(add_handler)
        name_input.returnPressed.connect(add_handler)

        return {
            "widget": section,
            "toggle": toggle_button,
            "panel": expand_panel,
            "input": name_input,
            "chips_layout": chips_layout,
            "items": [],
            "names": set(),
        }

    def giris_panelini_degistir(self, panel, button, input_box):
        yeni_durum = not panel.isVisible()
        panel.setVisible(yeni_durum)
        button.setText("x" if yeni_durum else "+")
        if yeni_durum:
            input_box.setFocus()

    def konsept_ekle(self):
        self.oge_ekle(self.konsept_state)

    def kriter_ekle(self):
        self.oge_ekle(self.kriter_state)

    def oge_ekle(self, state):
        text = state["input"].text().strip()
        if self.oge_ekle_by_name(state, text):
            state["input"].clear()
            state["panel"].setVisible(False)
            state["toggle"].setText("+")
            self.yapisal_degisim_kontrolu_ve_profilleri_sifirla(
                self.bolum_isimlerini_al(self.konsept_state),
                self.bolum_isimlerini_al(self.kriter_state),
            )
            self.ahp_tablolari_guncelle()
            self.topsis_tablosu_guncelle()
            self.concept_screening_tablosu_guncelle()
            self.concept_scoring_tablosu_guncelle()

    def oge_ekle_by_name(self, state, text):
        text = text.strip()
        if not text:
            return False

        key = text.casefold()
        if key in state["names"]:
            return False

        chip = QFrame()
        chip.setObjectName("item_chip")
        chip_layout = QHBoxLayout(chip)
        chip_layout.setContentsMargins(10, 6, 8, 6)
        chip_layout.setSpacing(8)

        chip_label = QLabel(text)
        chip_label.setObjectName("chip_label")
        chip_label.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)

        remove_button = QPushButton("x")
        remove_button.setObjectName("chip_remove_button")
        remove_button.setFixedSize(18, 18)
        remove_button.setCursor(Qt.CursorShape.PointingHandCursor)
        remove_button.clicked.connect(
            lambda _checked=False, s=state, k=key, w=chip: self.oge_sil(s, k, w)
        )

        chip_layout.addWidget(chip_label, 1)
        chip_layout.addWidget(remove_button)

        state["items"].append({"key": key, "name": text, "widget": chip})
        state["names"].add(key)
        self.chipleri_yerlestir(state)
        return True

    def oge_sil(self, state, key, widget):
        state["items"] = [item for item in state["items"] if item["widget"] is not widget]
        if key in state["names"]:
            state["names"].remove(key)
        widget.setParent(None)
        widget.deleteLater()
        self.chipleri_yerlestir(state)
        self.yapisal_degisim_kontrolu_ve_profilleri_sifirla(
            self.bolum_isimlerini_al(self.konsept_state),
            self.bolum_isimlerini_al(self.kriter_state),
        )
        self.ahp_tablolari_guncelle()
        self.topsis_tablosu_guncelle()
        self.concept_screening_tablosu_guncelle()
        self.concept_scoring_tablosu_guncelle()

    def chipleri_yerlestir(self, state):
        chips_layout = state["chips_layout"]
        while chips_layout.count():
            chips_layout.takeAt(0)

        for index, item in enumerate(state["items"]):
            row = index // 3
            col = index % 3
            chips_layout.addWidget(item["widget"], row, col)

    def bolumu_temizle(self, state):
        for item in state["items"]:
            item["widget"].setParent(None)
            item["widget"].deleteLater()

        state["items"].clear()
        state["names"].clear()
        state["input"].clear()
        state["panel"].setVisible(False)
        state["toggle"].setText("+")
        self.chipleri_yerlestir(state)

    def bolum_isimlerini_al(self, state):
        return [item["name"] for item in state["items"]]

    def konsept_kriter_imzasi(self, konseptler, kriterler):
        return (tuple(konseptler), tuple(kriterler))

    def profil_listesini_temizle(self):
        self.sensitivity_profiles.clear()
        self.sensitivity_ui_guncelle()

    def yapisal_degisim_kontrolu_ve_profilleri_sifirla(self, konseptler, kriterler):
        new_signature = self.konsept_kriter_imzasi(konseptler, kriterler)
        if new_signature != self.structure_signature:
            self.structure_signature = new_signature
            self.profil_listesini_temizle()

    def saves_klasorlerini_hazirla(self):
        project_src = Path(__file__).resolve().parents[2]
        base_saves_dir = project_src / "data" / "saves"
        sensitivity_profiles_dir = project_src / "data" / "sens_profiles"
        anasayfa_dir = base_saves_dir / "anasayfa"
        ahp_dir = base_saves_dir / "ahp"
        all_dir = base_saves_dir / "all"
        anasayfa_dir.mkdir(parents=True, exist_ok=True)
        ahp_dir.mkdir(parents=True, exist_ok=True)
        all_dir.mkdir(parents=True, exist_ok=True)
        sensitivity_profiles_dir.mkdir(parents=True, exist_ok=True)
        return anasayfa_dir, ahp_dir, all_dir, sensitivity_profiles_dir

    def ri_tablosunu_yukle(self):
        ri_path = Path(__file__).resolve().parents[2] / "data" / "AHP_RI.json"
        default_ri = {
            1: 0.00,
            2: 0.00,
            3: 0.58,
            4: 0.90,
            5: 1.21,
            6: 1.24,
            7: 1.32,
            8: 1.41,
            9: 1.45,
            10: 1.49,
            11: 1.51,
            12: 1.48,
            13: 1.56,
            14: 1.57,
            15: 1.59,
        }

        if not ri_path.exists():
            return default_ri

        try:
            with open(ri_path, "r", encoding="utf-8") as file:
                raw = json.load(file)
        except Exception:
            return default_ri

        ri_values = {}
        for key, value in raw.items():
            try:
                ri_values[int(key)] = float(value)
            except (ValueError, TypeError):
                continue

        return ri_values if ri_values else default_ri

    def anasayfa_verilerini_uygula(self, konseptler, kriterler):
        self.bolumu_temizle(self.konsept_state)
        self.bolumu_temizle(self.kriter_state)

        for name in konseptler:
            self.oge_ekle_by_name(self.konsept_state, str(name))

        for name in kriterler:
            self.oge_ekle_by_name(self.kriter_state, str(name))

        self.yapisal_degisim_kontrolu_ve_profilleri_sifirla(konseptler, kriterler)
        self.ahp_tablolari_guncelle()
        self.topsis_tablosu_guncelle()
        self.concept_screening_tablosu_guncelle()
        self.concept_scoring_tablosu_guncelle()

    def verileri_kaydet(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Konsept ve Kriterleri Kaydet",
            str(self.anasayfa_saves_dir / "konsept_kriterler.json"),
            "JSON Files (*.json)",
        )
        if not path:
            return

        if not path.lower().endswith(".json"):
            path = path + ".json"

        payload = {
            "konseptler": self.bolum_isimlerini_al(self.konsept_state),
            "kriterler": self.bolum_isimlerini_al(self.kriter_state),
        }

        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
        except Exception as exc:
            QMessageBox.critical(self, "Kaydetme Hatasi", f"Dosya kaydedilemedi.\n{exc}")

    def verileri_yukle(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Konsept ve Kriterleri Yukle",
            str(self.anasayfa_saves_dir),
            "JSON Files (*.json)",
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                payload = json.load(file)
        except Exception as exc:
            QMessageBox.critical(self, "Yukleme Hatasi", f"Dosya okunamadi.\n{exc}")
            return

        konseptler = payload.get("konseptler", [])
        kriterler = payload.get("kriterler", [])

        if not isinstance(konseptler, list) or not isinstance(kriterler, list):
            QMessageBox.warning(
                self,
                "Gecersiz JSON",
                "JSON formati gecersiz. 'konseptler' ve 'kriterler' list olmalidir.",
            )
            return

        self.anasayfa_verilerini_uygula(konseptler, kriterler)

    def ahp_sayfasi_olustur(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)

        scroll = QScrollArea()
        scroll.setObjectName("ahp_scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        content = QWidget()
        self.ahp_tables_layout = QVBoxLayout(content)
        self.ahp_tables_layout.setContentsMargins(0, 0, 0, 0)
        self.ahp_tables_layout.setSpacing(10)

        scroll.setWidget(content)

        side_panel = QFrame()
        side_panel.setObjectName("ahp_side_panel")
        side_panel.setMinimumWidth(250)
        side_layout = QVBoxLayout(side_panel)
        side_layout.setContentsMargins(10, 10, 10, 10)
        side_layout.setSpacing(6)

        weights_label = QLabel("Kriter Agirliklari")
        weights_label.setObjectName("side_table_title")
        self.criteria_weights_table = self.side_table_olustur(["Kriter", "Agirlik"], 2)

        overall_label = QLabel("Overall Skorlar")
        overall_label.setObjectName("side_table_title")
        self.overall_scores_table = self.side_table_olustur(["Alternatif", "Skor"], 2)

        consistency_label = QLabel("Tutarlilik")
        consistency_label.setObjectName("side_table_title")
        self.consistency_table = self.side_table_olustur(
            ["Matris", "n", "lambda", "CI", "RI", "CR", "OK"],
            7,
        )

        side_layout.addWidget(weights_label)
        side_layout.addWidget(self.criteria_weights_table)
        side_layout.addWidget(overall_label)
        side_layout.addWidget(self.overall_scores_table)
        side_layout.addWidget(consistency_label)
        side_layout.addWidget(self.consistency_table)
        side_layout.addStretch()

        self.ahp_run_button = QPushButton("Calistir")
        self.ahp_run_button.setObjectName("run_action_button")
        self.ahp_run_button.clicked.connect(
            lambda _checked=False: self.ahp_hesabi_calistir(profil_kaydet=True)
        )

        self.ahp_load_button = QPushButton("Yukle")
        self.ahp_load_button.setObjectName("mini_action_button")
        self.ahp_load_button.clicked.connect(self.ahp_verileri_yukle)

        self.ahp_save_button = QPushButton("Kaydet")
        self.ahp_save_button.setObjectName("mini_action_button")
        self.ahp_save_button.clicked.connect(self.ahp_verileri_kaydet)

        ahp_action_row = QHBoxLayout()
        ahp_action_row.setContentsMargins(0, 0, 0, 0)
        ahp_action_row.setSpacing(6)
        ahp_action_row.addStretch()
        ahp_action_row.addWidget(self.ahp_run_button)
        ahp_action_row.addWidget(self.ahp_load_button)
        ahp_action_row.addWidget(self.ahp_save_button)
        side_layout.addLayout(ahp_action_row)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setObjectName("ahp_splitter")
        splitter.setChildrenCollapsible(False)
        splitter.addWidget(scroll)
        splitter.addWidget(side_panel)
        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([1000, 320])

        layout.addWidget(splitter, 1)
        return page

    def topsis_sayfasi_olustur(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(10)

        title = QLabel("TOPSIS")
        title.setObjectName("page_title")
        subtitle = QLabel("Satirlar konseptler, sutunlar kriterler olacak sekilde verileri girin.")
        subtitle.setObjectName("page_subtitle")

        card = QFrame()
        card.setObjectName("matrix_card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(14, 14, 14, 14)
        card_layout.setSpacing(8)

        self.topsis_info_label = QLabel("Spreadsheet icin Ana Sayfa'da en az 1 konsept ve 1 kriter ekleyin.")
        self.topsis_info_label.setObjectName("ahp_info")
        self.topsis_info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.topsis_table = QTableWidget(0, 0)
        self.topsis_table.setObjectName("matrix_table")
        self.topsis_table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.topsis_table.horizontalHeader().setDefaultSectionSize(140)
        self.topsis_table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        self.topsis_table.verticalHeader().setDefaultSectionSize(34)
        self.topsis_table.horizontalHeader().setMinimumSectionSize(80)
        self.topsis_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.topsis_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.topsis_table.setMinimumHeight(420)
        self.topsis_table.itemChanged.connect(self.topsis_veri_hucre_degisti)

        card_layout.addWidget(self.topsis_info_label)
        card_layout.addWidget(self.topsis_table, 1)

        side_panel = QFrame()
        side_panel.setObjectName("topsis_side_panel")
        side_panel.setMinimumWidth(290)
        side_layout = QVBoxLayout(side_panel)
        side_layout.setContentsMargins(10, 10, 10, 10)
        side_layout.setSpacing(8)

        weight_card = QFrame()
        weight_card.setObjectName("matrix_card")
        weight_layout = QVBoxLayout(weight_card)
        weight_layout.setContentsMargins(14, 14, 14, 14)
        weight_layout.setSpacing(8)

        weight_title = QLabel("Kriter Agirliklari")
        weight_title.setObjectName("matrix_title")

        self.topsis_weights_table = QTableWidget(0, 2)
        self.topsis_weights_table.setObjectName("matrix_table")
        self.topsis_weights_table.setHorizontalHeaderLabels(["Agirlik", "Normalize Agirlik"])
        self.topsis_weights_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.topsis_weights_table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        self.topsis_weights_table.verticalHeader().setDefaultSectionSize(34)
        self.topsis_weights_table.setMinimumHeight(220)
        self.topsis_weights_table.itemChanged.connect(self.topsis_agirlik_hucre_degisti)

        result_title = QLabel("TOPSIS Sonuclari")
        result_title.setObjectName("side_table_title")
        self.topsis_scores_table = self.side_table_olustur(
            ["Alternatif", "S+", "S-", "C*", "Rank"],
            5,
        )
        self.topsis_scores_table.setMinimumHeight(180)

        ideals_title = QLabel("Ideal Cozumler")
        ideals_title.setObjectName("side_table_title")
        self.topsis_ideals_table = self.side_table_olustur(["Kriter", "A+", "A-"], 3)
        self.topsis_ideals_table.setMinimumHeight(160)

        self.topsis_pull_button = QPushButton("AHP'den Agirlik Al")
        self.topsis_pull_button.setObjectName("concept_scoring_pull_button")
        self.topsis_pull_button.clicked.connect(self.topsis_ahpden_agirliklari_cek)
        self.topsis_pull_button.setMinimumHeight(34)

        self.topsis_run_button = QPushButton("Calistir")
        self.topsis_run_button.setObjectName("run_action_button")
        self.topsis_run_button.clicked.connect(
            lambda _checked=False: self.topsis_hesabi_calistir(profil_kaydet=True, show_errors=True)
        )

        weight_layout.addWidget(weight_title)
        weight_layout.addWidget(self.topsis_weights_table, 1)

        side_action_row = QHBoxLayout()
        side_action_row.setContentsMargins(0, 0, 0, 0)
        side_action_row.setSpacing(6)
        side_action_row.addStretch()
        side_action_row.addWidget(self.topsis_pull_button)
        side_action_row.addWidget(self.topsis_run_button)
        side_layout.addWidget(result_title)
        side_layout.addWidget(self.topsis_scores_table)
        side_layout.addWidget(ideals_title)
        side_layout.addWidget(self.topsis_ideals_table)
        side_layout.addStretch()
        side_layout.addLayout(side_action_row)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(10)
        left_layout.addWidget(card, 1)
        left_layout.addWidget(weight_card, 0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setObjectName("topsis_splitter")
        splitter.setChildrenCollapsible(False)
        splitter.addWidget(left_panel)
        splitter.addWidget(side_panel)
        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([1000, 320])

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(splitter, 1)
        return page

    def topsis_tablosu_guncelle(self):
        if self.topsis_table is None:
            return

        concepts = self.bolum_isimlerini_al(self.konsept_state) if self.konsept_state else []
        criteria = self.bolum_isimlerini_al(self.kriter_state) if self.kriter_state else []

        old_values = {}
        old_weight_values = {}
        old_criterion_types = {}
        for row, concept_name in enumerate(self.topsis_current_konseptler):
            for col, kriter_adi in enumerate(self.topsis_current_kriterler):
                item = self.topsis_table.item(row, col)
                old_values[(concept_name, kriter_adi)] = item.text().strip() if item else ""

        if self.topsis_weights_table is not None:
            for row, kriter_adi in enumerate(self.topsis_current_kriterler):
                item = self.topsis_weights_table.item(row, 0)
                old_weight_values[kriter_adi] = item.text().strip() if item else ""

        for kriter_adi in self.topsis_current_kriterler:
            combo = self.topsis_criterion_type_combos.get(kriter_adi)
            old_criterion_types[kriter_adi] = combo.currentText() if combo is not None else "Profit"

        self.topsis_current_konseptler = concepts
        self.topsis_current_kriterler = criteria
        self.topsis_criterion_type_combos = {}

        self.topsis_table.blockSignals(True)
        self.topsis_table_sync_in_progress = True
        try:
            self.topsis_table.clear()
            if not concepts or not criteria:
                self.topsis_table.setRowCount(0)
                self.topsis_table.setColumnCount(0)
                if self.topsis_info_label is not None:
                    self.topsis_info_label.setVisible(True)
            else:
                if self.topsis_info_label is not None:
                    self.topsis_info_label.setVisible(False)

                type_row = len(concepts)
                row_labels = concepts + ["Kriter Tipi"]
                self.topsis_table.setRowCount(len(row_labels))
                self.topsis_table.setColumnCount(len(criteria))
                self.topsis_table.setVerticalHeaderLabels(row_labels)
                self.topsis_table.setHorizontalHeaderLabels(criteria)

                for row, concept_name in enumerate(concepts):
                    for col, kriter_adi in enumerate(criteria):
                        self.topsis_set_item(row, col, old_values.get((concept_name, kriter_adi), ""))

                for col, kriter_adi in enumerate(criteria):
                    combo = QComboBox()
                    combo.setObjectName("concept_scoring_continue_combo")
                    combo.addItems(["Profit", "Cost"])
                    combo.setCurrentText(old_criterion_types.get(kriter_adi, "Profit"))
                    combo.currentTextChanged.connect(
                        lambda _text, k=kriter_adi: self.topsis_kriter_tipi_degisti(k)
                    )
                    self.topsis_table.setCellWidget(type_row, col, combo)
                    self.topsis_criterion_type_combos[kriter_adi] = combo
        finally:
            self.topsis_table_sync_in_progress = False
            self.topsis_table.blockSignals(False)

        self.topsis_agirlik_tablosu_guncelle(old_weight_values)
        self.topsis_hesabi_calistir(profil_kaydet=False, show_errors=False)

    def topsis_agirlik_tablosu_guncelle(self, old_weight_values=None):
        if self.topsis_weights_table is None:
            return
        if old_weight_values is None:
            old_weight_values = {}

        criteria = self.topsis_current_kriterler
        table = self.topsis_weights_table
        table.blockSignals(True)
        self.topsis_weight_sync_in_progress = True
        try:
            table.clear()
            table.setRowCount(len(criteria))
            table.setColumnCount(2)
            table.setVerticalHeaderLabels(criteria)
            table.setHorizontalHeaderLabels(["Agirlik", "Normalize Agirlik"])

            for row, kriter_adi in enumerate(criteria):
                self.topsis_agirlik_set_item(row, 0, old_weight_values.get(kriter_adi, ""), editable=True)
                self.topsis_agirlik_set_item(row, 1, "0", editable=False)
        finally:
            self.topsis_weight_sync_in_progress = False
            table.blockSignals(False)

        self.topsis_agirliklari_normallestir()

    def topsis_agirlik_set_item(self, row, col, text, editable):
        if self.topsis_weights_table is None:
            return
        item = self.topsis_weights_table.item(row, col)
        if item is None:
            item = QTableWidgetItem()
            self.topsis_weights_table.setItem(row, col, item)
        item.setText(str(text))
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        if editable:
            item.setFlags(
                Qt.ItemFlag.ItemIsEnabled
                | Qt.ItemFlag.ItemIsSelectable
                | Qt.ItemFlag.ItemIsEditable
            )
        else:
            item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)

    def topsis_agirlik_hucre_degisti(self, item):
        if self.topsis_weight_sync_in_progress or item is None:
            return
        if item.column() != 0:
            return
        self.topsis_agirliklari_normallestir()
        self.topsis_hesabi_calistir(profil_kaydet=False, show_errors=False)

    def topsis_agirliklari_normallestir(self):
        if self.topsis_weights_table is None:
            return
        row_count = self.topsis_weights_table.rowCount()
        if row_count == 0:
            return

        raw_values = [self.topsis_sayiya_cevir(self.topsis_weights_table.item(row, 0)) for row in range(row_count)]
        total = sum(raw_values)

        table = self.topsis_weights_table
        table.blockSignals(True)
        self.topsis_weight_sync_in_progress = True
        try:
            for row, value in enumerate(raw_values):
                normalized = (value / total) if total > 0 else 0.0
                self.topsis_agirlik_set_item(row, 1, self.ondalik_yaz(normalized, 6), editable=False)
        finally:
            self.topsis_weight_sync_in_progress = False
            table.blockSignals(False)

    def topsis_veri_hucre_degisti(self, _item):
        if self.topsis_table_sync_in_progress:
            return
        self.topsis_hesabi_calistir(profil_kaydet=False, show_errors=False)

    def topsis_kriter_tipi_degisti(self, _kriter):
        if self.topsis_table_sync_in_progress:
            return
        self.topsis_hesabi_calistir(profil_kaydet=False, show_errors=False)

    def topsis_kriter_tiplerini_al(self):
        types = {}
        for kriter_adi in self.topsis_current_kriterler:
            combo = self.topsis_criterion_type_combos.get(kriter_adi)
            current = combo.currentText() if combo is not None else "Profit"
            types[kriter_adi] = "Cost" if current == "Cost" else "Profit"
        return types

    def topsis_sonuc_panellerini_temizle(self):
        for table in (self.topsis_scores_table, self.topsis_ideals_table):
            if table is not None:
                table.setRowCount(0)

    def topsis_hesabi_calistir(self, profil_kaydet=False, show_errors=False):
        concepts = self.topsis_current_konseptler
        criteria = self.topsis_current_kriterler
        if not concepts or not criteria:
            self.topsis_sonuc_panellerini_temizle()
            if show_errors:
                QMessageBox.warning(
                    self,
                    "Eksik Veri",
                    "TOPSIS hesabi icin en az 1 konsept ve 1 kriter gereklidir.",
                )
            return None

        if self.topsis_table is None or self.topsis_weights_table is None:
            self.topsis_sonuc_panellerini_temizle()
            return None

        matrix = []
        input_matrix = {}
        for row in range(len(concepts)):
            matrix_row = []
            concept_name = concepts[row]
            input_matrix[concept_name] = {}
            for col in range(len(criteria)):
                kriter_adi = criteria[col]
                source_item = self.topsis_table.item(row, col)
                input_matrix[concept_name][kriter_adi] = source_item.text().strip() if source_item else ""
                matrix_row.append(self.topsis_sayiya_cevir(source_item))
            matrix.append(matrix_row)

        weight_inputs = {}
        normalized_weight_inputs = {}
        for row, kriter_adi in enumerate(criteria):
            weight_item = self.topsis_weights_table.item(row, 0)
            normalized_item = self.topsis_weights_table.item(row, 1)
            weight_inputs[kriter_adi] = weight_item.text().strip() if weight_item else ""
            normalized_weight_inputs[kriter_adi] = normalized_item.text().strip() if normalized_item else ""

        weights = [self.topsis_sayiya_cevir(self.topsis_weights_table.item(row, 1)) for row in range(len(criteria))]
        weight_total = sum(weights)
        if weight_total <= 0:
            self.topsis_sonuc_panellerini_temizle()
            if show_errors:
                QMessageBox.warning(
                    self,
                    "TOPSIS Agirlik Hatasi",
                    "TOPSIS icin normalize agirliklarin toplami 0'dan buyuk olmalidir.",
                )
            return None
        weights = [value / weight_total for value in weights]

        column_norms = []
        for col in range(len(criteria)):
            column_sum = 0.0
            for row in range(len(concepts)):
                value = matrix[row][col]
                column_sum += value * value
            column_norms.append(column_sum ** 0.5)

        normalized = []
        for row in range(len(concepts)):
            normalized_row = []
            for col in range(len(criteria)):
                divisor = column_norms[col]
                normalized_row.append(matrix[row][col] / divisor if divisor > 0 else 0.0)
            normalized.append(normalized_row)

        weighted = []
        for row in range(len(concepts)):
            weighted_row = []
            for col in range(len(criteria)):
                weighted_row.append(normalized[row][col] * weights[col])
            weighted.append(weighted_row)

        criterion_types = self.topsis_kriter_tiplerini_al()
        ideal_plus = []
        ideal_minus = []
        for col, kriter_adi in enumerate(criteria):
            col_values = [weighted[row][col] for row in range(len(concepts))]
            if criterion_types.get(kriter_adi) == "Cost":
                ideal_plus.append(min(col_values) if col_values else 0.0)
                ideal_minus.append(max(col_values) if col_values else 0.0)
            else:
                ideal_plus.append(max(col_values) if col_values else 0.0)
                ideal_minus.append(min(col_values) if col_values else 0.0)

        s_plus = []
        s_minus = []
        closeness = []
        for row in range(len(concepts)):
            plus_sum = 0.0
            minus_sum = 0.0
            for col in range(len(criteria)):
                plus_diff = weighted[row][col] - ideal_plus[col]
                minus_diff = weighted[row][col] - ideal_minus[col]
                plus_sum += plus_diff * plus_diff
                minus_sum += minus_diff * minus_diff
            plus_distance = plus_sum ** 0.5
            minus_distance = minus_sum ** 0.5
            denom = plus_distance + minus_distance
            c_star = minus_distance / denom if denom > 0 else 0.0
            s_plus.append(plus_distance)
            s_minus.append(minus_distance)
            closeness.append(c_star)

        unique_scores = sorted(set(closeness), reverse=True)
        rank_map = {score: idx + 1 for idx, score in enumerate(unique_scores)}
        ranks = [rank_map[score] for score in closeness]

        self.topsis_sonuc_tablolarini_doldur(
            criteria=criteria,
            concepts=concepts,
            ideal_plus=ideal_plus,
            ideal_minus=ideal_minus,
            s_plus=s_plus,
            s_minus=s_minus,
            closeness=closeness,
            ranks=ranks,
        )

        if profil_kaydet:
            self.profil_kaydet(
                method="TOPSIS",
                criteria=criteria,
                concepts=concepts,
                weights=weights,
                scores=closeness,
                ranking=ranks,
                details={
                    "input_matrix": input_matrix,
                    "weight_inputs": weight_inputs,
                    "normalized_weight_inputs": normalized_weight_inputs,
                    "criterion_types": criterion_types,
                    "ideal_plus": ideal_plus,
                    "ideal_minus": ideal_minus,
                    "s_plus": s_plus,
                    "s_minus": s_minus,
                },
            )

        return {
            "weights": weights,
            "criterion_types": criterion_types,
            "ideal_plus": ideal_plus,
            "ideal_minus": ideal_minus,
            "s_plus": s_plus,
            "s_minus": s_minus,
            "closeness": closeness,
            "ranks": ranks,
        }

    def topsis_sonuc_tablolarini_doldur(
        self,
        criteria,
        concepts,
        ideal_plus,
        ideal_minus,
        s_plus,
        s_minus,
        closeness,
        ranks,
    ):
        self.topsis_sonuc_panellerini_temizle()
        if self.topsis_scores_table is not None:
            self.topsis_scores_table.setRowCount(len(concepts))
            for row, concept in enumerate(concepts):
                self.topsis_scores_table.setItem(row, 0, self.topsis_side_item(concept))
                self.topsis_scores_table.setItem(row, 1, self.topsis_side_item(self.ondalik_yaz(s_plus[row])))
                self.topsis_scores_table.setItem(row, 2, self.topsis_side_item(self.ondalik_yaz(s_minus[row])))
                self.topsis_scores_table.setItem(row, 3, self.topsis_side_item(self.ondalik_yaz(closeness[row])))
                self.topsis_scores_table.setItem(row, 4, self.topsis_side_item(str(ranks[row])))

        if self.topsis_ideals_table is not None:
            self.topsis_ideals_table.setRowCount(len(criteria))
            for row, kriter in enumerate(criteria):
                self.topsis_ideals_table.setItem(row, 0, self.topsis_side_item(kriter))
                self.topsis_ideals_table.setItem(row, 1, self.topsis_side_item(self.ondalik_yaz(ideal_plus[row])))
                self.topsis_ideals_table.setItem(row, 2, self.topsis_side_item(self.ondalik_yaz(ideal_minus[row])))

    def topsis_side_item(self, value):
        item = QTableWidgetItem("" if value is None else str(value))
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
        return item

    def topsis_ahpden_agirliklari_cek(self):
        if self.last_ahp_criteria_weights is None:
            QMessageBox.warning(self, "AHP Gerekli", "Lutfen once AHP hesabini calistirin!")
            return

        if self.topsis_weights_table is None or not self.topsis_current_kriterler:
            return

        matched = 0
        self.topsis_weight_sync_in_progress = True
        self.topsis_weights_table.blockSignals(True)
        try:
            for row, kriter_adi in enumerate(self.topsis_current_kriterler):
                value = self.last_ahp_criteria_weights.get(kriter_adi)
                if value is None:
                    continue
                self.topsis_agirlik_set_item(
                    row,
                    0,
                    self.ondalik_yaz(value, 6),
                    editable=True,
                )
                matched += 1
        finally:
            self.topsis_weights_table.blockSignals(False)
            self.topsis_weight_sync_in_progress = False

        if matched == 0:
            QMessageBox.warning(
                self,
                "AHP Agirligi Bulunamadi",
                "AHP sonucunda mevcut kriterlerle eslesen agirlik bulunamadi.",
            )
            return
        self.topsis_agirliklari_normallestir()
        self.topsis_hesabi_calistir(profil_kaydet=False, show_errors=False)

    def topsis_sayiya_cevir(self, item):
        text = item.text().strip() if item else ""
        if not text:
            return 0.0

        parsed = self.ahp_deger_coz(text)
        if parsed is not None:
            return parsed

        try:
            return float(text.replace(",", "."))
        except ValueError:
            return 0.0

    def topsis_set_item(self, row, col, text):
        if self.topsis_table is None:
            return
        item = self.topsis_table.item(row, col)
        if item is None:
            item = QTableWidgetItem("")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.topsis_table.setItem(row, col, item)
        item.setText(str(text))

    def side_table_olustur(self, headers, column_count):
        table = QTableWidget(0, column_count)
        table.setObjectName("side_table")
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        table.setMinimumHeight(120)
        return table

    def ahp_tablolari_guncelle(self):
        if self.ahp_tables_layout is None:
            return

        self.layout_temizle(self.ahp_tables_layout)
        self.ahp_table_refs = {}
        self.last_ahp_criteria_weights = None
        self.ahp_sonuc_panellerini_temizle()

        konseptler = self.bolum_isimlerini_al(self.konsept_state) if self.konsept_state else []
        kriterler = self.bolum_isimlerini_al(self.kriter_state) if self.kriter_state else []

        if not kriterler or not konseptler:
            info = QLabel("AHP tablolarini gormek icin en az 1 konsept ve 1 kriter ekleyin.")
            info.setObjectName("ahp_info")
            info.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.ahp_tables_layout.addStretch()
            self.ahp_tables_layout.addWidget(info)
            self.ahp_tables_layout.addStretch()
            return

        for kriter_adi in kriterler:
            matrix_key = f"concept::{kriter_adi}"
            card, table = self.matrix_karti_olustur(
                f"{kriter_adi} - Konsept x Konsept",
                konseptler,
                konseptler,
                matrix_key,
            )
            self.ahp_tables_layout.addWidget(card)
            self.ahp_table_refs[matrix_key] = table

        kriter_card, kriter_table = self.matrix_karti_olustur(
            "Kriter x Kriter",
            kriterler,
            kriterler,
            "criteria",
        )
        self.ahp_tables_layout.addWidget(kriter_card)
        self.ahp_table_refs["criteria"] = kriter_table
        self.ahp_tables_layout.addStretch()

    def ahp_sonuc_panellerini_temizle(self):
        for table in (self.criteria_weights_table, self.overall_scores_table, self.consistency_table):
            if table is not None:
                table.setRowCount(0)

    def ahp_matrislerini_topla(self):
        matrices = {}
        for matrix_key, table in self.ahp_table_refs.items():
            rows = []
            for row in range(table.rowCount()):
                row_values = []
                for col in range(table.columnCount()):
                    item = table.item(row, col)
                    row_values.append(item.text().strip() if item else "")
                rows.append(row_values)
            matrices[matrix_key] = rows
        return matrices

    def ahp_matrislerini_uygula(self, matrices):
        if not isinstance(matrices, dict):
            return

        self.ahp_table_sync_in_progress = True
        try:
            for matrix_key, table in self.ahp_table_refs.items():
                rows = matrices.get(matrix_key, [])
                for row in range(table.rowCount()):
                    row_data = rows[row] if isinstance(rows, list) and row < len(rows) else []
                    for col in range(table.columnCount()):
                        if row == col:
                            text = "1"
                        elif isinstance(row_data, list) and col < len(row_data):
                            text = str(row_data[col]).strip()
                        else:
                            text = ""
                        self.table_hucre_yaz(table, row, col, text)
        finally:
            self.ahp_table_sync_in_progress = False

    def ahp_hesabi_calistir(self, profil_kaydet=True):
        konseptler = self.bolum_isimlerini_al(self.konsept_state)
        kriterler = self.bolum_isimlerini_al(self.kriter_state)

        if not konseptler or not kriterler:
            QMessageBox.warning(
                self,
                "Eksik Veri",
                "AHP hesabi icin en az 1 konsept ve 1 kriter gereklidir.",
            )
            return

        try:
            kriter_sonuclari = {}
            for kriter_adi in kriterler:
                matrix_key = f"concept::{kriter_adi}"
                table = self.ahp_table_refs.get(matrix_key)
                if table is None:
                    raise ValueError(f"{kriter_adi} matrisi bulunamadi.")
                matrix = self.ahp_matrisi_sayisallastir(table, matrix_key)
                kriter_sonuclari[kriter_adi] = self.ahp_tek_matrisi_hesapla(matrix)

            criteria_table = self.ahp_table_refs.get("criteria")
            if criteria_table is None:
                raise ValueError("Kriter x Kriter matrisi bulunamadi.")

            criteria_matrix = self.ahp_matrisi_sayisallastir(criteria_table, "criteria")
            criteria_result = self.ahp_tek_matrisi_hesapla(criteria_matrix)

            overall_scores = []
            for alt_index in range(len(konseptler)):
                score = 0.0
                for kriter_index, kriter_adi in enumerate(kriterler):
                    local_priority = kriter_sonuclari[kriter_adi]["priority"][alt_index]
                    kriter_weight = criteria_result["priority"][kriter_index]
                    score += kriter_weight * local_priority
                overall_scores.append(score)

            self.ahp_sonuc_tablolarini_doldur(
                kriterler,
                criteria_result,
                konseptler,
                overall_scores,
                kriter_sonuclari,
            )

            unique_scores = sorted(set(overall_scores), reverse=True)
            rank_map = {score: idx + 1 for idx, score in enumerate(unique_scores)}
            overall_ranks = [rank_map[score] for score in overall_scores]

            consistency_details = {"criteria": criteria_result}
            for kriter_adi in kriterler:
                consistency_details[kriter_adi] = kriter_sonuclari[kriter_adi]
            input_matrices = self.ahp_matrislerini_topla()

            if profil_kaydet:
                self.profil_kaydet(
                    method="AHP",
                    criteria=kriterler,
                    concepts=konseptler,
                    weights=criteria_result["priority"],
                    scores=overall_scores,
                    ranking=overall_ranks,
                    details={
                        "consistency": consistency_details,
                        "input_matrices": input_matrices,
                        "lambda_max": criteria_result["lambda_max"],
                        "ci": criteria_result["ci"],
                        "cr": criteria_result["cr"],
                    },
                )
        except ValueError as exc:
            QMessageBox.warning(self, "AHP Hesap Hatasi", str(exc))

    def ahp_matrisi_sayisallastir(self, table, matrix_key):
        n = table.rowCount()
        matrix = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]

        self.ahp_table_sync_in_progress = True
        try:
            for i in range(n):
                for j in range(i + 1, n):
                    text_ij = table.item(i, j).text().strip() if table.item(i, j) else ""
                    text_ji = table.item(j, i).text().strip() if table.item(j, i) else ""

                    val_ij = self.ahp_deger_coz(text_ij) if text_ij else None
                    val_ji = self.ahp_deger_coz(text_ji) if text_ji else None

                    if val_ij is None and val_ji is None:
                        raise ValueError(
                            f"{matrix_key} matrisinde ({i + 1},{j + 1}) hucre ciftinde deger eksik."
                        )

                    if val_ij is None:
                        value = 1.0 / val_ji
                    else:
                        value = val_ij

                    reciprocal = 1.0 / value
                    matrix[i][j] = value
                    matrix[j][i] = reciprocal

                    self.table_hucre_yaz(table, i, j, self.ahp_deger_yaz(value))
                    self.table_hucre_yaz(table, j, i, self.ahp_deger_yaz(reciprocal))
        finally:
            self.ahp_table_sync_in_progress = False

        return matrix

    def ahp_tek_matrisi_hesapla(self, matrix):
        n = len(matrix)
        col_sums = [sum(matrix[row][col] for row in range(n)) for col in range(n)]
        normalized = [
            [matrix[row][col] / col_sums[col] for col in range(n)]
            for row in range(n)
        ]
        priority = [sum(normalized[row]) / n for row in range(n)]

        weighted_sum = [
            sum(matrix[row][col] * priority[col] for col in range(n))
            for row in range(n)
        ]
        ratio = [weighted_sum[i] / priority[i] for i in range(n)]
        lambda_max = sum(ratio) / n

        if n <= 1:
            ci = 0.0
        else:
            ci = (lambda_max - n) / (n - 1)

        ri = self.ri_values.get(n)
        if ri is None:
            if n <= 2:
                ri = 0.0
            else:
                raise ValueError(f"n={n} icin RI degeri bulunamadi.")
        if ri > 0:
            cr = ci / ri
        else:
            cr = 0.0

        return {
            "normalized": normalized,
            "priority": priority,
            "lambda_max": lambda_max,
            "ci": ci,
            "ri": ri,
            "cr": cr,
            "ok": cr < 0.10,
            "n": n,
        }

    def ahp_sonuc_tablolarini_doldur(
        self,
        kriterler,
        criteria_result,
        konseptler,
        overall_scores,
        kriter_sonuclari,
    ):
        self.ahp_sonuc_panellerini_temizle()
        self.last_ahp_criteria_weights = {
            kriter_adi: criteria_result["priority"][row]
            for row, kriter_adi in enumerate(kriterler)
        }

        self.criteria_weights_table.setRowCount(len(kriterler))
        for row, kriter_adi in enumerate(kriterler):
            self.criteria_weights_table.setItem(row, 0, QTableWidgetItem(kriter_adi))
            self.criteria_weights_table.setItem(
                row, 1, QTableWidgetItem(self.ondalik_yaz(criteria_result["priority"][row]))
            )

        self.overall_scores_table.setRowCount(len(konseptler))
        for row, konsept_adi in enumerate(konseptler):
            self.overall_scores_table.setItem(row, 0, QTableWidgetItem(konsept_adi))
            self.overall_scores_table.setItem(
                row, 1, QTableWidgetItem(self.ondalik_yaz(overall_scores[row]))
            )

        consistency_rows = len(kriterler) + 1
        self.consistency_table.setRowCount(consistency_rows)
        consistency_data = []
        for kriter_adi in kriterler:
            consistency_data.append((f"{kriter_adi} (AxA)", kriter_sonuclari[kriter_adi]))
        consistency_data.append(("Kriter x Kriter", criteria_result))

        for row, (name, result) in enumerate(consistency_data):
            self.consistency_table.setItem(row, 0, QTableWidgetItem(name))
            self.consistency_table.setItem(row, 1, QTableWidgetItem(str(result["n"])))
            self.consistency_table.setItem(row, 2, QTableWidgetItem(self.ondalik_yaz(result["lambda_max"])))
            self.consistency_table.setItem(row, 3, QTableWidgetItem(self.ondalik_yaz(result["ci"])))
            self.consistency_table.setItem(row, 4, QTableWidgetItem(self.ondalik_yaz(result["ri"])))
            self.consistency_table.setItem(row, 5, QTableWidgetItem(self.ondalik_yaz(result["cr"])))
            self.consistency_table.setItem(row, 6, QTableWidgetItem("Evet" if result["ok"] else "Hayir"))

    def ondalik_yaz(self, value, digits=6):
        return f"{value:.{digits}f}".rstrip("0").rstrip(".")

    def ahp_verileri_kaydet(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "AHP Matrislerini Kaydet",
            str(self.ahp_saves_dir / "ahp_matrisi.json"),
            "JSON Files (*.json)",
        )
        if not path:
            return

        if not path.lower().endswith(".json"):
            path = path + ".json"

        payload = {
            "konseptler": self.bolum_isimlerini_al(self.konsept_state),
            "kriterler": self.bolum_isimlerini_al(self.kriter_state),
            "matrisler": self.ahp_matrislerini_topla(),
        }

        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
        except Exception as exc:
            QMessageBox.critical(self, "Kaydetme Hatasi", f"AHP dosyasi kaydedilemedi.\n{exc}")

    def ahp_verileri_yukle(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "AHP Matrislerini Yukle",
            str(self.ahp_saves_dir),
            "JSON Files (*.json)",
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                payload = json.load(file)
        except Exception as exc:
            QMessageBox.critical(self, "Yukleme Hatasi", f"AHP dosyasi okunamadi.\n{exc}")
            return

        konseptler = payload.get("konseptler", [])
        kriterler = payload.get("kriterler", [])
        matrisler = payload.get("matrisler", {})

        if not isinstance(konseptler, list) or not isinstance(kriterler, list):
            QMessageBox.warning(
                self,
                "Gecersiz JSON",
                "JSON formati gecersiz. 'konseptler' ve 'kriterler' list olmalidir.",
            )
            return

        self.anasayfa_verilerini_uygula(konseptler, kriterler)
        self.ahp_matrislerini_uygula(matrisler)
        self.ahp_hesabi_calistir(profil_kaydet=False)

    def layout_temizle(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            child_widget = item.widget()
            child_layout = item.layout()

            if child_widget is not None:
                child_widget.setParent(None)
                child_widget.deleteLater()
            elif child_layout is not None:
                self.layout_temizle(child_layout)

    def matrix_karti_olustur(self, title_text, row_headers, col_headers, matrix_key):
        card = QFrame()
        card.setObjectName("matrix_card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 12, 12, 12)
        card_layout.setSpacing(8)

        title = QLabel(title_text)
        title.setObjectName("matrix_title")

        table = QTableWidget(len(row_headers), len(col_headers))
        table.setObjectName("matrix_table")
        table.setProperty("matrix_key", matrix_key)
        table.setHorizontalHeaderLabels(col_headers)
        table.setVerticalHeaderLabels(row_headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        table.verticalHeader().setDefaultSectionSize(34)
        table.horizontalHeader().setMinimumSectionSize(80)
        table.setMinimumHeight(max(190, 56 + len(row_headers) * 36))

        for row in range(len(row_headers)):
            for col in range(len(col_headers)):
                cell = QTableWidgetItem("")
                cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(row, col, cell)

        for i in range(min(len(row_headers), len(col_headers))):
            diagonal_item = table.item(i, i)
            diagonal_item.setText("1")
            diagonal_item.setFlags(diagonal_item.flags() & ~Qt.ItemFlag.ItemIsEditable)

        table.itemChanged.connect(lambda item, t=table: self.matrix_hucre_degisti(t, item))

        card_layout.addWidget(title)
        card_layout.addWidget(table)
        return card, table

    def matrix_hucre_degisti(self, table, item):
        if self.ahp_table_sync_in_progress or item is None:
            return

        row = item.row()
        col = item.column()

        if row == col:
            return

        value = self.ahp_deger_coz(item.text())
        if value is None:
            return

        reciprocal = 1.0 / value

        self.ahp_table_sync_in_progress = True
        try:
            self.table_hucre_yaz(table, row, col, self.ahp_deger_yaz(value))
            self.table_hucre_yaz(table, col, row, self.ahp_deger_yaz(reciprocal))
        finally:
            self.ahp_table_sync_in_progress = False

    def table_hucre_yaz(self, table, row, col, text):
        target = table.item(row, col)
        if target is None:
            target = QTableWidgetItem()
            target.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, col, target)
        target.setText(text)
        target.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

    def ahp_deger_coz(self, raw_text):
        text = raw_text.strip().replace(",", ".")
        if not text:
            return None

        try:
            if "/" in text:
                parts = text.split("/")
                if len(parts) != 2:
                    return None
                pay = float(parts[0].strip())
                payda = float(parts[1].strip())
                if payda == 0:
                    return None
                value = pay / payda
            else:
                value = float(text)
        except ValueError:
            return None

        if value <= 0:
            return None
        return value

    def ahp_deger_yaz(self, value):
        rounded_int = round(value)
        if abs(value - rounded_int) < 1e-7:
            return str(int(rounded_int))

        inverse = 1.0 / value
        inverse_int = round(inverse)
        if abs(inverse - inverse_int) < 1e-6 and inverse_int > 1:
            return f"1/{int(inverse_int)}"

        return f"{value:.6f}".rstrip("0").rstrip(".")

    def concept_screening_sayfasi_olustur(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(10)

        self.concept_screening_table = QTableWidget(0, 0)
        self.concept_screening_table.setObjectName("concept_screening_table")
        self.concept_screening_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.concept_screening_table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        self.concept_screening_table.verticalHeader().setDefaultSectionSize(34)
        self.concept_screening_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.concept_screening_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.concept_screening_table.setMinimumHeight(450)

        self.concept_screening_run_button = QPushButton("Calistir")
        self.concept_screening_run_button.setObjectName("run_action_button")
        self.concept_screening_run_button.clicked.connect(self.concept_screening_calistir_ve_profil_kaydet)

        action_row = QHBoxLayout()
        action_row.setContentsMargins(0, 0, 0, 0)
        action_row.setSpacing(6)
        action_row.addStretch()
        action_row.addWidget(self.concept_screening_run_button)

        layout.addWidget(self.concept_screening_table, 1)
        layout.addLayout(action_row)
        return page

    def concept_screening_tablosu_guncelle(self):
        if self.concept_screening_table is None:
            return

        concepts = self.bolum_isimlerini_al(self.konsept_state) if self.konsept_state else []
        criteria = self.bolum_isimlerini_al(self.kriter_state) if self.kriter_state else []
        structure_changed = (
            concepts != self.concept_screening_current_konseptler
            or criteria != self.concept_screening_current_kriterler
        )

        old_eval_values = {}
        if not structure_changed:
            for (kriter_adi, konsept_adi), combo in self.concept_screening_eval_combos.items():
                old_eval_values[(kriter_adi, konsept_adi)] = combo.currentText()

        old_continue_values = {}
        if not structure_changed:
            for konsept_adi, combo in self.concept_screening_continue_combos.items():
                old_continue_values[konsept_adi] = combo.currentText()

        self.concept_screening_eval_combos = {}
        self.concept_screening_continue_combos = {}
        self.concept_screening_current_kriterler = criteria
        self.concept_screening_current_konseptler = concepts

        table = self.concept_screening_table
        table.clear()

        if not concepts or not criteria:
            table.setRowCount(0)
            table.setColumnCount(0)
            return

        row_labels = criteria + self.concept_screening_static_rows
        criteria_count = len(criteria)
        row_count = len(row_labels)
        col_count = len(concepts)

        table.setRowCount(row_count)
        table.setColumnCount(col_count)
        table.setVerticalHeaderLabels(row_labels)
        table.setHorizontalHeaderLabels(concepts)

        continue_row = criteria_count + 5

        for row, kriter_adi in enumerate(criteria):
            for col, konsept_adi in enumerate(concepts):
                combo = QComboBox()
                combo.setObjectName("concept_screening_combo")
                combo.addItems(["+", "0", "-"])
                combo.setCurrentText(old_eval_values.get((kriter_adi, konsept_adi), "0"))
                combo.currentTextChanged.connect(self.concept_screening_hesapla)
                table.setCellWidget(row, col, combo)
                self.concept_screening_eval_combos[(kriter_adi, konsept_adi)] = combo

        for col, konsept_adi in enumerate(concepts):
            continue_combo = QComboBox()
            continue_combo.setObjectName("concept_screening_continue_combo")
            continue_combo.addItems(["Yes", "No", "Combine", "Revise"])
            continue_combo.setCurrentText(old_continue_values.get(konsept_adi, "Yes"))
            table.setCellWidget(continue_row, col, continue_combo)
            self.concept_screening_continue_combos[konsept_adi] = continue_combo

        for row in range(criteria_count, continue_row):
            for col in range(col_count):
                self.concept_screening_set_readonly_item(row, col, "0")

        self.concept_screening_hesapla()

    def concept_screening_set_readonly_item(self, row, col, text):
        if self.concept_screening_table is None:
            return

        item = self.concept_screening_table.item(row, col)
        if item is None:
            item = QTableWidgetItem()
            self.concept_screening_table.setItem(row, col, item)

        item.setText(text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)

    def concept_screening_hesapla(self):
        if self.concept_screening_table is None:
            return None

        concepts = self.concept_screening_current_konseptler
        criteria = self.concept_screening_current_kriterler
        if not concepts or not criteria:
            return None

        criteria_count = len(criteria)
        sum_plus_row = criteria_count
        sum_zero_row = criteria_count + 1
        sum_minus_row = criteria_count + 2
        net_score_row = criteria_count + 3
        rank_row = criteria_count + 4

        net_scores = []
        for col, konsept_adi in enumerate(concepts):
            plus_count = 0
            zero_count = 0
            minus_count = 0

            for kriter_adi in criteria:
                combo = self.concept_screening_eval_combos.get((kriter_adi, konsept_adi))
                if combo is None:
                    continue
                value = combo.currentText()
                if value == "+":
                    plus_count += 1
                elif value == "0":
                    zero_count += 1
                elif value == "-":
                    minus_count += 1

            net_score = plus_count - minus_count
            net_scores.append(net_score)

            self.concept_screening_set_readonly_item(sum_plus_row, col, str(plus_count))
            self.concept_screening_set_readonly_item(sum_zero_row, col, str(zero_count))
            self.concept_screening_set_readonly_item(sum_minus_row, col, str(minus_count))
            self.concept_screening_set_readonly_item(net_score_row, col, str(net_score))

        unique_scores = sorted(set(net_scores), reverse=True)
        rank_map = {score: index + 1 for index, score in enumerate(unique_scores)}
        for col, score in enumerate(net_scores):
            self.concept_screening_set_readonly_item(rank_row, col, str(rank_map[score]))

        plus_values = []
        zero_values = []
        minus_values = []
        for col in range(len(concepts)):
            plus_values.append(int(self.concept_screening_table.item(sum_plus_row, col).text()))
            zero_values.append(int(self.concept_screening_table.item(sum_zero_row, col).text()))
            minus_values.append(int(self.concept_screening_table.item(sum_minus_row, col).text()))

        ranks = [rank_map[score] for score in net_scores]
        return {
            "plus": plus_values,
            "zero": zero_values,
            "minus": minus_values,
            "net_scores": net_scores,
            "ranks": ranks,
        }

    def concept_screening_calistir_ve_profil_kaydet(self):
        result = self.concept_screening_hesapla()
        if result is None:
            QMessageBox.warning(
                self,
                "Eksik Veri",
                "Concept Screening icin once kriter ve konsept girin.",
            )
            return

        concepts = self.concept_screening_current_konseptler
        criteria = self.concept_screening_current_kriterler
        self.profil_kaydet(
            method="Screening",
            criteria=criteria,
            concepts=concepts,
            weights=[],
            scores=result["net_scores"],
            ranking=result["ranks"],
            details={
                "evaluations": {
                    kriter_adi: {
                        konsept_adi: (
                            self.concept_screening_eval_combos[(kriter_adi, konsept_adi)].currentText()
                            if (kriter_adi, konsept_adi) in self.concept_screening_eval_combos
                            else "0"
                        )
                        for konsept_adi in concepts
                    }
                    for kriter_adi in criteria
                },
                "sum_plus": result["plus"],
                "sum_zero": result["zero"],
                "sum_minus": result["minus"],
                "continue": {
                    name: combo.currentText()
                    for name, combo in self.concept_screening_continue_combos.items()
                },
            },
        )

    def concept_scoring_sayfasi_olustur(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(10)

        self.concept_scoring_pull_button = QPushButton("AHP'den Agirliklari Cek")
        self.concept_scoring_pull_button.setObjectName("concept_scoring_pull_button")
        self.concept_scoring_pull_button.clicked.connect(self.concept_scoring_ahpden_agirliklari_cek)
        self.concept_scoring_pull_button.setMinimumHeight(34)

        self.concept_scoring_table = QTableWidget(0, 0)
        self.concept_scoring_table.setObjectName("concept_scoring_table")
        self.concept_scoring_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.concept_scoring_table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        self.concept_scoring_table.verticalHeader().setDefaultSectionSize(34)
        self.concept_scoring_table.setEditTriggers(
            QTableWidget.EditTrigger.DoubleClicked
            | QTableWidget.EditTrigger.EditKeyPressed
            | QTableWidget.EditTrigger.AnyKeyPressed
        )
        self.concept_scoring_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.concept_scoring_table.itemChanged.connect(self.concept_scoring_hucre_degisti)

        self.concept_scoring_run_button = QPushButton("Calistir")
        self.concept_scoring_run_button.setObjectName("run_action_button")
        self.concept_scoring_run_button.clicked.connect(self.concept_scoring_calistir_ve_profil_kaydet)

        action_row = QHBoxLayout()
        action_row.setContentsMargins(0, 0, 0, 0)
        action_row.setSpacing(6)
        action_row.addStretch()
        action_row.addWidget(self.concept_scoring_pull_button)
        action_row.addWidget(self.concept_scoring_run_button)

        layout.addWidget(self.concept_scoring_table, 1)
        layout.addLayout(action_row)
        return page

    def concept_scoring_tablosu_guncelle(self):
        if self.concept_scoring_table is None:
            return

        concepts = self.bolum_isimlerini_al(self.konsept_state) if self.konsept_state else []
        criteria = self.bolum_isimlerini_al(self.kriter_state) if self.kriter_state else []
        structure_changed = (
            concepts != self.concept_scoring_current_konseptler
            or criteria != self.concept_scoring_current_kriterler
        )

        old_weights = {}
        old_ratings = {}
        if not structure_changed:
            for row, kriter_adi in enumerate(self.concept_scoring_current_kriterler):
                weight_item = self.concept_scoring_table.item(row, 0)
                old_weights[kriter_adi] = weight_item.text().strip() if weight_item else ""

                for concept_index, konsept_adi in enumerate(self.concept_scoring_current_konseptler):
                    rating_col = 1 + concept_index * 2
                    rating_item = self.concept_scoring_table.item(row, rating_col)
                    old_ratings[(kriter_adi, konsept_adi)] = rating_item.text().strip() if rating_item else ""

        old_continue = {}
        if not structure_changed:
            for konsept_adi, combo in self.concept_scoring_continue_combos.items():
                old_continue[konsept_adi] = combo.currentText()

        self.concept_scoring_current_kriterler = criteria
        self.concept_scoring_current_konseptler = concepts
        self.concept_scoring_continue_combos = {}

        table = self.concept_scoring_table
        table.blockSignals(True)
        self.concept_scoring_sync_in_progress = True
        table.clear()

        if not concepts or not criteria:
            table.setRowCount(0)
            table.setColumnCount(0)
            self.concept_scoring_sync_in_progress = False
            table.blockSignals(False)
            return

        criteria_count = len(criteria)
        total_row = criteria_count
        rank_row = criteria_count + 1
        continue_row = criteria_count + 2

        row_labels = criteria + self.concept_scoring_static_rows
        headers = ["Weight"]
        for concept in concepts:
            headers.append(f"{concept} - Rating")
            headers.append(f"{concept} - Weighted Score")

        table.setRowCount(len(row_labels))
        table.setColumnCount(len(headers))
        table.setVerticalHeaderLabels(row_labels)
        table.setHorizontalHeaderLabels(headers)

        for row, kriter_adi in enumerate(criteria):
            self.concept_scoring_set_item(row, 0, old_weights.get(kriter_adi, ""), editable=True)

            for concept_index, konsept_adi in enumerate(concepts):
                rating_col = 1 + concept_index * 2
                weighted_col = rating_col + 1

                self.concept_scoring_set_item(
                    row,
                    rating_col,
                    old_ratings.get((kriter_adi, konsept_adi), ""),
                    editable=True,
                )
                self.concept_scoring_set_item(row, weighted_col, "0", editable=False)

        for concept_index, konsept_adi in enumerate(concepts):
            rating_col = 1 + concept_index * 2
            weighted_col = rating_col + 1

            self.concept_scoring_set_item(total_row, rating_col, "", editable=False)
            self.concept_scoring_set_item(total_row, weighted_col, "0", editable=False)
            self.concept_scoring_set_item(rank_row, rating_col, "", editable=False)
            self.concept_scoring_set_item(rank_row, weighted_col, "0", editable=False)

            continue_combo = QComboBox()
            continue_combo.setObjectName("concept_scoring_continue_combo")
            continue_combo.addItems(["Yes", "No", "Develop"])
            continue_combo.setCurrentText(old_continue.get(konsept_adi, "Yes"))
            table.setCellWidget(continue_row, rating_col, continue_combo)
            self.concept_scoring_continue_combos[konsept_adi] = continue_combo

            self.concept_scoring_set_item(continue_row, weighted_col, "", editable=False)

        self.concept_scoring_set_item(total_row, 0, "", editable=False)
        self.concept_scoring_set_item(rank_row, 0, "", editable=False)
        self.concept_scoring_set_item(continue_row, 0, "", editable=False)

        self.concept_scoring_sync_in_progress = False
        table.blockSignals(False)
        self.concept_scoring_hesapla()

    def concept_scoring_set_item(self, row, col, text, editable):
        if self.concept_scoring_table is None:
            return

        item = self.concept_scoring_table.item(row, col)
        if item is None:
            item = QTableWidgetItem()
            self.concept_scoring_table.setItem(row, col, item)

        item.setText(text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        if editable:
            item.setFlags(
                Qt.ItemFlag.ItemIsEnabled
                | Qt.ItemFlag.ItemIsSelectable
                | Qt.ItemFlag.ItemIsEditable
            )
        else:
            item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)

    def concept_scoring_hucre_degisti(self, _item):
        if self.concept_scoring_sync_in_progress:
            return
        self.concept_scoring_hesapla()

    def concept_scoring_hesapla(self):
        if self.concept_scoring_table is None:
            return None

        concepts = self.concept_scoring_current_konseptler
        criteria = self.concept_scoring_current_kriterler
        if not concepts or not criteria:
            return None

        table = self.concept_scoring_table
        criteria_count = len(criteria)
        total_row = criteria_count
        rank_row = criteria_count + 1

        totals = []
        weighted_matrix = {}
        self.concept_scoring_sync_in_progress = True
        table.blockSignals(True)
        try:
            for concept_index, _konsept_adi in enumerate(concepts):
                rating_col = 1 + concept_index * 2
                weighted_col = rating_col + 1
                total_score = 0.0
                weighted_matrix[_konsept_adi] = []

                for row in range(criteria_count):
                    weight = self.concept_scoring_deger_al(row, 0)
                    rating = self.concept_scoring_deger_al(row, rating_col)
                    weighted = weight * rating
                    total_score += weighted
                    weighted_matrix[_konsept_adi].append(weighted)
                    self.concept_scoring_set_item(
                        row,
                        weighted_col,
                        self.ondalik_yaz(weighted, 6),
                        editable=False,
                    )

                totals.append(total_score)
                self.concept_scoring_set_item(
                    total_row,
                    weighted_col,
                    self.ondalik_yaz(total_score, 6),
                    editable=False,
                )
                self.concept_scoring_set_item(total_row, rating_col, "", editable=False)

            unique_totals = sorted(set(totals), reverse=True)
            rank_map = {score: idx + 1 for idx, score in enumerate(unique_totals)}
            for concept_index, total_score in enumerate(totals):
                rating_col = 1 + concept_index * 2
                weighted_col = rating_col + 1
                self.concept_scoring_set_item(rank_row, rating_col, "", editable=False)
                self.concept_scoring_set_item(
                    rank_row,
                    weighted_col,
                    str(rank_map[total_score]),
                    editable=False,
                )
        finally:
            table.blockSignals(False)
            self.concept_scoring_sync_in_progress = False

        unique_totals = sorted(set(totals), reverse=True)
        rank_map = {score: idx + 1 for idx, score in enumerate(unique_totals)}
        ranks = [rank_map[score] for score in totals]
        return {
            "totals": totals,
            "ranks": ranks,
            "weighted_matrix": weighted_matrix,
            "weights": [self.concept_scoring_deger_al(row, 0) for row in range(criteria_count)],
        }

    def concept_scoring_calistir_ve_profil_kaydet(self):
        result = self.concept_scoring_hesapla()
        if result is None:
            QMessageBox.warning(
                self,
                "Eksik Veri",
                "Concept Scoring icin once kriter ve konsept girin.",
            )
            return

        concepts = self.concept_scoring_current_konseptler
        criteria = self.concept_scoring_current_kriterler
        ratings = {}
        weight_inputs = {}
        rating_inputs = {}
        for row, kriter_adi in enumerate(criteria):
            ratings[kriter_adi] = []
            weight_item = self.concept_scoring_table.item(row, 0) if self.concept_scoring_table else None
            weight_inputs[kriter_adi] = weight_item.text().strip() if weight_item else ""
            rating_inputs[kriter_adi] = {}
            for concept_index, _konsept_adi in enumerate(concepts):
                rating_col = 1 + concept_index * 2
                ratings[kriter_adi].append(self.concept_scoring_deger_al(row, rating_col))
                rating_item = self.concept_scoring_table.item(row, rating_col) if self.concept_scoring_table else None
                rating_inputs[kriter_adi][_konsept_adi] = rating_item.text().strip() if rating_item else ""

        self.profil_kaydet(
            method="Scoring",
            criteria=criteria,
            concepts=concepts,
            weights=result["weights"],
            scores=result["totals"],
            ranking=result["ranks"],
            details={
                "ratings": ratings,
                "weight_inputs": weight_inputs,
                "rating_inputs": rating_inputs,
                "weighted_scores": result["weighted_matrix"],
                "continue": {
                    name: combo.currentText()
                    for name, combo in self.concept_scoring_continue_combos.items()
                },
            },
        )

    def concept_scoring_deger_al(self, row, col):
        if self.concept_scoring_table is None:
            return 0.0
        item = self.concept_scoring_table.item(row, col)
        text = item.text().strip() if item else ""
        if not text:
            return 0.0

        parsed = self.ahp_deger_coz(text)
        if parsed is not None:
            return parsed

        try:
            return float(text.replace(",", "."))
        except ValueError:
            return 0.0

    def concept_scoring_ahpden_agirliklari_cek(self):
        if self.last_ahp_criteria_weights is None:
            QMessageBox.warning(self, "AHP Gerekli", "Lutfen once AHP hesabini calistirin!")
            return

        if self.concept_scoring_table is None or not self.concept_scoring_current_kriterler:
            return

        matched = 0
        self.concept_scoring_sync_in_progress = True
        self.concept_scoring_table.blockSignals(True)
        try:
            for row, kriter_adi in enumerate(self.concept_scoring_current_kriterler):
                value = self.last_ahp_criteria_weights.get(kriter_adi)
                if value is None:
                    continue
                self.concept_scoring_set_item(
                    row,
                    0,
                    self.ondalik_yaz(value, 6),
                    editable=True,
                )
                matched += 1
        finally:
            self.concept_scoring_table.blockSignals(False)
            self.concept_scoring_sync_in_progress = False

        if matched == 0:
            QMessageBox.warning(
                self,
                "AHP Agirligi Bulunamadi",
                "AHP sonucunda mevcut kriterlerle eslesen agirlik bulunamadi.",
            )
            return
        self.concept_scoring_hesapla()

    def duyarlilik_analizi_sayfasi_olustur(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(10)

        self.sensitivity_toolbox = QToolBox()
        self.sensitivity_toolbox.setObjectName("sensitivity_toolbox")

        self.sensitivity_export_button = QPushButton("Excel'e Aktar")
        self.sensitivity_export_button.setObjectName("concept_scoring_pull_button")
        self.sensitivity_export_button.clicked.connect(self.sensitivity_excel_aktar)

        self.sensitivity_clear_button = QPushButton("Sifirla")
        self.sensitivity_clear_button.setObjectName("mini_action_button")
        self.sensitivity_clear_button.clicked.connect(self.tum_profilleri_sifirla_onayli)

        self.all_load_button = QPushButton("Yukle")
        self.all_load_button.setObjectName("mini_action_button")
        self.all_load_button.clicked.connect(self.tum_verileri_yukle)

        self.all_save_button = QPushButton("Kaydet")
        self.all_save_button.setObjectName("mini_action_button")
        self.all_save_button.clicked.connect(self.tum_verileri_kaydet)

        self.sensitivity_tables = {}
        self.sensitivity_column_profile_ids = {}
        for method in ("AHP", "TOPSIS", "Screening", "Scoring"):
            group = QFrame()
            group.setObjectName("sensitivity_method_group")
            group_layout = QVBoxLayout(group)
            group_layout.setContentsMargins(8, 8, 8, 8)
            group_layout.setSpacing(6)

            title = QLabel(method)
            title.setObjectName("side_table_title")

            table = QTableWidget(0, 0)
            table.setObjectName("sensitivity_table")
            table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
            table.verticalHeader().setDefaultSectionSize(30)
            table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
            table.setMinimumHeight(150)
            table.horizontalHeader().sectionDoubleClicked.connect(
                lambda section, m=method: self.sensitivity_profil_adini_degistir(m, section)
            )
            table.horizontalHeader().sectionClicked.connect(
                lambda section, m=method: self.sensitivity_profil_detayini_goster(m, section)
            )
            table.horizontalHeader().setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            table.horizontalHeader().customContextMenuRequested.connect(
                lambda pos, m=method: self.sensitivity_profil_menu_ac(m, pos)
            )
            table.cellClicked.connect(
                lambda row, col, m=method: self.sensitivity_profil_detayini_goster(m, col)
            )

            group_layout.addWidget(title)
            group_layout.addWidget(table)
            self.sensitivity_toolbox.addItem(group, method)
            self.sensitivity_tables[method] = table
            self.sensitivity_column_profile_ids[method] = []
        layout.addWidget(self.sensitivity_toolbox, 1)

        bottom_panel = QFrame()
        bottom_panel.setObjectName("sensitivity_bottom_panel")
        bottom_layout = QHBoxLayout(bottom_panel)
        bottom_layout.setContentsMargins(10, 10, 10, 10)
        bottom_layout.setSpacing(8)
        bottom_layout.addWidget(self.sensitivity_export_button)
        bottom_layout.addWidget(self.sensitivity_clear_button)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.all_load_button)
        bottom_layout.addWidget(self.all_save_button)

        layout.addWidget(bottom_panel, 0)

        return page

    def profil_kaydet(self, method, criteria, concepts, weights, scores, ranking, details):
        profile = {
            "id": str(uuid4()),
            "name": f"Profil {len(self.sensitivity_profiles) + 1}",
            "method": method,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "criteria": list(criteria),
            "concepts": list(concepts),
            "weights": list(weights),
            "scores": list(scores),
            "ranking": list(ranking),
            "details": details if isinstance(details, dict) else {},
        }
        self.sensitivity_profiles.append(profile)
        self.sensitivity_ui_guncelle()

    def sensitivity_ui_guncelle(self):
        current_concepts = self.bolum_isimlerini_al(self.konsept_state) if self.konsept_state else []
        method_profiles = {"AHP": [], "TOPSIS": [], "Screening": [], "Scoring": []}
        for profile in self.sensitivity_profiles:
            method = profile.get("method")
            if method in method_profiles:
                method_profiles[method].append(profile)

        for method, table in self.sensitivity_tables.items():
            profiles = method_profiles.get(method, [])
            self.sensitivity_column_profile_ids[method] = [p["id"] for p in profiles]
            table.clear()
            table.setRowCount(len(current_concepts))
            table.setColumnCount(len(profiles))
            table.setVerticalHeaderLabels(current_concepts)
            table.setHorizontalHeaderLabels([p.get("name", "Profil") for p in profiles])

            for col, profile in enumerate(profiles):
                concept_to_rank = {}
                for idx, concept_name in enumerate(profile.get("concepts", [])):
                    ranks = profile.get("ranking", [])
                    if idx < len(ranks):
                        concept_to_rank[concept_name] = ranks[idx]
                for row, concept_name in enumerate(current_concepts):
                    value = concept_to_rank.get(concept_name, "")
                    item = QTableWidgetItem(str(value) if value != "" else "")
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
                    table.setItem(row, col, item)

    def sensitivity_profil_bul(self, profile_id):
        for profile in self.sensitivity_profiles:
            if profile.get("id") == profile_id:
                return profile
        return None

    def sensitivity_profil_adini_degistir(self, method, section):
        profile_ids = self.sensitivity_column_profile_ids.get(method, [])
        if section < 0 or section >= len(profile_ids):
            return
        profile = self.sensitivity_profil_bul(profile_ids[section])
        if profile is None:
            return

        new_name, ok = QInputDialog.getText(
            self,
            "Profil Adini Degistir",
            "Yeni profil adi:",
            text=profile.get("name", ""),
        )
        if ok and new_name.strip():
            profile["name"] = new_name.strip()
            self.sensitivity_ui_guncelle()

    def sensitivity_profil_sil(self, profile_id):
        self.sensitivity_profiles = [p for p in self.sensitivity_profiles if p.get("id") != profile_id]
        self.sensitivity_ui_guncelle()

    def sensitivity_profil_menu_ac(self, method, pos):
        table = self.sensitivity_tables.get(method)
        if table is None:
            return
        header = table.horizontalHeader()
        col = header.logicalIndexAt(pos)
        profile_ids = self.sensitivity_column_profile_ids.get(method, [])
        if col < 0 or col >= len(profile_ids):
            return
        profile_id = profile_ids[col]

        menu = QMenu(self)
        delete_action = menu.addAction("Bu Profili Sil")
        chosen = menu.exec(header.mapToGlobal(pos))
        if chosen is delete_action:
            reply = QMessageBox.question(
                self,
                "Profil Sil",
                "Bu profil silinsin mi?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.sensitivity_profil_sil(profile_id)

    def sensitivity_table_item(self, value):
        text = "" if value is None else str(value)
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
        return item

    def sensitivity_table_olustur(self, row_count, col_count, headers=None, vertical_headers=None):
        table = QTableWidget(row_count, col_count)
        table.setObjectName("sensitivity_table")
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        table.verticalHeader().setDefaultSectionSize(30)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        if headers:
            table.setHorizontalHeaderLabels(headers)
        if vertical_headers:
            table.setVerticalHeaderLabels(vertical_headers)
        return table

    def sensitivity_profil_detayini_goster(self, method, col):
        profile_ids = self.sensitivity_column_profile_ids.get(method, [])
        if col < 0 or col >= len(profile_ids):
            return
        profile = self.sensitivity_profil_bul(profile_ids[col])
        if profile is None:
            return

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Profil Detayi - {profile.get('name', 'Profil')}")
        dialog.resize(900, 700)
        dialog_layout = QVBoxLayout(dialog)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(8)

        meta = QLabel(
            f"Profil: {profile.get('name', '')} | "
            f"Yontem: {profile.get('method', '')} | "
            f"Zaman: {profile.get('timestamp', '')}"
        )
        meta.setObjectName("page_subtitle")
        meta.setWordWrap(True)
        content_layout.addWidget(meta)

        criteria = profile.get("criteria", [])
        weights = profile.get("weights", [])
        concepts = profile.get("concepts", [])
        scores = profile.get("scores", [])
        ranks = profile.get("ranking", [])
        details = profile.get("details", {}) if isinstance(profile.get("details"), dict) else {}

        content_layout.addWidget(QLabel("Kriter Agirliklari"))
        weights_table = self.sensitivity_table_olustur(len(criteria), 2, ["Kriter", "Agirlik"])
        for row, kriter in enumerate(criteria):
            agirlik = weights[row] if row < len(weights) else ""
            weights_table.setItem(row, 0, self.sensitivity_table_item(kriter))
            weights_table.setItem(row, 1, self.sensitivity_table_item(agirlik))
        content_layout.addWidget(weights_table)

        content_layout.addWidget(QLabel("Konsept Skorlari"))
        scores_table = self.sensitivity_table_olustur(len(concepts), 3, ["Konsept", "Skor", "Rank"])
        for row, concept in enumerate(concepts):
            score = scores[row] if row < len(scores) else ""
            rank = ranks[row] if row < len(ranks) else ""
            scores_table.setItem(row, 0, self.sensitivity_table_item(concept))
            scores_table.setItem(row, 1, self.sensitivity_table_item(score))
            scores_table.setItem(row, 2, self.sensitivity_table_item(rank))
        content_layout.addWidget(scores_table)

        if method == "AHP":
            input_matrices = details.get("input_matrices", {})
            if isinstance(input_matrices, dict) and input_matrices:
                content_layout.addWidget(QLabel("AHP Giris Matrisleri"))
                for matrix_key, matrix_rows in input_matrices.items():
                    if matrix_key == "criteria":
                        matrix_title = "Kriter x Kriter"
                        headers = criteria
                    elif matrix_key.startswith("concept::"):
                        kriter_adi = matrix_key.split("::", 1)[1]
                        matrix_title = f"{kriter_adi} - Konsept x Konsept"
                        headers = concepts
                    else:
                        matrix_title = matrix_key
                        headers = []

                    content_layout.addWidget(QLabel(matrix_title))
                    row_count = len(matrix_rows) if isinstance(matrix_rows, list) else 0
                    col_count = row_count
                    matrix_table = self.sensitivity_table_olustur(
                        row_count,
                        col_count,
                        headers if len(headers) == col_count else None,
                        headers if len(headers) == row_count else None,
                    )
                    if isinstance(matrix_rows, list):
                        for r_idx, row_values in enumerate(matrix_rows):
                            if not isinstance(row_values, list):
                                continue
                            for c_idx in range(min(col_count, len(row_values))):
                                matrix_table.setItem(r_idx, c_idx, self.sensitivity_table_item(row_values[c_idx]))
                    content_layout.addWidget(matrix_table)

            consistency = details.get("consistency", {})
            if isinstance(consistency, dict) and consistency:
                content_layout.addWidget(QLabel("Tutarlilik"))
                consistency_headers = ["Matris", "n", "lambda", "CI", "RI", "CR", "OK"]
                consistency_table = self.sensitivity_table_olustur(
                    len(consistency), len(consistency_headers), consistency_headers
                )
                for row, (matrix_name, result) in enumerate(consistency.items()):
                    result = result if isinstance(result, dict) else {}
                    consistency_table.setItem(row, 0, self.sensitivity_table_item(matrix_name))
                    consistency_table.setItem(row, 1, self.sensitivity_table_item(result.get("n", "")))
                    consistency_table.setItem(row, 2, self.sensitivity_table_item(result.get("lambda_max", "")))
                    consistency_table.setItem(row, 3, self.sensitivity_table_item(result.get("ci", "")))
                    consistency_table.setItem(row, 4, self.sensitivity_table_item(result.get("ri", "")))
                    consistency_table.setItem(row, 5, self.sensitivity_table_item(result.get("cr", "")))
                    consistency_table.setItem(
                        row, 6, self.sensitivity_table_item("Evet" if result.get("ok") else "Hayir")
                    )
                content_layout.addWidget(consistency_table)

        elif method == "TOPSIS":
            input_matrix = details.get("input_matrix", {}) if isinstance(details.get("input_matrix"), dict) else {}
            criterion_types = (
                details.get("criterion_types", {}) if isinstance(details.get("criterion_types"), dict) else {}
            )
            weight_inputs = details.get("weight_inputs", {}) if isinstance(details.get("weight_inputs"), dict) else {}
            normalized_weight_inputs = (
                details.get("normalized_weight_inputs", {})
                if isinstance(details.get("normalized_weight_inputs"), dict)
                else {}
            )

            if input_matrix:
                content_layout.addWidget(QLabel("TOPSIS Giris Spreadsheet"))
                row_labels = concepts + ["Kriter Tipi"]
                matrix_table = self.sensitivity_table_olustur(len(row_labels), len(criteria), criteria, row_labels)
                for r_idx, concept in enumerate(concepts):
                    row_values = input_matrix.get(concept, {})
                    if not isinstance(row_values, dict):
                        continue
                    for c_idx, kriter in enumerate(criteria):
                        matrix_table.setItem(r_idx, c_idx, self.sensitivity_table_item(row_values.get(kriter, "")))
                type_row = len(concepts)
                for c_idx, kriter in enumerate(criteria):
                    matrix_table.setItem(
                        type_row,
                        c_idx,
                        self.sensitivity_table_item(criterion_types.get(kriter, "Profit")),
                    )
                content_layout.addWidget(matrix_table)

            content_layout.addWidget(QLabel("TOPSIS Agirlik Spreadsheet"))
            weights_sheet = self.sensitivity_table_olustur(
                len(criteria),
                3,
                ["Agirlik", "Normalize Agirlik", "Kriter Tipi"],
                criteria,
            )
            for row, kriter in enumerate(criteria):
                weight_v = weight_inputs.get(kriter, "")
                normalized_v = normalized_weight_inputs.get(
                    kriter, weights[row] if row < len(weights) else ""
                )
                type_v = criterion_types.get(kriter, "Profit")
                weights_sheet.setItem(row, 0, self.sensitivity_table_item(weight_v))
                weights_sheet.setItem(row, 1, self.sensitivity_table_item(normalized_v))
                weights_sheet.setItem(row, 2, self.sensitivity_table_item(type_v))
            content_layout.addWidget(weights_sheet)

        elif method == "Screening":
            evaluations = details.get("evaluations", {})
            if isinstance(evaluations, dict) and evaluations:
                content_layout.addWidget(QLabel("Screening Giris Spreadsheet"))
                eval_table = self.sensitivity_table_olustur(len(criteria), len(concepts), concepts, criteria)
                for r_idx, kriter in enumerate(criteria):
                    row_values = evaluations.get(kriter, {})
                    if not isinstance(row_values, dict):
                        continue
                    for c_idx, concept in enumerate(concepts):
                        eval_table.setItem(
                            r_idx,
                            c_idx,
                            self.sensitivity_table_item(row_values.get(concept, "")),
                        )
                content_layout.addWidget(eval_table)

            sum_plus = details.get("sum_plus", [])
            sum_zero = details.get("sum_zero", [])
            sum_minus = details.get("sum_minus", [])
            cont = details.get("continue", {}) if isinstance(details.get("continue"), dict) else {}
            row_labels = ["Sum +'s", "Sum 0's", "Sum -'s", "Net Score", "Rank", "Continue?"]
            screening_table = self.sensitivity_table_olustur(
                len(row_labels), len(concepts), concepts, row_labels
            )
            for col, concept in enumerate(concepts):
                plus_v = sum_plus[col] if col < len(sum_plus) else ""
                zero_v = sum_zero[col] if col < len(sum_zero) else ""
                minus_v = sum_minus[col] if col < len(sum_minus) else ""
                net_v = scores[col] if col < len(scores) else ""
                rank_v = ranks[col] if col < len(ranks) else ""
                cont_v = cont.get(concept, "")
                screening_table.setItem(0, col, self.sensitivity_table_item(plus_v))
                screening_table.setItem(1, col, self.sensitivity_table_item(zero_v))
                screening_table.setItem(2, col, self.sensitivity_table_item(minus_v))
                screening_table.setItem(3, col, self.sensitivity_table_item(net_v))
                screening_table.setItem(4, col, self.sensitivity_table_item(rank_v))
                screening_table.setItem(5, col, self.sensitivity_table_item(cont_v))
            content_layout.addWidget(QLabel("Screening Spreadsheet"))
            content_layout.addWidget(screening_table)

        elif method == "Scoring":
            ratings = details.get("ratings", {}) if isinstance(details.get("ratings"), dict) else {}
            rating_inputs = (
                details.get("rating_inputs", {}) if isinstance(details.get("rating_inputs"), dict) else {}
            )
            weight_inputs = (
                details.get("weight_inputs", {}) if isinstance(details.get("weight_inputs"), dict) else {}
            )
            weighted_scores = (
                details.get("weighted_scores", {}) if isinstance(details.get("weighted_scores"), dict) else {}
            )
            cont = details.get("continue", {}) if isinstance(details.get("continue"), dict) else {}
            headers = ["Weight"]
            for concept in concepts:
                headers.append(f"{concept} - Rating")
                headers.append(f"{concept} - Weighted Score")
            row_labels = criteria + ["Total Score", "Rank", "Continue?"]
            scoring_table = self.sensitivity_table_olustur(
                len(row_labels), len(headers), headers, row_labels
            )
            for row, kriter in enumerate(criteria):
                weight_v = weight_inputs.get(kriter, weights[row] if row < len(weights) else "")
                scoring_table.setItem(row, 0, self.sensitivity_table_item(weight_v))
                rating_values = ratings.get(kriter, [])
                if isinstance(rating_values, dict):
                    rating_values = [rating_values.get(c, "") for c in concepts]
                rating_input_values = rating_inputs.get(kriter, {})
                for c_idx, concept in enumerate(concepts):
                    rating_col = 1 + c_idx * 2
                    weighted_col = rating_col + 1
                    rating_v = rating_values[c_idx] if c_idx < len(rating_values) else ""
                    if isinstance(rating_input_values, dict):
                        rating_v = rating_input_values.get(concept, rating_v)
                    weighted_list = weighted_scores.get(concept, [])
                    weighted_v = weighted_list[row] if row < len(weighted_list) else ""
                    scoring_table.setItem(row, rating_col, self.sensitivity_table_item(rating_v))
                    scoring_table.setItem(row, weighted_col, self.sensitivity_table_item(weighted_v))

            total_row = len(criteria)
            rank_row = len(criteria) + 1
            continue_row = len(criteria) + 2
            for c_idx, concept in enumerate(concepts):
                rating_col = 1 + c_idx * 2
                weighted_col = rating_col + 1
                total_v = scores[c_idx] if c_idx < len(scores) else ""
                rank_v = ranks[c_idx] if c_idx < len(ranks) else ""
                cont_v = cont.get(concept, "")
                scoring_table.setItem(total_row, weighted_col, self.sensitivity_table_item(total_v))
                scoring_table.setItem(rank_row, weighted_col, self.sensitivity_table_item(rank_v))
                scoring_table.setItem(continue_row, rating_col, self.sensitivity_table_item(cont_v))
                scoring_table.setItem(total_row, rating_col, self.sensitivity_table_item(""))
                scoring_table.setItem(rank_row, rating_col, self.sensitivity_table_item(""))
            scoring_table.setItem(total_row, 0, self.sensitivity_table_item(""))
            scoring_table.setItem(rank_row, 0, self.sensitivity_table_item(""))
            scoring_table.setItem(continue_row, 0, self.sensitivity_table_item(""))

            content_layout.addWidget(QLabel("Scoring Spreadsheet"))
            content_layout.addWidget(scoring_table)

        else:
            if details:
                content_layout.addWidget(QLabel("Detaylar"))
                detail_table = self.sensitivity_table_olustur(len(details), 2, ["Alan", "Deger"])
                for row, (key, value) in enumerate(details.items()):
                    detail_table.setItem(row, 0, self.sensitivity_table_item(key))
                    detail_table.setItem(row, 1, self.sensitivity_table_item(value))
                content_layout.addWidget(detail_table)

        content_layout.addStretch()
        scroll.setWidget(content)
        dialog_layout.addWidget(scroll, 1)

        close_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        close_box.rejected.connect(dialog.reject)
        close_box.accepted.connect(dialog.accept)
        close_box.button(QDialogButtonBox.StandardButton.Close).clicked.connect(dialog.accept)
        dialog_layout.addWidget(close_box)
        dialog.exec()

    def tum_profilleri_sifirla_onayli(self):
        if not self.sensitivity_profiles:
            return
        reply = QMessageBox.question(
            self,
            "Tum Profilleri Sifirla",
            "Tum profiller kalici olarak silinsin mi?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.profil_listesini_temizle()

    def sensitivity_excel_aktar(self):
        if not self.sensitivity_profiles:
            QMessageBox.warning(self, "Profil Yok", "Aktarilacak profil bulunamadi.")
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Profilleri Excel'e Aktar",
            str(self.sensitivity_profiles_dir / "sensitivity_profiles.xlsx"),
            "Excel Files (*.xlsx)",
        )
        if not path:
            return
        if not path.lower().endswith(".xlsx"):
            path += ".xlsx"

        try:
            from openpyxl import Workbook
            from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
            from openpyxl.utils import get_column_letter
        except Exception as exc:
            QMessageBox.critical(self, "openpyxl Hatasi", f"openpyxl yuklenemedi.\n{exc}")
            return

        methods = ["AHP", "TOPSIS", "Screening", "Scoring"]
        profiles_by_method = {m: [p for p in self.sensitivity_profiles if p.get("method") == m] for m in methods}

        wb = Workbook()
        default_sheet = wb.active
        wb.remove(default_sheet)

        thin_side = Side(style="thin", color="D0D7DE")
        thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
        center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
        left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)

        title_fill = PatternFill(fill_type="solid", fgColor="1F4E78")
        header_fill = PatternFill(fill_type="solid", fgColor="2F75B5")
        matrix_fill = PatternFill(fill_type="solid", fgColor="EAF2FF")
        calc_fill = PatternFill(fill_type="solid", fgColor="EAF7EA")
        input_fill = PatternFill(fill_type="solid", fgColor="FFF9E6")

        title_font = Font(color="FFFFFF", bold=True)
        header_font = Font(color="FFFFFF", bold=True)
        normal_font = Font(color="0F172A")
        bold_font = Font(color="0F172A", bold=True)

        def style_range(ws, row_start, col_start, row_end, col_end, fill=None, font=None, align=center_align):
            if row_start > row_end or col_start > col_end:
                return
            for rr in range(row_start, row_end + 1):
                for cc in range(col_start, col_end + 1):
                    cell = ws.cell(row=rr, column=cc)
                    cell.border = thin_border
                    cell.alignment = align
                    if fill is not None:
                        cell.fill = fill
                    if font is not None:
                        cell.font = font

        def style_row(ws, row_idx, col_end, fill=None, font=None, align=center_align):
            style_range(ws, row_idx, 1, row_idx, max(col_end, 1), fill=fill, font=font, align=align)

        def autosize_sheet(ws, min_width=10, max_width=40):
            for col_idx in range(1, ws.max_column + 1):
                col_letter = get_column_letter(col_idx)
                max_len = 0
                for row_idx in range(1, ws.max_row + 1):
                    value = ws.cell(row=row_idx, column=col_idx).value
                    if value is None:
                        continue
                    max_len = max(max_len, len(str(value)))
                ws.column_dimensions[col_letter].width = max(min_width, min(max_width, max_len + 2))

        summary = wb.create_sheet("Ozet")
        summary.sheet_properties.tabColor = "1F4E78"
        concepts = self.bolum_isimlerini_al(self.konsept_state) if self.konsept_state else []
        summary.cell(row=1, column=1, value="Konsept")
        col = 2
        for method in methods:
            for profile in profiles_by_method[method]:
                summary.cell(row=1, column=col, value=f"{method} | {profile.get('name', 'Profil')}")
                col += 1
        style_row(summary, 1, max(1, col - 1), fill=header_fill, font=header_font)
        for row, concept in enumerate(concepts, start=2):
            summary.cell(row=row, column=1, value=concept)
            col = 2
            for method in methods:
                for profile in profiles_by_method[method]:
                    rank = ""
                    if concept in profile.get("concepts", []):
                        idx = profile["concepts"].index(concept)
                        ranks = profile.get("ranking", [])
                        if idx < len(ranks):
                            rank = ranks[idx]
                    summary.cell(row=row, column=col, value=rank)
                    col += 1
            style_row(summary, row, max(1, col - 1), fill=matrix_fill, font=normal_font)
        summary.freeze_panes = "B2"

        def write_basic_tables(ws, row_start, profile):
            r = row_start
            profile_title = f"{profile.get('name', 'Profil')} ({profile.get('timestamp', '')})"
            ws.cell(row=r, column=1, value=profile_title)
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
            style_row(ws, r, 7, fill=title_fill, font=title_font, align=left_align)
            r += 1
            ws.cell(row=r, column=1, value="Kriter")
            ws.cell(row=r, column=2, value="Agirlik")
            style_row(ws, r, 2, fill=header_fill, font=header_font)
            r += 1
            criteria = profile.get("criteria", [])
            weights = profile.get("weights", [])
            for i, kriter in enumerate(criteria):
                ws.cell(row=r, column=1, value=kriter)
                ws.cell(row=r, column=2, value=weights[i] if i < len(weights) else "")
                style_row(ws, r, 2, fill=input_fill, font=normal_font)
                r += 1
            ws.cell(row=r, column=1, value="Konsept")
            ws.cell(row=r, column=2, value="Skor")
            ws.cell(row=r, column=3, value="Rank")
            style_row(ws, r, 3, fill=header_fill, font=header_font)
            r += 1
            concepts_local = profile.get("concepts", [])
            scores_local = profile.get("scores", [])
            ranks_local = profile.get("ranking", [])
            for i, concept in enumerate(concepts_local):
                ws.cell(row=r, column=1, value=concept)
                ws.cell(row=r, column=2, value=scores_local[i] if i < len(scores_local) else "")
                ws.cell(row=r, column=3, value=ranks_local[i] if i < len(ranks_local) else "")
                style_row(ws, r, 3, fill=calc_fill, font=normal_font)
                r += 1
            return r + 1

        def create_detail_sheet(sheet_name, method):
            profiles = profiles_by_method[method]
            if not profiles:
                return
            ws = wb.create_sheet(sheet_name)
            ws.sheet_properties.tabColor = "2F75B5"
            r = 1
            for profile in profiles:
                r = write_basic_tables(ws, r, profile)
                details = profile.get("details", {}) if isinstance(profile.get("details"), dict) else {}

                if method == "AHP":
                    input_matrices = details.get("input_matrices", {})
                    if isinstance(input_matrices, dict) and input_matrices:
                        ws.cell(row=r, column=1, value="AHP Giris Matrisleri")
                        style_row(ws, r, 7, fill=title_fill, font=title_font, align=left_align)
                        r += 1
                        for matrix_key, matrix_rows in input_matrices.items():
                            if matrix_key == "criteria":
                                matrix_title = "Kriter x Kriter"
                                headers = profile.get("criteria", [])
                            elif matrix_key.startswith("concept::"):
                                kriter_adi = matrix_key.split("::", 1)[1]
                                matrix_title = f"{kriter_adi} - Konsept x Konsept"
                                headers = profile.get("concepts", [])
                            else:
                                matrix_title = matrix_key
                                headers = []

                            ws.cell(row=r, column=1, value=matrix_title)
                            style_row(ws, r, max(2, len(headers) + 1), fill=header_fill, font=header_font, align=left_align)
                            r += 1
                            ws.cell(row=r, column=1, value="")
                            for c_idx, header in enumerate(headers, start=2):
                                ws.cell(row=r, column=c_idx, value=header)
                            style_row(ws, r, max(2, len(headers) + 1), fill=header_fill, font=header_font)
                            r += 1
                            if isinstance(matrix_rows, list):
                                for row_idx, row_values in enumerate(matrix_rows):
                                    row_header = headers[row_idx] if row_idx < len(headers) else str(row_idx + 1)
                                    ws.cell(row=r, column=1, value=row_header)
                                    if isinstance(row_values, list):
                                        for c_idx, value in enumerate(row_values, start=2):
                                            ws.cell(row=r, column=c_idx, value=value)
                                    style_row(ws, r, max(2, len(headers) + 1), fill=matrix_fill, font=normal_font)
                                    r += 1
                            r += 1

                    consistency = details.get("consistency", {})
                    if isinstance(consistency, dict) and consistency:
                        ws.cell(row=r, column=1, value="Tutarlilik")
                        style_row(ws, r, 7, fill=title_fill, font=title_font, align=left_align)
                        r += 1
                        ws.cell(row=r, column=1, value="Matris")
                        ws.cell(row=r, column=2, value="n")
                        ws.cell(row=r, column=3, value="lambda")
                        ws.cell(row=r, column=4, value="CI")
                        ws.cell(row=r, column=5, value="RI")
                        ws.cell(row=r, column=6, value="CR")
                        ws.cell(row=r, column=7, value="OK")
                        style_row(ws, r, 7, fill=header_fill, font=header_font)
                        r += 1
                        for matrix_name, result in consistency.items():
                            result = result if isinstance(result, dict) else {}
                            ws.cell(row=r, column=1, value=matrix_name)
                            ws.cell(row=r, column=2, value=result.get("n", ""))
                            ws.cell(row=r, column=3, value=result.get("lambda_max", ""))
                            ws.cell(row=r, column=4, value=result.get("ci", ""))
                            ws.cell(row=r, column=5, value=result.get("ri", ""))
                            ws.cell(row=r, column=6, value=result.get("cr", ""))
                            ws.cell(row=r, column=7, value="Evet" if result.get("ok") else "Hayir")
                            style_row(ws, r, 7, fill=calc_fill, font=normal_font)
                            r += 1

                elif method == "TOPSIS":
                    concepts_local = profile.get("concepts", [])
                    criteria_local = profile.get("criteria", [])
                    input_matrix = (
                        details.get("input_matrix", {}) if isinstance(details.get("input_matrix"), dict) else {}
                    )
                    criterion_types = (
                        details.get("criterion_types", {}) if isinstance(details.get("criterion_types"), dict) else {}
                    )
                    weight_inputs = (
                        details.get("weight_inputs", {}) if isinstance(details.get("weight_inputs"), dict) else {}
                    )
                    normalized_weight_inputs = (
                        details.get("normalized_weight_inputs", {})
                        if isinstance(details.get("normalized_weight_inputs"), dict)
                        else {}
                    )

                    if input_matrix:
                        ws.cell(row=r, column=1, value="TOPSIS Giris Spreadsheet")
                        style_row(ws, r, max(2, len(criteria_local) + 1), fill=title_fill, font=title_font, align=left_align)
                        r += 1
                        ws.cell(row=r, column=1, value="Konsept")
                        for c_idx, kriter in enumerate(criteria_local, start=2):
                            ws.cell(row=r, column=c_idx, value=kriter)
                        style_row(ws, r, max(2, len(criteria_local) + 1), fill=header_fill, font=header_font)
                        r += 1
                        for concept in concepts_local:
                            ws.cell(row=r, column=1, value=concept)
                            row_values = input_matrix.get(concept, {})
                            if isinstance(row_values, dict):
                                for c_idx, kriter in enumerate(criteria_local, start=2):
                                    ws.cell(row=r, column=c_idx, value=row_values.get(kriter, ""))
                            style_row(ws, r, max(2, len(criteria_local) + 1), fill=input_fill, font=normal_font)
                            r += 1

                        ws.cell(row=r, column=1, value="Kriter Tipi")
                        for c_idx, kriter in enumerate(criteria_local, start=2):
                            ws.cell(row=r, column=c_idx, value=criterion_types.get(kriter, "Profit"))
                        style_row(ws, r, max(2, len(criteria_local) + 1), fill=matrix_fill, font=normal_font)
                        r += 2

                    ws.cell(row=r, column=1, value="TOPSIS Agirlik Spreadsheet")
                    style_row(ws, r, 4, fill=title_fill, font=title_font, align=left_align)
                    r += 1
                    ws.cell(row=r, column=1, value="Kriter")
                    ws.cell(row=r, column=2, value="Agirlik")
                    ws.cell(row=r, column=3, value="Normalize Agirlik")
                    ws.cell(row=r, column=4, value="Kriter Tipi")
                    style_row(ws, r, 4, fill=header_fill, font=header_font)
                    r += 1
                    weights_local = profile.get("weights", [])
                    for row_idx, kriter in enumerate(criteria_local):
                        ws.cell(row=r, column=1, value=kriter)
                        ws.cell(row=r, column=2, value=weight_inputs.get(kriter, ""))
                        ws.cell(
                            row=r,
                            column=3,
                            value=normalized_weight_inputs.get(
                                kriter,
                                weights_local[row_idx] if row_idx < len(weights_local) else "",
                            ),
                        )
                        ws.cell(row=r, column=4, value=criterion_types.get(kriter, "Profit"))
                        style_row(ws, r, 4, fill=input_fill, font=normal_font)
                        r += 1

                elif method == "Screening":
                    concepts_local = profile.get("concepts", [])
                    criteria_local = profile.get("criteria", [])
                    evaluations = details.get("evaluations", {})
                    plus_values = details.get("sum_plus", [])
                    zero_values = details.get("sum_zero", [])
                    minus_values = details.get("sum_minus", [])
                    net_values = profile.get("scores", [])
                    rank_values = profile.get("ranking", [])
                    continue_map = details.get("continue", {}) if isinstance(details.get("continue"), dict) else {}

                    if isinstance(evaluations, dict) and evaluations:
                        ws.cell(row=r, column=1, value="Screening Giris Spreadsheet")
                        style_row(ws, r, max(2, len(concepts_local) + 1), fill=title_fill, font=title_font, align=left_align)
                        r += 1
                        ws.cell(row=r, column=1, value="Kriter")
                        for c_idx, concept in enumerate(concepts_local, start=2):
                            ws.cell(row=r, column=c_idx, value=concept)
                        style_row(ws, r, max(2, len(concepts_local) + 1), fill=header_fill, font=header_font)
                        r += 1
                        for kriter in criteria_local:
                            ws.cell(row=r, column=1, value=kriter)
                            row_values = evaluations.get(kriter, {})
                            if isinstance(row_values, dict):
                                for c_idx, concept in enumerate(concepts_local, start=2):
                                    ws.cell(row=r, column=c_idx, value=row_values.get(concept, ""))
                            style_row(ws, r, max(2, len(concepts_local) + 1), fill=input_fill, font=normal_font)
                            r += 1
                        r += 1

                    ws.cell(row=r, column=1, value="Screening Spreadsheet")
                    style_row(ws, r, max(2, len(concepts_local) + 1), fill=title_fill, font=title_font, align=left_align)
                    r += 1
                    ws.cell(row=r, column=1, value="Metric")
                    for c_idx, concept in enumerate(concepts_local, start=2):
                        ws.cell(row=r, column=c_idx, value=concept)
                    style_row(ws, r, max(2, len(concepts_local) + 1), fill=header_fill, font=header_font)
                    r += 1

                    metric_rows = [
                        ("Sum +'s", plus_values),
                        ("Sum 0's", zero_values),
                        ("Sum -'s", minus_values),
                        ("Net Score", net_values),
                        ("Rank", rank_values),
                    ]
                    for metric_name, values in metric_rows:
                        ws.cell(row=r, column=1, value=metric_name)
                        for c_idx in range(len(concepts_local)):
                            value = values[c_idx] if c_idx < len(values) else ""
                            ws.cell(row=r, column=2 + c_idx, value=value)
                        style_row(ws, r, max(2, len(concepts_local) + 1), fill=calc_fill, font=normal_font)
                        r += 1

                    ws.cell(row=r, column=1, value="Continue?")
                    for c_idx, concept in enumerate(concepts_local):
                        ws.cell(row=r, column=2 + c_idx, value=continue_map.get(concept, ""))
                    style_row(ws, r, max(2, len(concepts_local) + 1), fill=input_fill, font=normal_font)
                    r += 1

                elif method == "Scoring":
                    criteria_local = profile.get("criteria", [])
                    concepts_local = profile.get("concepts", [])
                    weights_local = profile.get("weights", [])
                    totals = profile.get("scores", [])
                    rank_values = profile.get("ranking", [])
                    ratings = details.get("ratings", {}) if isinstance(details.get("ratings"), dict) else {}
                    rating_inputs = (
                        details.get("rating_inputs", {}) if isinstance(details.get("rating_inputs"), dict) else {}
                    )
                    weight_inputs = (
                        details.get("weight_inputs", {}) if isinstance(details.get("weight_inputs"), dict) else {}
                    )
                    weighted_scores = (
                        details.get("weighted_scores", {}) if isinstance(details.get("weighted_scores"), dict) else {}
                    )
                    continue_map = details.get("continue", {}) if isinstance(details.get("continue"), dict) else {}

                    ws.cell(row=r, column=1, value="Scoring Spreadsheet")
                    style_row(ws, r, max(2, 2 + len(concepts_local) * 2), fill=title_fill, font=title_font, align=left_align)
                    r += 1
                    ws.cell(row=r, column=1, value="Kriter")
                    ws.cell(row=r, column=2, value="Weight")
                    c = 3
                    for concept in concepts_local:
                        ws.cell(row=r, column=c, value=f"{concept} - Rating")
                        ws.cell(row=r, column=c + 1, value=f"{concept} - Weighted Score")
                        c += 2
                    style_row(ws, r, max(2, 2 + len(concepts_local) * 2), fill=header_fill, font=header_font)
                    r += 1

                    for row_idx, kriter in enumerate(criteria_local):
                        ws.cell(row=r, column=1, value=kriter)
                        weight_v = weight_inputs.get(
                            kriter,
                            weights_local[row_idx] if row_idx < len(weights_local) else "",
                        )
                        ws.cell(row=r, column=2, value=weight_v)
                        rating_values = ratings.get(kriter, [])
                        if isinstance(rating_values, dict):
                            rating_values = [rating_values.get(c_name, "") for c_name in concepts_local]
                        rating_input_values = rating_inputs.get(kriter, {})
                        c = 3
                        for c_idx, concept in enumerate(concepts_local):
                            rating_v = rating_values[c_idx] if c_idx < len(rating_values) else ""
                            if isinstance(rating_input_values, dict):
                                rating_v = rating_input_values.get(concept, rating_v)
                            weighted_list = weighted_scores.get(concept, [])
                            weighted_v = weighted_list[row_idx] if row_idx < len(weighted_list) else ""
                            ws.cell(row=r, column=c, value=rating_v)
                            ws.cell(row=r, column=c + 1, value=weighted_v)
                            c += 2
                        style_row(ws, r, max(2, 2 + len(concepts_local) * 2), fill=matrix_fill, font=normal_font)
                        r += 1

                    ws.cell(row=r, column=1, value="Total Score")
                    c = 3
                    for c_idx in range(len(concepts_local)):
                        ws.cell(row=r, column=c, value="")
                        ws.cell(row=r, column=c + 1, value=totals[c_idx] if c_idx < len(totals) else "")
                        c += 2
                    style_row(ws, r, max(2, 2 + len(concepts_local) * 2), fill=calc_fill, font=bold_font)
                    r += 1

                    ws.cell(row=r, column=1, value="Rank")
                    c = 3
                    for c_idx in range(len(concepts_local)):
                        ws.cell(row=r, column=c, value="")
                        ws.cell(row=r, column=c + 1, value=rank_values[c_idx] if c_idx < len(rank_values) else "")
                        c += 2
                    style_row(ws, r, max(2, 2 + len(concepts_local) * 2), fill=calc_fill, font=bold_font)
                    r += 1

                    ws.cell(row=r, column=1, value="Continue?")
                    c = 3
                    for concept in concepts_local:
                        ws.cell(row=r, column=c, value=continue_map.get(concept, ""))
                        ws.cell(row=r, column=c + 1, value="")
                        c += 2
                    style_row(ws, r, max(2, 2 + len(concepts_local) * 2), fill=input_fill, font=normal_font)
                    r += 1

                elif details:
                    ws.cell(row=r, column=1, value="Detaylar")
                    style_row(ws, r, 2, fill=title_fill, font=title_font, align=left_align)
                    r += 1
                    ws.cell(row=r, column=1, value="Alan")
                    ws.cell(row=r, column=2, value="Deger")
                    style_row(ws, r, 2, fill=header_fill, font=header_font)
                    r += 1
                    for key, value in details.items():
                        ws.cell(row=r, column=1, value=key)
                        ws.cell(row=r, column=2, value=str(value))
                        style_row(ws, r, 2, fill=matrix_fill, font=normal_font)
                        r += 1

                r += 2

        create_detail_sheet("AHP Detay", "AHP")
        create_detail_sheet("TOPSIS Detay", "TOPSIS")
        create_detail_sheet("Screening Detay", "Screening")
        create_detail_sheet("Scoring Detay", "Scoring")

        for ws in wb.worksheets:
            autosize_sheet(ws)

        try:
            wb.save(path)
        except Exception as exc:
            QMessageBox.critical(self, "Excel Kayit Hatasi", f"Dosya kaydedilemedi.\n{exc}")

    def topsis_verilerini_topla(self):
        matrix = {}
        weights = {}
        criterion_types = {}
        if self.topsis_table is None:
            return {"matrix": matrix, "weights": weights, "criterion_types": criterion_types}

        for row, concept_name in enumerate(self.topsis_current_konseptler):
            matrix[concept_name] = {}
            for col, kriter_adi in enumerate(self.topsis_current_kriterler):
                item = self.topsis_table.item(row, col)
                matrix[concept_name][kriter_adi] = item.text().strip() if item else ""

        if self.topsis_weights_table is not None:
            for row, kriter_adi in enumerate(self.topsis_current_kriterler):
                item = self.topsis_weights_table.item(row, 0)
                weights[kriter_adi] = item.text().strip() if item else ""

        criterion_types = self.topsis_kriter_tiplerini_al()
        return {"matrix": matrix, "weights": weights, "criterion_types": criterion_types}

    def topsis_verilerini_uygula(self, data):
        if not isinstance(data, dict) or self.topsis_table is None:
            return

        matrix = data.get("matrix", {})
        weights = data.get("weights", {})
        criterion_types = data.get("criterion_types", {})
        if not isinstance(matrix, dict):
            matrix = {}
        if not isinstance(weights, dict):
            weights = {}
        if not isinstance(criterion_types, dict):
            criterion_types = {}

        self.topsis_table.blockSignals(True)
        self.topsis_table_sync_in_progress = True
        try:
            for row, concept_name in enumerate(self.topsis_current_konseptler):
                row_values = matrix.get(concept_name, {})
                if not isinstance(row_values, dict):
                    continue
                for col, kriter_adi in enumerate(self.topsis_current_kriterler):
                    value = row_values.get(kriter_adi)
                    if value is not None:
                        self.topsis_set_item(row, col, str(value))
        finally:
            self.topsis_table_sync_in_progress = False
            self.topsis_table.blockSignals(False)

        if self.topsis_weights_table is not None:
            self.topsis_weights_table.blockSignals(True)
            self.topsis_weight_sync_in_progress = True
            try:
                for row, kriter_adi in enumerate(self.topsis_current_kriterler):
                    value = weights.get(kriter_adi)
                    if value is not None:
                        self.topsis_agirlik_set_item(row, 0, str(value), editable=True)
            finally:
                self.topsis_weight_sync_in_progress = False
                self.topsis_weights_table.blockSignals(False)

        self.topsis_table_sync_in_progress = True
        try:
            for kriter_adi in self.topsis_current_kriterler:
                combo = self.topsis_criterion_type_combos.get(kriter_adi)
                value = criterion_types.get(kriter_adi)
                if combo is not None and value in {"Cost", "Profit"}:
                    idx = combo.findText(value)
                    if idx >= 0:
                        combo.setCurrentIndex(idx)
        finally:
            self.topsis_table_sync_in_progress = False

        self.topsis_agirliklari_normallestir()
        self.topsis_hesabi_calistir(profil_kaydet=False, show_errors=False)

    def concept_screening_verilerini_topla(self):
        evaluations = {}
        for kriter_adi in self.concept_screening_current_kriterler:
            evaluations[kriter_adi] = {}
            for konsept_adi in self.concept_screening_current_konseptler:
                combo = self.concept_screening_eval_combos.get((kriter_adi, konsept_adi))
                evaluations[kriter_adi][konsept_adi] = combo.currentText() if combo else "0"

        continue_values = {}
        for konsept_adi in self.concept_screening_current_konseptler:
            combo = self.concept_screening_continue_combos.get(konsept_adi)
            continue_values[konsept_adi] = combo.currentText() if combo else "Yes"

        return {"evaluations": evaluations, "continue": continue_values}

    def concept_screening_verilerini_uygula(self, data):
        if not isinstance(data, dict):
            return

        evaluations = data.get("evaluations", {})
        continue_values = data.get("continue", {})

        if isinstance(evaluations, dict):
            for kriter_adi in self.concept_screening_current_kriterler:
                row = evaluations.get(kriter_adi, {})
                if not isinstance(row, dict):
                    continue
                for konsept_adi in self.concept_screening_current_konseptler:
                    combo = self.concept_screening_eval_combos.get((kriter_adi, konsept_adi))
                    value = row.get(konsept_adi)
                    if combo is not None and value in {"+", "0", "-"}:
                        combo.setCurrentText(value)

        if isinstance(continue_values, dict):
            for konsept_adi in self.concept_screening_current_konseptler:
                combo = self.concept_screening_continue_combos.get(konsept_adi)
                value = continue_values.get(konsept_adi)
                if combo is not None and isinstance(value, str):
                    idx = combo.findText(value)
                    if idx >= 0:
                        combo.setCurrentIndex(idx)

        self.concept_screening_hesapla()

    def concept_scoring_verilerini_topla(self):
        weights = {}
        ratings = {}

        for row, kriter_adi in enumerate(self.concept_scoring_current_kriterler):
            weight_item = self.concept_scoring_table.item(row, 0) if self.concept_scoring_table else None
            weights[kriter_adi] = weight_item.text().strip() if weight_item else ""

            ratings[kriter_adi] = {}
            for concept_index, konsept_adi in enumerate(self.concept_scoring_current_konseptler):
                rating_col = 1 + concept_index * 2
                rating_item = self.concept_scoring_table.item(row, rating_col) if self.concept_scoring_table else None
                ratings[kriter_adi][konsept_adi] = rating_item.text().strip() if rating_item else ""

        continue_values = {}
        for konsept_adi in self.concept_scoring_current_konseptler:
            combo = self.concept_scoring_continue_combos.get(konsept_adi)
            continue_values[konsept_adi] = combo.currentText() if combo else "Yes"

        return {"weights": weights, "ratings": ratings, "continue": continue_values}

    def concept_scoring_verilerini_uygula(self, data):
        if not isinstance(data, dict) or self.concept_scoring_table is None:
            return

        weights = data.get("weights", {})
        ratings = data.get("ratings", {})
        continue_values = data.get("continue", {})

        table = self.concept_scoring_table
        table.blockSignals(True)
        self.concept_scoring_sync_in_progress = True
        try:
            if isinstance(weights, dict):
                for row, kriter_adi in enumerate(self.concept_scoring_current_kriterler):
                    value = weights.get(kriter_adi)
                    if value is not None:
                        self.concept_scoring_set_item(row, 0, str(value), editable=True)

            if isinstance(ratings, dict):
                for row, kriter_adi in enumerate(self.concept_scoring_current_kriterler):
                    row_values = ratings.get(kriter_adi, {})
                    if not isinstance(row_values, dict):
                        continue
                    for concept_index, konsept_adi in enumerate(self.concept_scoring_current_konseptler):
                        value = row_values.get(konsept_adi)
                        if value is None:
                            continue
                        rating_col = 1 + concept_index * 2
                        self.concept_scoring_set_item(row, rating_col, str(value), editable=True)

            if isinstance(continue_values, dict):
                for konsept_adi in self.concept_scoring_current_konseptler:
                    combo = self.concept_scoring_continue_combos.get(konsept_adi)
                    value = continue_values.get(konsept_adi)
                    if combo is not None and isinstance(value, str):
                        idx = combo.findText(value)
                        if idx >= 0:
                            combo.setCurrentIndex(idx)
        finally:
            self.concept_scoring_sync_in_progress = False
            table.blockSignals(False)

        self.concept_scoring_hesapla()

    def tum_verileri_kaydet(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Tum Sayfalari Kaydet",
            str(self.all_saves_dir / "tum_sayfalar.json"),
            "JSON Files (*.json)",
        )
        if not path:
            return

        if not path.lower().endswith(".json"):
            path = path + ".json"

        payload = {
            "konseptler": self.bolum_isimlerini_al(self.konsept_state),
            "kriterler": self.bolum_isimlerini_al(self.kriter_state),
            "ahp": {
                "matrisler": self.ahp_matrislerini_topla(),
                "criteria_weights": self.last_ahp_criteria_weights,
            },
            "topsis": self.topsis_verilerini_topla(),
            "concept_screening": self.concept_screening_verilerini_topla(),
            "concept_scoring": self.concept_scoring_verilerini_topla(),
            "sensitivity_profiles": self.sensitivity_profiles,
        }

        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
        except Exception as exc:
            QMessageBox.critical(self, "Kaydetme Hatasi", f"Tum veri kaydedilemedi.\n{exc}")

    def tum_verileri_yukle(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Tum Sayfalari Yukle",
            str(self.all_saves_dir),
            "JSON Files (*.json)",
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                payload = json.load(file)
        except Exception as exc:
            QMessageBox.critical(self, "Yukleme Hatasi", f"Tum veri dosyasi okunamadi.\n{exc}")
            return

        konseptler = payload.get("konseptler", [])
        kriterler = payload.get("kriterler", [])
        if not isinstance(konseptler, list) or not isinstance(kriterler, list):
            QMessageBox.warning(
                self,
                "Gecersiz JSON",
                "JSON formati gecersiz. 'konseptler' ve 'kriterler' list olmalidir.",
            )
            return

        self.anasayfa_verilerini_uygula(konseptler, kriterler)

        ahp_data = payload.get("ahp", {})
        ahp_hesabi_calisti = False
        if isinstance(ahp_data, dict):
            matrisler = ahp_data.get("matrisler", {})
            if isinstance(matrisler, dict):
                self.ahp_matrislerini_uygula(matrisler)
                if matrisler:
                    self.ahp_hesabi_calistir(profil_kaydet=False)
                    ahp_hesabi_calisti = True

            criteria_weights = ahp_data.get("criteria_weights")
            if isinstance(criteria_weights, dict):
                parsed_weights = {}
                for key, value in criteria_weights.items():
                    try:
                        parsed_weights[str(key)] = float(value)
                    except (TypeError, ValueError):
                        continue
                self.last_ahp_criteria_weights = parsed_weights if parsed_weights else None
                if self.last_ahp_criteria_weights and not ahp_hesabi_calisti:
                    kriterler = self.bolum_isimlerini_al(self.kriter_state)
                    self.criteria_weights_table.setRowCount(len(kriterler))
                    for row, kriter_adi in enumerate(kriterler):
                        self.criteria_weights_table.setItem(row, 0, QTableWidgetItem(kriter_adi))
                        agirlik = self.last_ahp_criteria_weights.get(kriter_adi)
                        agirlik_yazi = self.ondalik_yaz(agirlik, 6) if agirlik is not None else ""
                        self.criteria_weights_table.setItem(row, 1, QTableWidgetItem(agirlik_yazi))

        self.topsis_verilerini_uygula(payload.get("topsis", {}))
        self.concept_screening_verilerini_uygula(payload.get("concept_screening", {}))
        self.concept_scoring_verilerini_uygula(payload.get("concept_scoring", {}))

        loaded_profiles = payload.get("sensitivity_profiles", [])
        if isinstance(loaded_profiles, list):
            sanitized_profiles = []
            for profile in loaded_profiles:
                if not isinstance(profile, dict):
                    continue
                method = profile.get("method")
                if method not in {"AHP", "TOPSIS", "Screening", "Scoring"}:
                    continue
                sanitized_profiles.append(profile)
            self.sensitivity_profiles = sanitized_profiles
            self.sensitivity_ui_guncelle()

    def baslik_sayfasi_olustur(self, title_text):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel(title_text)
        title.setObjectName("page_title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()
        layout.addWidget(title)
        layout.addStretch()
        return page

    def bos_sayfa_olustur(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addStretch()
        return page

    def sayfa_degistir(self, index):
        self.stacked_widget.setCurrentIndex(index)
        for idx, button in enumerate(self.nav_buttons):
            button.setChecked(idx == index)
        if index == 2:
            self.topsis_tablosu_guncelle()
        if index == 3:
            self.concept_screening_tablosu_guncelle()
        if index == 4:
            self.concept_scoring_tablosu_guncelle()
        if index == 5:
            self.sensitivity_ui_guncelle()

    def stilleri_uygula(self):
        self.setStyleSheet(
            """
            QWidget {
                background: #0f1115;
                color: #e7e7e7;
                font-size: 12px;
                font-family: "Segoe UI";
            }

            #top_bar {
                background: #0f1115;
                border-bottom: 1px solid #1c1f26;
            }

            #nav_button {
                min-width: 124px;
                padding: 8px 14px;
                background: #1b2440;
                border: 1px solid #2a3558;
                border-radius: 12px;
                color: #e7e7e7;
                font-size: 12px;
                font-weight: 600;
            }

            #nav_button:hover {
                background: #223057;
            }

            #nav_button:checked {
                background: #2a375a;
                border: 1px solid #3a4b7a;
                color: #ffffff;
            }

            #page_stack {
                background: #0f1115;
            }

            #page_title {
                font-size: 34px;
                font-weight: 700;
                color: #ffffff;
            }

            #page_subtitle {
                color: #b6bcc7;
                font-size: 12px;
            }

            #home_card {
                background: #141824;
                border: 1px solid #1c2230;
                border-radius: 14px;
            }

            #input_section {
                background: #0f1115;
                border: 1px solid #1c2230;
                border-radius: 12px;
            }

            #section_title {
                font-size: 14px;
                font-weight: 700;
                color: #e7e7e7;
            }

            #toggle_button {
                background: #1b2440;
                border: 1px solid #2a3558;
                border-radius: 8px;
                font-size: 16px;
                font-weight: 700;
            }

            #toggle_button:hover {
                background: #223057;
            }

            #expand_panel {
                background: #111521;
                border: 1px solid #232a3a;
                border-radius: 10px;
            }

            #name_input {
                background: #111521;
                border: 1px solid #232a3a;
                border-radius: 10px;
                padding: 7px 10px;
                selection-background-color: #2a375a;
            }

            #add_button {
                min-width: 82px;
                background: #2a375a;
                border: 1px solid #3a4b7a;
                border-radius: 10px;
                padding: 7px 12px;
                font-weight: 600;
            }

            #add_button:hover {
                background: #324373;
            }

            #item_chip {
                background: #1b2440;
                border: 1px solid #2a3558;
                border-radius: 10px;
            }

            #ahp_info {
                color: #9aa3b2;
                font-size: 12px;
                font-weight: 600;
            }

            #matrix_card {
                background: #141824;
                border: 1px solid #1c2230;
                border-radius: 12px;
            }

            #matrix_title {
                font-size: 13px;
                font-weight: 700;
                color: #e7e7e7;
            }

            #ahp_side_panel {
                background: #141824;
                border: 1px solid #1c2230;
                border-radius: 12px;
            }

            #ahp_splitter::handle {
                background: #1c2230;
                width: 6px;
            }

            #ahp_splitter::handle:hover {
                background: #2a3558;
            }

            #topsis_side_panel {
                background: #141824;
                border: 1px solid #1c2230;
                border-radius: 12px;
            }

            #topsis_splitter::handle {
                background: #1c2230;
                width: 6px;
            }

            #topsis_splitter::handle:hover {
                background: #2a3558;
            }

            #side_table_title {
                font-size: 12px;
                font-weight: 700;
                color: #d6deed;
                margin-top: 2px;
            }

            #side_table {
                background: #0b0d12;
                border: 1px solid #1c1f26;
                gridline-color: #1c1f26;
                color: #e7e7e7;
            }

            #side_table QHeaderView::section {
                background: #111521;
                color: #e7e7e7;
                border: 1px solid #1c1f26;
                padding: 4px;
                font-size: 11px;
                font-weight: 600;
            }

            #run_action_button {
                min-width: 84px;
                max-width: 84px;
                min-height: 28px;
                max-height: 28px;
                background: #2a375a;
                border: 1px solid #3a4b7a;
                border-radius: 10px;
                padding: 0px;
                font-weight: 700;
                font-size: 11px;
                color: #ffffff;
            }

            #run_action_button:hover {
                background: #324373;
            }

            #matrix_table {
                background: #0b0d12;
                border: 1px solid #1c1f26;
                gridline-color: #1c1f26;
                color: #e7e7e7;
            }

            #matrix_table QTableCornerButton::section {
                background: #111521;
                border: 1px solid #1c1f26;
            }

            #matrix_table QHeaderView::section {
                background: #111521;
                color: #e7e7e7;
                border: 1px solid #1c1f26;
                padding: 6px;
                font-weight: 600;
            }

            #concept_screening_table {
                background: #0b0d12;
                border: 1px solid #1c1f26;
                gridline-color: #1c1f26;
                color: #e7e7e7;
            }

            #concept_screening_table QHeaderView::section {
                background: #111521;
                color: #e7e7e7;
                border: 1px solid #1c1f26;
                padding: 6px;
                font-weight: 600;
            }

            #concept_screening_table QTableCornerButton::section {
                background: #111521;
                border: 1px solid #1c1f26;
            }

            #concept_screening_combo,
            #concept_screening_continue_combo {
                background: #111521;
                border: 1px solid #232a3a;
                border-radius: 8px;
                padding: 4px 8px;
                color: #e7e7e7;
            }

            #concept_screening_combo:hover,
            #concept_screening_continue_combo:hover {
                border: 1px solid #3a4b7a;
            }

            #concept_scoring_splitter::handle {
                background: #1c2230;
                width: 6px;
            }

            #concept_scoring_splitter::handle:hover {
                background: #2a3558;
            }

            #concept_scoring_side_panel {
                background: #141824;
                border: 1px solid #1c2230;
                border-radius: 12px;
            }

            #concept_scoring_pull_button {
                background: #2a375a;
                border: 1px solid #3a4b7a;
                border-radius: 10px;
                padding: 6px 8px;
                font-size: 11px;
                font-weight: 700;
                color: #ffffff;
                text-align: center;
            }

            #concept_scoring_pull_button:hover {
                background: #324373;
            }

            #concept_scoring_table {
                background: #0b0d12;
                border: 1px solid #1c1f26;
                gridline-color: #1c1f26;
                color: #e7e7e7;
            }

            #concept_scoring_table QHeaderView::section {
                background: #111521;
                color: #e7e7e7;
                border: 1px solid #1c1f26;
                padding: 6px;
                font-weight: 600;
            }

            #concept_scoring_table QTableCornerButton::section {
                background: #111521;
                border: 1px solid #1c1f26;
            }

            #concept_scoring_continue_combo {
                background: #111521;
                border: 1px solid #232a3a;
                border-radius: 8px;
                padding: 4px 8px;
                color: #e7e7e7;
            }

            #concept_scoring_continue_combo:hover {
                border: 1px solid #3a4b7a;
            }

            #sensitivity_bottom_panel {
                background: #141824;
                border: 1px solid #1c2230;
                border-radius: 12px;
            }

            #sensitivity_method_group {
                background: #141824;
                border: 1px solid #1c2230;
                border-radius: 10px;
            }

            #sensitivity_table {
                background: #0b0d12;
                border: 1px solid #1c1f26;
                gridline-color: #1c1f26;
                color: #e7e7e7;
            }

            #sensitivity_table QHeaderView::section {
                background: #111521;
                color: #e7e7e7;
                border: 1px solid #1c1f26;
                padding: 4px;
                font-weight: 600;
            }

            #matrix_table,
            #side_table,
            #concept_screening_table,
            #concept_scoring_table,
            #sensitivity_table {
                selection-background-color: #1b2440;
                selection-color: #e7e7e7;
            }

            #matrix_table::item:selected,
            #side_table::item:selected,
            #concept_screening_table::item:selected,
            #concept_scoring_table::item:selected,
            #sensitivity_table::item:selected {
                background: #1b2440;
                color: #e7e7e7;
            }

            #chip_label {
                background: transparent;
                color: #e7e7e7;
                font-size: 12px;
                font-weight: 600;
            }

            #chip_remove_button {
                background: #2a375a;
                border: 1px solid #3a4b7a;
                border-radius: 9px;
                color: #ffffff;
                font-size: 10px;
                font-weight: 700;
                padding: 0px;
            }

            #chip_remove_button:hover {
                background: #394f87;
            }

            #mini_action_button {
                min-width: 58px;
                max-width: 58px;
                min-height: 26px;
                max-height: 26px;
                background: #1b2440;
                border: 1px solid #2a3558;
                border-radius: 10px;
                padding: 0px;
                font-weight: 600;
                font-size: 11px;
                color: #e7e7e7;
            }

            #mini_action_button:hover {
                background: #223057;
            }
            """
        )
