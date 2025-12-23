from PyQt5.QtWidgets import QWidget, QTableWidget, QTableWidgetItem, QHeaderView

class FontScaler:
    """
    Глобальное масштабирование шрифтов всех виджетов, включая таблицы.
    Работает многократно и корректно уменьшает.
    """
    def __init__(self, root_widget: QWidget, step=2, min_size=6):
        self.root = root_widget
        self.step = step
        self.min_size = min_size
        self.scale = 0  # текущий коэффициент масштабирования
        self.base_fonts = {}  # базовый размер шрифта для каждого виджета
        self.base_row_heights = {}  # базовая высота строки для таблиц

    def increase_font(self):
        self.scale += 1
        self._apply_scale()

    def decrease_font(self):
        self.scale -= 1
        self._apply_scale()

    def _apply_scale(self):
        self._scale_widget(self.root)

    def _scale_widget(self, widget):
        # Сохраняем исходный шрифт
        if widget not in self.base_fonts:
            font = widget.font()
            self.base_fonts[widget] = font.pointSize() or 12

        base_size = self.base_fonts[widget]
        new_size = max(self.min_size, base_size + self.scale * self.step)
        font = widget.font()
        font.setPointSize(new_size)
        widget.setFont(font)

        # Для таблиц масштабируем строки и ячейки
        if isinstance(widget, QTableWidget):
            header = widget.horizontalHeader()
            for i in range(widget.columnCount()):
                header.setSectionResizeMode(i, QHeaderView.Stretch)
                h_item = widget.horizontalHeaderItem(i)
                if h_item:
                    h_item.setFont(font)

            for row in range(widget.rowCount()):
                # Сохраняем исходную высоту строки
                if (widget, row) not in self.base_row_heights:
                    self.base_row_heights[(widget, row)] = widget.rowHeight(row)

                base_height = self.base_row_heights[(widget, row)]
                widget.setRowHeight(row, base_height + self.scale * self.step)

                for col in range(widget.columnCount()):
                    item = widget.item(row, col)
                    if item:
                        item.setFont(font)

        # Рекурсивно масштабируем дочерние виджеты
        for child in widget.findChildren(QWidget):
            if child != widget:
                self._scale_widget(child)

        # Масштабируем дочерние виджеты
        for child in widget.findChildren(QWidget):
            if child != widget:
                self._scale_widget(child)