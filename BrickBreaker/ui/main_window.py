from PyQt6.QtWidgets import QMainWindow, QStackedWidget
from ui.main_menu import MainMenuWidget
from game.game_screen import GameScreen


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Brick Breaker 2D")
        self.setFixedSize(800, 600)

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        # Meniul principal
        self.main_menu = MainMenuWidget()

        # Ecranul de joc
        self.game_screen = GameScreen()

        self.stacked_widget.addWidget(self.main_menu)
        self.stacked_widget.addWidget(self.game_screen)
        self.stacked_widget.setCurrentWidget(self.main_menu)

        # Conectarea semnalelor meniului
        self.main_menu.start_requested.connect(self.show_game)
        self.main_menu.leaderboard_requested.connect(self.on_leaderboard_clicked)
        self.main_menu.settings_requested.connect(self.on_settings_clicked)
        self.main_menu.exit_requested.connect(self.close)

        # Conectarea semnalului pentru intoarcerea la meniu
        self.game_screen.back_requested.connect(self.show_menu)

    def show_game(self):
        self.stacked_widget.setCurrentWidget(self.game_screen)
        self.game_screen.start_game()

    def show_menu(self):
        self.game_screen.stop_game()
        self.stacked_widget.setCurrentWidget(self.main_menu)

    def on_leaderboard_clicked(self):
        print("Tranzitie catre ecranul de Clasament...")

    def on_settings_clicked(self):
        print("Tranzitie catre ecranul de Setari...")
