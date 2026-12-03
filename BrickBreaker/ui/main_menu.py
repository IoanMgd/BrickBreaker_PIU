from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QFrame
)

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap, QPainter, QColor


class MainMenuWidget(QWidget):
    start_requested = pyqtSignal()
    leaderboard_requested = pyqtSignal()
    settings_requested = pyqtSignal()
    exit_requested = pyqtSignal()


    def __init__(self, parent=None):
        super().__init__(parent)

        image_path = (Path(__file__).resolve().parent.parent / "assets" / "images" / "menu.webp")
        self.background = QPixmap(str(image_path))

        if self.background.isNull():
            print(f"Imaginea nu a putut fi incarcata: {image_path}")

        self.init_ui()


    def paintEvent(self, event):
        painter = QPainter(self)

        if not self.background.isNull():
            scaled_background = self.background.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )

            x = (self.width() - scaled_background.width()) // 2
            y = (self.height() - scaled_background.height()) // 2

            painter.drawPixmap(x, y, scaled_background)
            painter.fillRect(self.rect(), QColor(0, 0, 0, 90))

        else:
            painter.fillRect(self.rect(), QColor("#1b1d2a"))


    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.setContentsMargins(20, 20, 20, 20)

        panel = QFrame()
        panel.setObjectName("menuPanel")
        panel.setFixedWidth(450)

        panel_layout = QVBoxLayout(panel)
        panel_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.setContentsMargins(35, 35, 35, 35)
        panel_layout.setSpacing(22)

        title_label = QLabel("BRICK BREAKER")
        title_label.setObjectName("titleLabel")
        title_label.setFont(QFont("Arial", 30, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        panel_layout.addWidget(title_label)

        buttons = [
            ("Start Joc", self.start_requested.emit),
            ("Clasament", self.leaderboard_requested.emit),
            ("Setari", self.settings_requested.emit),
            ("Iesire", self.exit_requested.emit)
        ]

        for text, callback in buttons:
            button = QPushButton(text)
            button.setFixedSize(300, 58)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(callback)

            panel_layout.addWidget(button, alignment=Qt.AlignmentFlag.AlignHCenter)

        main_layout.addWidget(panel)

        self.setStyleSheet("""
            QFrame#menuPanel {
                background-color: rgba(10, 15, 30, 190);
                border: 1px solid rgba(255, 255, 255, 70);
                border-radius: 18px;
            }

            QLabel#titleLabel {
                color: white;
                font-size: 30px;
                font-weight: bold;
                letter-spacing: 2px;
                background: transparent;
                border: none;
            }

            QPushButton {
                background-color: #2878d0;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #3c90eb;
            }

            QPushButton:pressed {
                background-color: #1c5fa8;
            }
        """)
