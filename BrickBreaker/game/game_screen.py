import time

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton
)

from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont
from game.game_engine import GameEngine
from game.leaderboard import add_score
from game.powerup import POWERUP_TYPES
from game.audio_manager import get_audio
from game.settings import get_palette


class GameArea(QWidget):
    stats_changed = pyqtSignal(int, int, int, str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.engine = GameEngine(800, 545)

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)

        self.keys_down = set()

        self.timer = QTimer(self)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self.update_game)

        self.last_update = None

    def start(self):
        self.last_update = time.monotonic()
        self.timer.start()

        self.setFocus()

    def stop(self):
        self.timer.stop()
        self.last_update = None

    def notify_stats(self):
        self.stats_changed.emit(
            self.engine.score,
            self.engine.lives,
            self.engine.level,
            self.engine.state
        )

    def update_game(self):
        current_time = time.monotonic()

        if self.last_update is None:
            self.last_update = current_time

        delta_time = min(current_time - self.last_update, 0.05)

        self.last_update = current_time

        if self.engine.state in ("ready", "playing"):
            left_pressed = (Qt.Key.Key_Left in self.keys_down or Qt.Key.Key_A in self.keys_down)
            right_pressed = (Qt.Key.Key_Right in self.keys_down or Qt.Key.Key_D in self.keys_down)

            direction = int(right_pressed) - int(left_pressed)

            if direction != 0:
                self.engine.move_paddle(direction * self.engine.paddle.speed * delta_time)

        self.engine.update(delta_time)

        audio = get_audio()

        for event in self.engine.drain_events():
            audio.play_sfx(event)

        if self.engine.state in ("game_over", "won") and not self.engine.score_saved:
            add_score(self.engine.score, self.engine.level)
            self.engine.score_saved = True

        self.notify_stats()
        self.update()

    def keyPressEvent(self, event):
        key = event.key()

        if event.isAutoRepeat():
            return

        if key == Qt.Key.Key_Space:
            if self.engine.state == "paused":
                self.engine.toggle_pause()
            else:
                self.engine.launch()

        elif key == Qt.Key.Key_Escape:
            self.engine.toggle_pause()

        elif key == Qt.Key.Key_R:
            self.engine.reset()

        elif key == Qt.Key.Key_N:
            self.engine.skip_level()

        elif key in (Qt.Key.Key_Left, Qt.Key.Key_Right, Qt.Key.Key_A, Qt.Key.Key_D):
            self.keys_down.add(key)

        else:
            super().keyPressEvent(event)

        self.notify_stats()
        self.update()

    def keyReleaseEvent(self, event):
        self.keys_down.discard(event.key())

    def mouseMoveEvent(self, event):
        self.engine.move_paddle_to(event.position().x())
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.setFocus()

            if self.engine.state in ("ready", "level_complete"):
                self.engine.launch()

            self.notify_stats()
            self.update()

    def resizeEvent(self, event):
        self.engine.resize(self.width(), self.height())

        super().resizeEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        palette = get_palette()

        painter.fillRect(self.rect(), QColor(palette["bg"]))

        for brick in self.engine.bricks:
            if not brick.active:
                continue

            brick_color = palette["bricks"].get(brick.hits, palette["bricks"][1])
            color = "#ffffff" if brick.flash > 0 else brick_color

            painter.setBrush(QBrush(QColor(color)))
            painter.setPen(QPen(QColor("#ffffff"), 1))
            rect = QRectF(brick.x, brick.y, brick.width, brick.height)
            painter.drawRoundedRect(rect, 4, 4)

            if palette["show_brick_numbers"] and brick.flash <= 0:
                text_color = "black" if QColor(color).lightness() > 160 else "white"
                painter.setPen(QColor(text_color))
                painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
                painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(brick.hits))

        paddle = self.engine.paddle

        painter.setBrush(QColor(palette["paddle"]))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(QRectF(paddle.x, paddle.y, paddle.width, paddle.height), 6, 6)

        painter.setBrush(QColor(palette["ball"]))
        painter.setPen(Qt.PenStyle.NoPen)

        for ball in self.engine.balls:
            painter.drawEllipse(QRectF(ball.x - ball.radius, ball.y - ball.radius, ball.radius * 2, ball.radius * 2))

        painter.setFont(QFont("Arial", 11, QFont.Weight.Bold))

        for powerup in self.engine.powerups:
            r = powerup.radius
            circle = QRectF(powerup.x - r, powerup.y - r, r * 2, r * 2)
            pu_color = palette["powerups"].get(powerup.kind, powerup.color)

            painter.setBrush(QColor(pu_color))
            painter.setPen(QPen(QColor("#ffffff"), 2))
            painter.drawEllipse(circle)

            text_color = "black" if QColor(pu_color).lightness() > 160 else "white"
            painter.setPen(QColor(text_color))
            painter.drawText(circle, Qt.AlignmentFlag.AlignCenter, powerup.label)

        painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        painter.setPen(QColor("#ffffff"))

        text_y = self.height() - 8

        for kind, remaining in self.engine.effects.items():
            name = POWERUP_TYPES[kind]["name"]
            painter.drawText(10, text_y, f"{name}: {int(remaining) + 1}s")
            text_y -= 18

        engine = self.engine

        messages = {
            "ready": f"NIVELUL {engine.level}: {engine.level_name}\nSPACE / CLICK - LANSARE",
            "paused": "PAUZA\nApasa ESC pentru continuare",
            "level_complete": f"NIVEL {engine.level} COMPLETAT!\nSPACE / CLICK - NIVELUL URMATOR",
            "game_over": f"GAME OVER\nScor final: {engine.score}\nApasa R pentru restart",
            "won": f"AI CASTIGAT!\nScor final: {engine.score}\nApasa R pentru restart"
        }

        if self.engine.state in messages:
            painter.fillRect(self.rect(), QColor(0, 0, 0, 125))
            painter.setPen(QColor("#ffffff"))
            painter.setFont(QFont("Arial", 20, QFont.Weight.Bold))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, messages[self.engine.state])


