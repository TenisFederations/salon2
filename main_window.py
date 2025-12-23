from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QLabel, QSizePolicy,
    QHBoxLayout, QPushButton
)
from PyQt5.QtGui import QPixmap, QIcon
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from admin_panel import AdminPanel
from employee_panel import EmployeePanel
from client_panel import ClientPanel
from main_style import QSS_STYLE
from accessibility import FontScaler
import sys
import os
class MainWindow(QMainWindow):
    def __init__(self, user_id, role):
        super().__init__()
        self.user_id = user_id
        self.role = role
        self.setWindowTitle("Салон красоты")
        self.setGeometry(50, 50, 1000, 700)
        self.setStyleSheet(QSS_STYLE)
        self.init_ui()
    def resource_path(relative_path):
        """Возвращает путь к ресурсу для exe или разработки"""
        if hasattr(sys, "_MEIPASS"):
            # Когда запускается exe через PyInstaller
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.join(os.path.abspath("."), relative_path)
    def init_ui(self):
        # Центральный виджет
        central = QWidget()
        self.setCentralWidget(central)
        central_layout = QVBoxLayout()
        central_layout.setContentsMargins(10, 10, 10, 10)
        central_layout.setSpacing(10)
        central.setLayout(central_layout)

        # Верхняя шапка: логотип + кнопки
        header_layout = QHBoxLayout()
        header_layout.setSpacing(20)

        # Логотип
        self.logo = QLabel()
        pixmap = QPixmap("logo.png")
        if not pixmap.isNull():
            self.logo.setPixmap(pixmap.scaledToHeight(100, Qt.SmoothTransformation))
        self.logo.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.logo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        header_layout.addWidget(self.logo)

        # Кнопки масштабирования
        self.increase_font_btn = QPushButton("A+")
        self.decrease_font_btn = QPushButton("A-")
        for btn in (self.increase_font_btn, self.decrease_font_btn):
            btn.setStyleSheet("background-color: #FF69B4; color: white; font-weight: bold;")
            btn.setFixedHeight(35)
            header_layout.addWidget(btn)

        # Кнопка выхода
        self.logout_btn = QPushButton("Выйти")
        self.logout_btn.setStyleSheet("background-color: #FF1493; color: white; font-weight: bold;")
        self.logout_btn.setFixedHeight(35)
        self.logout_btn.clicked.connect(self.logout)
        header_layout.addWidget(self.logout_btn)

        central_layout.addLayout(header_layout)

        # Панель роли
        if self.role == "admin":
            self.panel = AdminPanel(self)
        elif self.role == "employee":
            self.panel = EmployeePanel(self.user_id)
        else:
            self.panel = ClientPanel(self.user_id)

        self.panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        central_layout.addWidget(self.panel)

        # Инициализация FontScaler
        self.font_scaler = FontScaler(self)
        self.increase_font_btn.clicked.connect(self.font_scaler.increase_font)
        self.decrease_font_btn.clicked.connect(self.font_scaler.decrease_font)

    def logout(self):
        from login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()
