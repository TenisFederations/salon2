from PyQt5.QtWidgets import QWidget, QLineEdit, QPushButton, QVBoxLayout, QLabel, QSizePolicy
from PyQt5.QtGui import QPixmap
from database import execute_query, fetch_query
from utils import show_message
from PyQt5.QtCore import Qt
class RegistrationWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Салон красоты — Регистрация")
        self.setMinimumSize(400, 500)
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

        # Поля регистрации
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Логин")
        self.username_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.register_button = QPushButton("Зарегистрироваться")
        self.register_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.register_button.clicked.connect(self.register)

        layout.addWidget(QLabel("Логин:"))
        layout.addWidget(self.username_input)
        layout.addWidget(QLabel("Пароль:"))
        layout.addWidget(self.password_input)
        layout.addWidget(self.register_button)
        layout.addStretch()

        self.setLayout(layout)

    def register(self):
        username = self.username_input.text()
        password = self.password_input.text()
        if fetch_query("SELECT * FROM users WHERE username=?", (username,)):
            show_message("Ошибка", "Пользователь уже существует")
            return
        execute_query("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, password, "client"))
        show_message("Успех", "Регистрация прошла успешно")
        from login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()
