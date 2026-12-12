from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QSlider,
    QCheckBox,
    QComboBox,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap, QPainter, QColor

from game.settings import get_settings, get_palette, save_settings, COLOR_PALETTES
from game.audio_manager import get_audio


class SettingsScreen(QWidget):
    back_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        image_path = Path(__file__).resolve().parent.parent / "assets" / "images" / "menu.webp"
        self.background = QPixmap(str(image_path))

        if self.background.isNull():
            print(f"Imaginea nu a putut fi incarcata: {image_path}")

        self.init_ui()
        self.load_values()

    def paintEvent(self, event):
        painter = QPainter(self)

        if not self.background.isNull():
            scaled_background = self.background.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )

            x = (self.width() - scaled_background.width()) // 2
            y = (self.height() - scaled_background.height()) // 2

            painter.drawPixmap(x, y, scaled_background)
            painter.fillRect(self.rect(), QColor(0, 0, 0, 90))
        else:
            painter.fillRect(self.rect(), QColor("midnightblue"))

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.setContentsMargins(20, 20, 20, 20)

        panel = QFrame()
        panel.setObjectName("menuPanel")
        panel.setFixedSize(560, 510)

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(35, 30, 35, 30)
        panel_layout.setSpacing(16)

        title_label = QLabel("SETARI")
        title_label.setObjectName("titleLabel")
        title_label.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.addWidget(title_label)

        music_header = QHBoxLayout()
        music_lbl = QLabel("Volum Muzica")
        self.music_val_lbl = QLabel("35%")
        self.music_val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        music_header.addWidget(music_lbl)
        music_header.addWidget(self.music_val_lbl)
        panel_layout.addLayout(music_header)

        self.music_slider = QSlider(Qt.Orientation.Horizontal)
        self.music_slider.setRange(0, 100)
        self.music_slider.valueChanged.connect(self.on_music_changed)
        panel_layout.addWidget(self.music_slider)

        sfx_header = QHBoxLayout()
        sfx_lbl = QLabel("Volum Efecte Sonore (SFX)")
        self.sfx_val_lbl = QLabel("60%")
        self.sfx_val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        sfx_header.addWidget(sfx_lbl)
        sfx_header.addWidget(self.sfx_val_lbl)
        panel_layout.addLayout(sfx_header)

        sfx_row = QHBoxLayout()
        sfx_row.setSpacing(12)

        self.sfx_slider = QSlider(Qt.Orientation.Horizontal)
        self.sfx_slider.setRange(0, 100)
        self.sfx_slider.valueChanged.connect(self.on_sfx_changed)
        self.sfx_slider.sliderReleased.connect(lambda: get_audio().play_sfx("powerup"))

        test_sfx_btn = QPushButton("Test")
        test_sfx_btn.setFixedSize(80, 36)
        test_sfx_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        test_sfx_btn.clicked.connect(lambda: get_audio().play_sfx("powerup"))

        sfx_row.addWidget(self.sfx_slider)
        sfx_row.addWidget(test_sfx_btn)
        panel_layout.addLayout(sfx_row)

        self.mute_checkbox = QCheckBox("Opreste tot sunetul (Mute)")
        self.mute_checkbox.toggled.connect(self.on_mute_toggled)
        panel_layout.addWidget(self.mute_checkbox)

        cb_lbl = QLabel("Mod Culori (Daltonism)")
        panel_layout.addWidget(cb_lbl)

        self.cb_combo = QComboBox()
        for key, palette in COLOR_PALETTES.items():
            self.cb_combo.addItem(palette["name"], key)
        self.cb_combo.currentIndexChanged.connect(self.on_palette_changed)
        panel_layout.addWidget(self.cb_combo)

        preview_row = QHBoxLayout()
        preview_row.setSpacing(10)
        preview_title = QLabel("Previzualizare caramizi:")
        preview_title.setObjectName("subLabel")
        preview_row.addWidget(preview_title)

        self.preview_boxes = {}
        for hits in (3, 2, 1):
            box = QLabel(f"{hits} lov.")
            box.setAlignment(Qt.AlignmentFlag.AlignCenter)
            box.setFixedSize(78, 28)
            preview_row.addWidget(box)
            self.preview_boxes[hits] = box

        preview_row.addStretch()
        panel_layout.addLayout(preview_row)

        panel_layout.addStretch()

        back_button = QPushButton("Salveaza si Inapoi")
        back_button.setFixedSize(300, 56)
        back_button.setCursor(Qt.CursorShape.PointingHandCursor)
        back_button.clicked.connect(self.on_back)
        panel_layout.addWidget(back_button, alignment=Qt.AlignmentFlag.AlignHCenter)

        main_layout.addWidget(panel)

        self.setStyleSheet("""
            QFrame#menuPanel {
                background-color: rgba(10, 15, 30, 190);
                border: 1px solid rgba(255, 255, 255, 70);
                border-radius: 18px;
            }

            QLabel {
                color: white;
                font-size: 15px;
                font-weight: bold;
                background: transparent;
                border: none;
            }

            QLabel#titleLabel {
                color: white;
                font-size: 28px;
                font-weight: bold;
                letter-spacing: 2px;
                background: transparent;
                border: none;
            }

            QLabel#subLabel {
                color: lightgray;
                font-size: 13px;
                font-weight: normal;
            }

            QCheckBox {
                color: white;
                font-size: 14px;
                font-weight: bold;
                spacing: 8px;
                background: transparent;
            }

            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }

            QComboBox {
                background-color: midnightblue;
                color: white;
                border: 1px solid rgba(255, 255, 255, 70);
                border-radius: 10px;
                padding: 8px 12px;
                font-size: 14px;
                font-weight: bold;
            }

            QComboBox QAbstractItemView {
                background-color: midnightblue;
                color: white;
                selection-background-color: royalblue;
            }

            QSlider::groove:horizontal {
                height: 8px;
                background: darkslateblue;
                border-radius: 4px;
            }

            QSlider::handle:horizontal {
                background: dodgerblue;
                width: 18px;
                height: 18px;
                margin: -5px 0;
                border-radius: 9px;
            }

            QPushButton {
                background-color: royalblue;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: dodgerblue;
            }

            QPushButton:pressed {
                background-color: mediumblue;
            }
        """)

    def load_values(self):
        settings = get_settings()
        self.music_slider.setValue(int(round(settings["music_volume"] * 100)))
        self.sfx_slider.setValue(int(round(settings["sfx_volume"] * 100)))
        self.mute_checkbox.setChecked(bool(settings["muted"]))

        idx = self.cb_combo.findData(settings["colorblind_mode"])
        if idx >= 0:
            self.cb_combo.setCurrentIndex(idx)

        self.update_preview()

    def on_music_changed(self, value):
        self.music_val_lbl.setText(f"{value}%")
        vol = value / 100.0
        get_audio().set_music_volume(vol)
        get_settings()["music_volume"] = vol

    def on_sfx_changed(self, value):
        self.sfx_val_lbl.setText(f"{value}%")
        vol = value / 100.0
        get_audio().set_sfx_volume(vol)
        get_settings()["sfx_volume"] = vol

    def on_mute_toggled(self, checked):
        get_audio().set_muted(checked)
        get_settings()["muted"] = checked

    def on_palette_changed(self):
        key = self.cb_combo.currentData()
        if key:
            get_settings()["colorblind_mode"] = key
            self.update_preview()

    def update_preview(self):
        palette = get_palette()
        for hits, box in self.preview_boxes.items():
            bg = palette["bricks"][hits]
            luminance = QColor(bg).lightness()
            text_color = "black" if luminance > 160 else "white"
            box.setStyleSheet(
                f"background-color: {bg}; color: {text_color}; "
                f"border: 1px solid white; border-radius: 5px; font-size: 12px;"
            )

    def on_back(self):
        save_settings()
        self.back_requested.emit()