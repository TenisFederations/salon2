from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QDoubleSpinBox, QDialog, QLabel, QSizePolicy,
    QSpacerItem
)
from database import fetch_query, execute_query
from utils import show_message
from PyQt5.QtCore import Qt
# Вспомогательный виджет с меткой и полем ввода
class QLineEditWithLabel(QWidget):
    def __init__(self, label_text, parent=None, object_name=""):
        super().__init__(parent)
        layout = QVBoxLayout()
        layout.setSpacing(5)
        label = QLabel(label_text)
        self.edit = QLineEdit()
        self.edit.setObjectName(object_name)
        self.edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout.addWidget(label)
        layout.addWidget(self.edit)
        self.setLayout(layout)

# Диалог добавления услуги
class AddServiceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить услугу")
        self.setMinimumSize(400, 250)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)

        self.name_input = QLineEditWithLabel("Название услуги:", self, "name_input").edit
        self.category_input = QLineEditWithLabel("Категория:", self, "category_input").edit
        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 100000)
        self.price_input.setDecimals(2)
        self.price_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        layout.addWidget(QLabel("Название услуги:"))
        layout.addWidget(self.name_input)
        layout.addWidget(QLabel("Категория:"))
        layout.addWidget(self.category_input)
        layout.addWidget(QLabel("Цена:"))
        layout.addWidget(self.price_input)

        # Кнопки
        btn_layout = QHBoxLayout()
        self.ok_btn = QPushButton("Добавить")
        self.ok_btn.setStyleSheet("background-color: #FF1493; color: white;")
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.setStyleSheet("background-color: #FF69B4; color: white;")
        btn_layout.addWidget(self.ok_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.ok_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
        self.setLayout(layout)

    def get_data(self):
        return self.name_input.text(), self.category_input.text(), self.price_input.value()


# Диалог добавления пользователя
class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить пользователя")
        self.setMinimumSize(400, 250)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)

        self.username_input = QLineEditWithLabel("Имя пользователя:", self, "username_input").edit
        self.password_input = QLineEditWithLabel("Пароль:", self, "password_input").edit
        self.role_input = QLineEditWithLabel("Роль (admin/employee/client):", self, "role_input").edit

        layout.addWidget(QLabel("Имя пользователя:"))
        layout.addWidget(self.username_input)
        layout.addWidget(QLabel("Пароль:"))
        layout.addWidget(self.password_input)
        layout.addWidget(QLabel("Роль:"))
        layout.addWidget(self.role_input)

        btn_layout = QHBoxLayout()
        self.ok_btn = QPushButton("Добавить")
        self.ok_btn.setStyleSheet("background-color: #FF1493; color: white;")
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.setStyleSheet("background-color: #FF69B4; color: white;")
        btn_layout.addWidget(self.ok_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.ok_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
        self.setLayout(layout)

    def get_data(self):
        return self.username_input.text(), self.password_input.text(), self.role_input.text()


# Основная панель администратора
class AdminPanel(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window  # ссылка на главное окно
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)

        # Верхние кнопки
        top_layout = QHBoxLayout()
        top_layout.setSpacing(10)

        self.logout_btn = QPushButton("Выйти")
        self.logout_btn.setStyleSheet("background-color: #FF1493; color: white; font-weight: bold;")
        self.logout_btn.clicked.connect(self.logout)
        self.refresh_services_btn = QPushButton("Обновить услуги")
        self.refresh_services_btn.setStyleSheet("background-color: #FF69B4; color: white;")
        self.refresh_services_btn.clicked.connect(self.load_services)
        self.add_service_btn = QPushButton("Добавить услугу")
        self.add_service_btn.setStyleSheet("background-color: #FF1493; color: white;")
        self.add_service_btn.clicked.connect(self.add_service)
        self.add_user_btn = QPushButton("Добавить пользователя")
        self.add_user_btn.setStyleSheet("background-color: #FF69B4; color: white;")
        self.add_user_btn.clicked.connect(self.add_user)

        top_layout.addWidget(self.logout_btn)
        top_layout.addWidget(self.refresh_services_btn)
        top_layout.addWidget(self.add_service_btn)
        top_layout.addWidget(self.add_user_btn)
        layout.addLayout(top_layout)

        # Таблица услуг
        self.services_table = QTableWidget()
        self.services_table.setColumnCount(4)
        self.services_table.setHorizontalHeaderLabels(["ID", "Название", "Категория", "Цена"])
        self.services_table.horizontalHeader().setStretchLastSection(True)
        for i in range(4):
            self.services_table.horizontalHeader().setSectionResizeMode(
                i, self.services_table.horizontalHeader().Stretch
            )
        self.services_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.services_table)

        # Таблица пользователей
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(3)
        self.users_table.setHorizontalHeaderLabels(["ID", "Имя", "Роль"])
        self.users_table.horizontalHeader().setStretchLastSection(True)
        for i in range(3):
            self.users_table.horizontalHeader().setSectionResizeMode(
                i, self.users_table.horizontalHeader().Stretch
            )
        self.users_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.users_table)

        layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        self.load_services()
        self.load_users()

    def load_services(self):
        services = fetch_query("SELECT id, name, category, price FROM services")
        self.services_table.setRowCount(len(services))
        for i, row in enumerate(services):
            for j, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignCenter)
                self.services_table.setItem(i, j, item)

    def load_users(self):
        users = fetch_query("SELECT id, username, role FROM users")
        self.users_table.setRowCount(len(users))
        for i, row in enumerate(users):
            for j, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignCenter)
                self.users_table.setItem(i, j, item)

    def add_service(self):
        dialog = AddServiceDialog(self)
        if dialog.exec():
            name, category, price = dialog.get_data()
            if not name or not category:
                show_message("Ошибка", "Все поля должны быть заполнены")
                return
            execute_query(
                "INSERT INTO services (name, category, price) VALUES (?, ?, ?)",
                (name, category, price)
            )
            show_message("Успех", "Услуга добавлена")
            self.load_services()

    def add_user(self):
        dialog = AddUserDialog(self)
        if dialog.exec():
            username, password, role = dialog.get_data()
            if not username or not password or not role:
                show_message("Ошибка", "Все поля должны быть заполнены")
                return
            execute_query(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, password, role)
            )
            show_message("Успех", "Пользователь добавлен")
            self.load_users()

    def logout(self):
        if self.main_window:
            self.main_window.logout()
