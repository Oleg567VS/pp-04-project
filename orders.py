# Просмотр, удаление и правка заказов (пара 45)
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QInputDialog
)
import db


class OrdersWindow(QWidget):
    def __init__(self, role_name):
        super().__init__()
        self.role_name = role_name
        self.setWindowTitle("Заказы")
        self.resize(800, 500)
        layout = QVBoxLayout(self)
        info_label = QLabel("Список заказов")
        info_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(info_label)
        self.table = QTableWidget()
        layout.addWidget(self.table)
        buttons_layout = QHBoxLayout()
        delete_button = QPushButton("Удалить заказ")
        delete_button.clicked.connect(self.delete_selected)
        buttons_layout.addWidget(delete_button)
        # Правка доступна только администратору (пара 36)
        if self.role_name == "администратор":
            edit_button = QPushButton("Изменить количество")
            edit_button.clicked.connect(self.edit_selected)
            buttons_layout.addWidget(edit_button)
        layout.addLayout(buttons_layout)
        self.load_orders()

    def load_orders(self):
        rows = db.get_orders()
        self.table.setRowCount(len(rows))
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            ["№", "Дата", "Покупатель", "Сумма"]
        )
        for row_index, row in enumerate(rows):
            for col_index, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                self.table.setItem(row_index, col_index, item)
        self.table.resizeColumnsToContents()

    def delete_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите заказ в таблице")
            return
        order_id = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Удалить заказ №{order_id}?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            db.delete_order(order_id)
            self.load_orders()

    def edit_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите заказ в таблице")
            return
        order_id = int(self.table.item(row, 0).text())
        quantity, ok = QInputDialog.getInt(
            self, "Правка заказа", "Новое количество товара:", 1, 1, 100
        )
        if not ok:
            return
        db.update_order_item(order_id, quantity)
        self.load_orders()
