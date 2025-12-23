from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, 
    QPushButton, QSizePolicy, QLabel, QSpacerItem
)
from PyQt5.QtCore import Qt
from database import fetch_query, execute_query
from utils import show_message

class EmployeePanel(QWidget):
    def __init__(self, employee_id):
        super().__init__()
        self.employee_id = employee_id
        self.init_ui()

    def init_ui(self):
        # Главный вертикальный лэйаут
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        self.setLayout(main_layout)

        # Заголовок панели
        title = QLabel("Ваши записи")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            color: #FF1493;
        """)
        title.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        main_layout.addWidget(title)

        # Таблица записей
        self.appointments_table = QTableWidget()
        self.appointments_table.setColumnCount(5)
        self.appointments_table.setHorizontalHeaderLabels(
            ["ID", "Клиент", "Услуга", "Дата", "Статус"]
        )
        self.appointments_table.horizontalHeader().setStretchLastSection(True)
        for i in range(5):
            self.appointments_table.horizontalHeader().setSectionResizeMode(
                i, self.appointments_table.horizontalHeader().Stretch
            )
        self.appointments_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.appointments_table.setSelectionBehavior(self.appointments_table.SelectRows)
        main_layout.addWidget(self.appointments_table)

        # Кнопки действий
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.approve_btn = QPushButton("Одобрить")
        self.approve_btn.setStyleSheet("""
            background-color: #FF69B4; 
            color: white; 
            font-size: 16px;
            padding: 8px;
        """)
        self.approve_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.approve_btn.clicked.connect(self.approve_appointment)

        self.complete_btn = QPushButton("Выполнено")
        self.complete_btn.setStyleSheet("""
            background-color: #FF1493; 
            color: white; 
            font-size: 16px;
            padding: 8px;
        """)
        self.complete_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.complete_btn.clicked.connect(self.complete_appointment)

        btn_layout.addWidget(self.approve_btn)
        btn_layout.addWidget(self.complete_btn)

        main_layout.addLayout(btn_layout)

        # Добавим нижний spacer для адаптивности
        main_layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Загрузка данных
        self.load_appointments()

    def load_appointments(self):
        # Загружаем записи для мастера (только свои)
        appts = fetch_query(
            "SELECT a.id, u.username, s.name, a.date, a.status "
            "FROM appointments a "
            "JOIN users u ON a.user_id = u.id "
            "JOIN services s ON a.service_id = s.id "
            "WHERE a.service_id IN (SELECT id FROM services) "
        )
        self.appointments_table.setRowCount(len(appts))
        for i, row in enumerate(appts):
            for j, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignCenter)
                self.appointments_table.setItem(i, j, item)

    def get_selected_appointment_id(self):
        row = self.appointments_table.currentRow()
        if row == -1:
            show_message("Ошибка", "Выберите запись")
            return None
        return int(self.appointments_table.item(row, 0).text())

    def approve_appointment(self):
        appointment_id = self.get_selected_appointment_id()
        if appointment_id is None:
            return
        execute_query("UPDATE appointments SET status='Одобрено' WHERE id=?", (appointment_id,))
        show_message("Успех", "Запись одобрена")
        self.load_appointments()

    def complete_appointment(self):
        appointment_id = self.get_selected_appointment_id()
        if appointment_id is None:
            return
        execute_query("UPDATE appointments SET status='Выполнено' WHERE id=?", (appointment_id,))
        show_message("Успех", "Запись отмечена как выполненная")
        self.load_appointments()
