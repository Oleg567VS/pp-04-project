# Точка входа: окно входа и главное окно (пары 31, 35-37)
import sys
import os
import styles
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
)
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtCore import Qt
import db
from catalog import CatalogWidget
from orders import OrdersWindow


def normalize_role(role_name):
    # Приводим название роли к нижнему регистру
    if role_name is None:
        return "гость"
    return role_name.strip().lower()


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Вход в систему")
        self.resize(360, 200)
        self.setStyleSheet("background-color: #FFFFFF; font-family: Calibri;")
        layout = QVBoxLayout(self)
        title_label = QLabel("Вход по логину")
        self.setStyleSheet(styles.GLOBAL_STYLE)
        layout.addWidget(title_label)
        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("Логин")
        layout.addWidget(self.login_edit)
        enter_button = QPushButton("Войти")
        enter_button.setStyleSheet("background-color: #70B2AF; color: white;")
        enter_button.clicked.connect(self.try_login)
        layout.addWidget(enter_button)
        guest_button = QPushButton("Продолжить как гость")
        guest_button.clicked.connect(self.enter_as_guest)
        layout.addWidget(guest_button)

    def try_login(self):
        login = self.login_edit.text().strip()
        if not login:
            QMessageBox.warning(self, "Ошибка", "Введите логин")
            return
        user = db.check_login(login)
        if user is None:
            QMessageBox.warning(self, "Ошибка", "Неверный логин")
            return
        user_id, role_id, role_name, last_name, first_name, middle_name = user
        role = normalize_role(role_name)
        full_name = " ".join(
            part for part in (last_name, first_name, middle_name) if part
        )
        self.main_window = MainWindow(user_id, role, full_name)
        self.main_window.show()
        self.close()

    def enter_as_guest(self):
        self.main_window = MainWindow(None, "гость", "Гость")
        self.main_window.show()
        self.close()


class MainWindow(QMainWindow):
    def __init__(self, user_id, role_name, full_name):
        super().__init__()
        self.user_id = user_id
        self.role_name = role_name
        self.setWindowTitle("Каталог товаров — главное окно")
        self.resize(1000, 700)
        self.setStyleSheet(styles.GLOBAL_STYLE)
        central = QWidget()
        layout_main = QVBoxLayout(central)
        # Шапка: логотип, ФИО справа, кнопка выхода (пары 31, 37)
        header = QWidget()
        header.setStyleSheet("background-color: #D2F6E7;")
        layout_header = QHBoxLayout(header)
        logo_label = QLabel()
        if os.path.exists("resources/logo.png"):
            logo_label.setPixmap(
                QPixmap("resources/logo.png").scaled(
                    40, 40, Qt.KeepAspectRatio
                )
            )
        else:
            logo_label.setText("LOGO")
        layout_header.addWidget(logo_label)
        title_label = QLabel("Каталог товаров")
        title_label.setStyleSheet("font-weight: bold; font-size: 16px;")
        layout_header.addWidget(title_label)
        layout_header.addStretch()
        # «Заказы» только для менеджера и администратора (пара 36)
        if self.role_name in ("менеджер", "администратор"):
            orders_button = QPushButton("Заказы")
            orders_button.setStyleSheet("background-color: #70B2AF; color: white;")
            orders_button.clicked.connect(self.open_orders)
            layout_header.addWidget(orders_button)
        name_label = QLabel(full_name)
        name_label.setStyleSheet("font-weight: bold;")
        layout_header.addWidget(name_label)
        exit_button = QPushButton("Выход")
        exit_button.clicked.connect(self.confirm_exit)
        layout_header.addWidget(exit_button)
        layout_main.addWidget(header)
        self.catalog = CatalogWidget(self.role_name, user_id)
        layout_main.addWidget(self.catalog)
        self.setCentralWidget(central)

    def open_orders(self):
        self.orders_window = OrdersWindow(self.role_name)
        self.orders_window.show()

    def confirm_exit(self):
        reply = QMessageBox.question(
            self, "Выход", "Выйти на экран входа?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()


if __name__ == "__main__":
    db.init_pool()
    app = QApplication(sys.argv)
    if os.path.exists("resources/icon.ico"):
        app.setWindowIcon(QIcon("resources/icon.ico"))
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec())
