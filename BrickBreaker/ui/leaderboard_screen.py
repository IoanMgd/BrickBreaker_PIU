from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap, QPainter, QColor

from game.leaderboard import get_top_scores, delete_latest_score, clear_scores


class LeaderboardScreen(QWidget):
    back_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        image_path = Path(__file__).resolve().parent.parent / "assets" / "images" / "menu.webp"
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
        panel.setFixedSize(640, 510)

        panel_layout = QVBoxLayout(panel)
        panel_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.setContentsMargins(35, 30, 35, 30)
        panel_layout.setSpacing(18)

        title_label = QLabel("CLASAMENT")
        title_label.setObjectName("titleLabel")
        title_label.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.addWidget(title_label)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["#", "Jucator", "Scor", "Nivel", "Data"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setShowGrid(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)

        panel_layout.addWidget(self.table)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.addWidget(self.status_label)

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(14)

        self.delete_last_btn = QPushButton("Sterge ultima")
        self.delete_last_btn.setFixedSize(180, 52)
        self.delete_last_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_last_btn.clicked.connect(self.on_delete_last)

        self.clear_all_btn = QPushButton("Sterge tot")
        self.clear_all_btn.setFixedSize(160, 52)
        self.clear_all_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_all_btn.clicked.connect(self.on_clear_all)

        back_button = QPushButton("Inapoi")
        back_button.setFixedSize(160, 52)
        back_button.setCursor(Qt.CursorShape.PointingHandCursor)
        back_button.clicked.connect(self.back_requested.emit)

        buttons_layout.addWidget(self.delete_last_btn)
        buttons_layout.addWidget(self.clear_all_btn)
        buttons_layout.addWidget(back_button)

        panel_layout.addLayout(buttons_layout)
        main_layout.addWidget(panel)

        self.setStyleSheet("""
            QFrame#menuPanel {
                background-color: rgba(10, 15, 30, 190);
                border: 1px solid rgba(255, 255, 255, 70);
                border-radius: 18px;
            }

            QLabel#titleLabel {
                color: white;
                font-size: 28px;
                font-weight: bold;
                letter-spacing: 2px;
                background: transparent;
                border: none;
            }

            QLabel#statusLabel {
                color: lightgray;
                font-size: 13px;
                background: transparent;
                border: none;
            }

            QTableWidget {
                background-color: rgba(15, 23, 42, 200);
                color: white;
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 10px;
                font-size: 14px;
                selection-background-color: royalblue;
            }

            QTableWidget::item {
                padding: 6px 10px;
            }

            QHeaderView::section {
                background-color: midnightblue;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
                font-size: 13px;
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

            QPushButton:disabled {
                background-color: dimgray;
                color: darkgray;
            }
        """)

        self.refresh()

    def refresh(self):
        scores = get_top_scores()
        self.table.setRowCount(len(scores))

        for row, entry in enumerate(scores):
            rank_item = QTableWidgetItem(str(row + 1))
            rank_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            name_item = QTableWidgetItem(entry.get("name", "Jucator"))

            score_item = QTableWidgetItem(str(entry.get("score", 0)))
            score_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            level_item = QTableWidgetItem(str(entry.get("level", 1)))
            level_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            date_item = QTableWidgetItem(entry.get("date", "-"))
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            self.table.setItem(row, 0, rank_item)
            self.table.setItem(row, 1, name_item)
            self.table.setItem(row, 2, score_item)
            self.table.setItem(row, 3, level_item)
            self.table.setItem(row, 4, date_item)

        has_scores = len(scores) > 0
        self.delete_last_btn.setEnabled(has_scores)
        self.clear_all_btn.setEnabled(has_scores)

        if not has_scores:
            self.status_label.setText("Nu exista scoruri inregistrate inca.")
        else:
            self.status_label.setText(f"Total inregistrari afisate: {len(scores)}")

    def on_delete_last(self):
        removed = delete_latest_score()
        if removed:
            self.refresh()
            self.status_label.setText(
                f"Stearsa ultima inregistrare: {removed['score']} pct ({removed.get('date', '')})"
            )

    def on_clear_all(self):
        reply = QMessageBox.question(
            self,
            "Confirmare stergere",
            "Sigur vrei sa stergi toate scorurile din clasament?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            clear_scores()
            self.refresh()