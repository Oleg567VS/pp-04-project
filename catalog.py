# Каталог: карточки, подсветка, поиск, фильтр, сортировка (пары 33-42)
import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QLineEdit, QComboBox, QPushButton, QMessageBox, QInputDialog
)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt
import db

COLOR_DISCOUNT = "#2E8B57"  # подсветка скидки > 15% (пара 38)
COLOR_EMPTY = "#ADD8E6"  # подсветка нет на складе (пара 40)
DISCOUNT_PERCENT = 25  # размер скидки (пара 29)


def get_discount_percent(base_price, product_id):
    # Скидка 25%, если заказов за последние 30 дней не было
    if base_price is None:
        return 0
    if db.has_recent_orders(product_id):
        return 0
    return DISCOUNT_PERCENT


class CatalogWidget(QWidget):
    def __init__(self, role_name, user_id):
        super().__init__()
        self.role_name = role_name
        self.user_id = user_id
        self.categories = db.get_categories()
        self.setup_ui()
        self.refresh_cards()

    def setup_ui(self):
        layout_main = QVBoxLayout(self)
        layout_main.setContentsMargins(10, 10, 10, 10)
        # Панель поиска, фильтра и сортировки (пара 42)
        self.controls_widget = QWidget()
        layout_controls = QHBoxLayout(self.controls_widget)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Поиск по наименованию и описанию")
        self.search_edit.textChanged.connect(self.refresh_cards)
        layout_controls.addWidget(self.search_edit, stretch=2)
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(
            ["Без сортировки", "По возрастанию цены", "По убыванию цены"]
        )
        self.sort_combo.currentIndexChanged.connect(self.refresh_cards)
        layout_controls.addWidget(self.sort_combo)
        self.category_combo = QComboBox()
        # «Все категории» всегда первым пунктом
        self.category_combo.addItem("Все категории", None)
        for category_id, category_name in self.categories:
            self.category_combo.addItem(category_name, category_id)
        self.category_combo.currentIndexChanged.connect(self.refresh_cards)
        layout_controls.addWidget(self.category_combo)
        layout_main.addWidget(self.controls_widget)
        # Гость не видит поиск, фильтр и сортировку (пара 36)
        if self.role_name == "гость":
            self.controls_widget.hide()
        # Белая область прокрутки с карточками
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("background-color: #FFFFFF;")
        self.cards_container = QWidget()
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setAlignment(Qt.AlignTop)
        self.cards_layout.setSpacing(10)
        self.scroll_area.setWidget(self.cards_container)
        layout_main.addWidget(self.scroll_area)

    def refresh_cards(self):
        # Перестраивает карточки (поиск и фильтр работают в реальном времени)
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        search_text = self.search_edit.text().strip()
        sort_modes = {0: None, 1: "asc", 2: "desc"}
        sort_mode = sort_modes[self.sort_combo.currentIndex()]
        category_id = self.category_combo.currentData()
        rows = db.get_products(search_text, category_id, sort_mode)
        if rows is None:
            error_label = QLabel("Ошибка загрузки каталога — смотрите терминал")
            error_label.setStyleSheet("color: red;")
            self.cards_layout.addWidget(error_label)
            return
        if not rows:
            empty_label = QLabel("Товары не найдены")
            self.cards_layout.addWidget(empty_label)
            return
        for row in rows:
            card = self.create_card(row)
            self.cards_layout.addWidget(card)

    def create_card(self, row):
        # Карточка товара по макету из пары 33
        (product_id, product_name, category_name, manufacture_name,
         subcategory, base_price, img, total_quantity) = row
        card = QWidget()
        card.setStyleSheet(
            "background-color: #FFFFFF; border: 1px solid #CCCCCC; "
            "border-radius: 6px;"
        )
        layout_card = QHBoxLayout(card)
        # Фото товара с заглушкой picture.png (пара 34)
        image_label = QLabel()
        image_label.setFixedSize(100, 100)
        image_label.setStyleSheet("background-color: #EEEEEE;")
        pixmap = None
        if img:
            image_path = os.path.join("resources", img)
            if os.path.exists(image_path):
                pixmap = QPixmap(image_path)
        if pixmap is None:
            stub_path = os.path.join("resources", "picture.png")
            if os.path.exists(stub_path):
                pixmap = QPixmap(stub_path)
        if pixmap is not None:
            image_label.setPixmap(
                pixmap.scaled(100, 100, Qt.KeepAspectRatio)
            )
        layout_card.addWidget(image_label)
        # Текстовая часть
        layout_text = QVBoxLayout()
        name_label = QLabel(f"{manufacture_name or '—'} | {product_name}")
        name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout_text.addWidget(name_label)
        category_label = QLabel(f"Категория: {category_name or '—'}")
        layout_text.addWidget(category_label)
        quantity_label = QLabel(f"Количество: {total_quantity}")
        layout_text.addWidget(quantity_label)
        composition_label = QLabel(f"Состав: {subcategory or '—'}")
        layout_text.addWidget(composition_label)
        layout_card.addLayout(layout_text, stretch=1)
        # Цены: старая перечёркнута красным, новая чёрным (пара 39)
        discount = get_discount_percent(base_price, product_id)
        price_label = QLabel()
        price_label.setStyleSheet("font-size: 14px;")
        if base_price is not None and discount > 0:
            old_price = f"{base_price:.2f} ₽"
            new_price = base_price * (100 - discount) / 100
            price_label.setText(
                f"<s style='color: red;'>{old_price}</s><br>"
                f"<b>{new_price:.2f} ₽</b>"
            )
        elif base_price is not None:
            price_label.setText(f"<b>{base_price:.2f} ₽</b>")
        else:
            price_label.setText("Цена не указана")
        layout_card.addWidget(price_label)
        # Подсветка: сначала склад, потом скидка (пары 38, 40)
        if total_quantity == 0:
            card.setStyleSheet(
                "background-color: " + COLOR_EMPTY + "; "
                "border: 1px solid #CCCCCC; border-radius: 6px;"
            )
        elif discount > 15:
            card.setStyleSheet(
                "background-color: " + COLOR_DISCOUNT + "; "
                "border-radius: 6px;"
            )
        # Кнопка заказа для авторизованных (пара 45)
        if self.role_name != "гость":
            order_button = QPushButton("В заказ")
            order_button.setStyleSheet("background-color: #70B2AF; color: white;")
            order_button.clicked.connect(
                lambda: self.make_order(product_id, product_name)
            )
            layout_card.addWidget(order_button)
        return card

    def make_order(self, product_id, product_name):
        # Оформление заказа с подтверждением
        quantity, ok = QInputDialog.getInt(
            self, "Оформление заказа",
            f"Количество «{product_name}»:", 1, 1, 100
        )
        if not ok:
            return
        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Оформить заказ на «{product_name}» ({quantity} шт.)?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return
        success = db.create_order(self.user_id, product_id, quantity)
        if success:
            QMessageBox.information(self, "Готово", "Заказ оформлен")
        else:
            QMessageBox.warning(
                self, "Ошибка", "Недостаточно товара на складе"
            )
        self.refresh_cards()