class GameScreen(QWidget):
    back_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        hud = QWidget()
        hud.setObjectName("gameHud")
        hud.setFixedHeight(55)

        hud_layout = QHBoxLayout(hud)
        hud_layout.setContentsMargins(20, 5, 20, 5)

        self.score_label = QLabel("SCOR: 0")
        self.level_label = QLabel("NIVEL: 1")
        self.lives_label = QLabel("VIETI: 3")

        hud_layout.addWidget(self.score_label)
        hud_layout.addStretch()
        hud_layout.addWidget(self.level_label)
        hud_layout.addSpacing(20)
        hud_layout.addWidget(self.lives_label)

        self.pause_button = QPushButton("Pauza")
        self.pause_button.clicked.connect(self.toggle_pause)

        hud_layout.addWidget(self.pause_button)

        restart_button = QPushButton("Restart")
        restart_button.clicked.connect(self.restart_game)

        hud_layout.addWidget(restart_button)

        back_button = QPushButton("Meniu")
        back_button.clicked.connect(self.back_requested.emit)

        hud_layout.addWidget(back_button)
        for button in (self.pause_button, restart_button, back_button):
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.game_area = GameArea()
        self.game_area.stats_changed.connect(self.update_hud)

        layout.addWidget(hud)
        layout.addWidget(self.game_area)

        self.setStyleSheet("""
            QWidget#gameHud {
                background-color: #1b2638;
            }

            QLabel {
                color: white;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton {
                background-color: #2878d0;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #3c90eb;
            }

            QPushButton:disabled {
                background-color: #555b65;
                color: #aaaaaa;
            }
        """)

        self.update_hud()

    def update_hud(self, score=None, lives=None, level=None, state=None):
        engine = self.game_area.engine

        self.score_label.setText(f"SCOR: {engine.score}")
        self.level_label.setText(f"NIVEL: {engine.level}/{engine.total_levels}")
        self.lives_label.setText(f"VIETI: {engine.lives}")
        self.pause_button.setText("Continua" if engine.state == "paused" else "Pauza")
        self.pause_button.setEnabled(engine.state in ("playing", "paused"))

    def toggle_pause(self):
        self.game_area.engine.toggle_pause()
        self.update_hud()
        self.game_area.notify_stats()
        self.game_area.update()

    def restart_game(self):
        self.game_area.engine.reset()
        self.update_hud()
        self.game_area.notify_stats()
        self.game_area.update()

    def start_game(self):
        self.game_area.start()

    def stop_game(self):
        self.game_area.stop()