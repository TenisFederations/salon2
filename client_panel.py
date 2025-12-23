from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QComboBox, QCalendarWidget, QSpinBox, QSizePolicy
from PyQt5.QtCore import Qt, QDate
from database import fetch_query, execute_query
from utils import show_message

class ClientPanel(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)

        # Заголовок
        title = QLabel("Добро пожаловать! Запишитесь на услугу")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #FF1493;")
        main_layout.addWidget(title, alignment=Qt.AlignCenter)

        # Фильтр категорий
        filter_layout = QHBoxLayout()
        filter_label = QLabel("Фильтр по категории:")
        self.category_filter = QComboBox()
        self.category_filter.addItem("Все")
        for c in fetch_query("SELECT DISTINCT category FROM services"):
            self.category_filter.addItem(c[0])
        self.category_filter.currentIndexChanged.connect(self.load_services)
        filter_layout.addWidget(filter_label)
        filter_layout.addWidget(self.category_filter)
        main_layout.addLayout(filter_layout)

        # Таблица услуг
        self.services_table = QTableWidget()
        self.services_table.setColumnCount(3)
        self.services_table.setHorizontalHeaderLabels(["Название", "Категория", "Цена"])
        self.services_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        main_layout.addWidget(self.services_table)

        # Календарь и время
        calendar_layout = QHBoxLayout()
        self.calendar = QCalendarWidget()
        self.calendar.setMinimumDate(QDate.currentDate())
        calendar_layout.addWidget(self.calendar)
        time_layout = QVBoxLayout()
        time_label = QLabel("Выберите час:")
        self.hour_input = QSpinBox()
        self.hour_input.setRange(9, 20)
        time_layout.addWidget(time_label)
        time_layout.addWidget(self.hour_input)
        calendar_layout.addLayout(time_layout)
        main_layout.addLayout(calendar_layout)

        # Кнопка записи
        self.book_button = QPushButton("Записаться")
        self.book_button.setStyleSheet("background-color: #FF69B4; color: white; font-weight: bold; padding: 8px; border-radius: 5px;")
        self.book_button.clicked.connect(self.book_service)
        main_layout.addWidget(self.book_button, alignment=Qt.AlignCenter)

        # Таблица записей
        self.appointments_table = QTableWidget()
        self.appointments_table.setColumnCount(4)
        self.appointments_table.setHorizontalHeaderLabels(["Услуга", "Категория", "Дата", "Статус"])
        self.appointments_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        main_layout.addWidget(QLabel("Ваши записи:"))
        main_layout.addWidget(self.appointments_table)

        self.load_services()
        self.load_appointments()

    def load_services(self):
        category = self.category_filter.currentText()
        if category == "Все":
            services = fetch_query("SELECT id, name, category, price FROM services")
        else:
            services = fetch_query("SELECT id, name, category, price FROM services WHERE category=?", (category,))
        self.services_table.setRowCount(len(services))
        for i, row in enumerate(services):
            for j, val in enumerate(row[1:4]):
                self.services_table.setItem(i, j, QTableWidgetItem(str(val)))

    def load_appointments(self):
        appointments = fetch_query(
            "SELECT s.name, s.category, a.date, a.status FROM appointments a "
            "JOIN services s ON a.service_id=s.id "
            "WHERE a.user_id=?", (self.user_id,))
        self.appointments_table.setRowCount(len(appointments))
        for i, row in enumerate(appointments):
            for j, val in enumerate(row):
                self.appointments_table.setItem(i, j, QTableWidgetItem(str(val)))

    def book_service(self):
    # Получаем выбранную строку
        selected_row = self.services_table.currentRow()
        if selected_row == -1:
            show_message("Ошибка", "Выберите услугу")
            return

        service_name = self.services_table.item(selected_row, 0).text()
        service_category = self.services_table.item(selected_row, 1).text()

        # Получаем service_id из базы
        service = fetch_query(
            "SELECT id FROM services WHERE name=? AND category=?",
            (service_name, service_category)
        )
        if not service:
            show_message("Ошибка", "Услуга не найдена")
            return
        service_id = service[0][0]

        # Дата и час
        date_str = self.calendar.selectedDate().toString("yyyy-MM-dd")
        hour = self.hour_input.value()

        # Проверка занятости
        exists = fetch_query(
            "SELECT * FROM appointments WHERE date=? AND hour=? AND service_id=?",
            (date_str, hour, service_id)
        )
        if exists:
            show_message("Ошибка", "В это время услуга уже занята")
            return

        # Вставка записи
        execute_query(
            "INSERT INTO appointments (user_id, service_id, date, hour, status) VALUES (?, ?, ?, ?, ?)",
            (self.user_id, service_id, date_str, hour, "Ожидание")
        )

        show_message("Успех", f"Вы записаны на {service_name} {date_str} в {hour}:00")
        self.load_appointments()
