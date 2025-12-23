from PyQt5.QtWidgets import QWidget, QLineEdit, QPushButton, QVBoxLayout, QLabel, QApplication, QSizePolicy
from PyQt5.QtGui import QPixmap
from main_window import MainWindow
from registration import RegistrationWindow
from database import fetch_query, init_db
from main_style import QSS_STYLE
from utils import show_message
import sys
from PyQt5.QtCore import Qt
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Салон красоты — Вход")
        self.setMinimumSize(400, 500)
        self.setStyleSheet(QSS_STYLE)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)

        # Логотип
        self.logo = QLabel()
        self.logo.setObjectName("logo")
        pixmap = QPixmap("logo.png")
        self.logo.setPixmap(pixmap.scaledToHeight(120))
        self.logo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.logo)

        # Поля ввода
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Логин")
        self.username_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        # Кнопки
        self.login_button = QPushButton("Войти")
        self.register_button = QPushButton("Регистрация")
        self.login_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.register_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.login_button.clicked.connect(self.login)
        self.register_button.clicked.connect(self.open_registration)

        layout.addWidget(QLabel("Логин:"))
        layout.addWidget(self.username_input)
        layout.addWidget(QLabel("Пароль:"))
        layout.addWidget(self.password_input)
        layout.addWidget(self.login_button)
        layout.addWidget(self.register_button)
        layout.addStretch()

        self.setLayout(layout)

    def login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        user = fetch_query("SELECT id, role FROM users WHERE username=? AND password=?", (username, password))
        if user:
            user_id, role = user[0]
            self.main_window = MainWindow(user_id, role)
            self.main_window.show()
            self.close()
        else:
            show_message("Ошибка", "Неверный логин или пароль")

    def open_registration(self):
        self.registration_window = RegistrationWindow()
        self.registration_window.show()
        self.close()


if __name__ == "__main__":
    init_db()
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())
