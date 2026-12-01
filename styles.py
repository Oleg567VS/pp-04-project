# Цвета и шрифты по руководству стиля ДЭ (пара 41)
STYLE_BACKGROUND_MAIN = "#FFFFFF"  # основной фон
STYLE_BACKGROUND_ADD = "#D2F6E7"  # дополнительный фон
STYLE_ACCENT = "#70B2AF"  # акцентирование

# Глобальный стиль: явные цвета текста и фона для полей ввода
GLOBAL_STYLE = """
QMainWindow, QWidget {
    background-color: #FFFFFF;
    font-family: Calibri;
    color: #000000;
}
QLineEdit {
    background-color: #FFFFFF;
    color: #000000;
    border: 1px solid #70B2AF;
    border-radius: 4px;
    padding: 4px;
}
QComboBox {
    background-color: #FFFFFF;
    color: #000000;
    border: 1px solid #70B2AF;
    border-radius: 4px;
    padding: 4px;
}
QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #000000;
    selection-background-color: #70B2AF;
    selection-color: #FFFFFF;
}
QLabel {
    color: #000000;
}
QPushButton {
    color: #000000;
}
"""
