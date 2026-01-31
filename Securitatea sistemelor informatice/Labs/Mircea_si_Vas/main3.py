from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QTextEdit, QLineEdit, QFileDialog
import sys

def encrypt(text, key):
    try:
        key_order = [int(k) - 1 for k in key]  # Преобразуем ключ в индексы (0-based)
        num_cols = len(key)
        num_rows = (len(text) + num_cols - 1) // num_cols  # Вычисляем количество строк

        # Дополняем текст символами "_", чтобы заполнить таблицу
        text += "_" * (num_rows * num_cols - len(text))

        # Заполняем таблицу построчно
        table = [list(text[i * num_cols:(i + 1) * num_cols]) for i in range(num_rows)]

        # Переставляем колонки по ключу
        sorted_cols = sorted(enumerate(key_order), key=lambda x: x[1])
        sorted_indices = [col[0] for col in sorted_cols]

        # Создаем список колонок в новом порядке
        encrypted_columns = [''.join([row[i] for row in table]) + '_' for i in sorted_indices]

        return ' '.join(encrypted_columns)
    except Exception as e:
        return f"Ошибка шифрования: {str(e)}"

def decrypt(text, key):
    try:
        key_order = [int(k) - 1 for k in key]  # Преобразуем ключ в индексы (0-based)
        num_cols = len(key)

        # Разделяем зашифрованный текст по пробелам и убираем лишние '_'
        columns = [col.rstrip('_') for col in text.strip().split(' ')]

        # Проверяем, что количество столбцов соответствует ключу
        if len(columns) != num_cols:
            return f"Ошибка: Количество столбцов ({len(columns)}) не совпадает с длиной ключа ({num_cols})!"

        # Определяем количество строк
        num_rows = max(len(col) for col in columns)

        # Создаём пустую таблицу
        table = [['' for _ in range(num_cols)] for _ in range(num_rows)]

        # Восстанавливаем порядок колонок
        sorted_indices = sorted(range(len(key_order)), key=lambda x: key_order[x])

        # Заполняем таблицу по исходному порядку столбцов
        for sorted_idx, orig_idx in enumerate(sorted_indices):
            column_data = columns[sorted_idx]
            for row_idx in range(len(column_data)):
                table[row_idx][orig_idx] = column_data[row_idx]

        # Восстанавливаем текст, убираем лишние "_"
        decrypted_text = ''.join([''.join(row) for row in table]).rstrip('_')

        return decrypted_text
    except Exception as e:
        return f"Ошибка расшифровки: {str(e)}"

class CipherApp(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Шифр Мирчи и Василия")
        self.setGeometry(100, 100, 400, 400)

        layout = QVBoxLayout()

        self.text_input = QTextEdit(self)
        self.text_input.setPlaceholderText("Введите текст")
        layout.addWidget(self.text_input)

        self.key_input = QLineEdit(self)
        self.key_input.setPlaceholderText("Введите ключ (например, 3142)")
        layout.addWidget(self.key_input)

        self.encrypt_button = QPushButton("Зашифровать", self)
        self.encrypt_button.clicked.connect(self.encrypt_text)
        layout.addWidget(self.encrypt_button)

        self.decrypt_button = QPushButton("Расшифровать", self)
        self.decrypt_button.clicked.connect(self.decrypt_text)
        layout.addWidget(self.decrypt_button)

        self.load_button = QPushButton("Загрузить файл", self)
        self.load_button.clicked.connect(self.load_file)
        layout.addWidget(self.load_button)

        self.save_button = QPushButton("Сохранить файл", self)
        self.save_button.clicked.connect(self.save_file)
        layout.addWidget(self.save_button)

        self.result_output = QTextEdit(self)
        self.result_output.setPlaceholderText("Результат")
        layout.addWidget(self.result_output)

        self.setLayout(layout)

    def encrypt_text(self):
        text = self.text_input.toPlainText()
        key = self.key_input.text()
        self.result_output.setText(encrypt(text, key))

    def decrypt_text(self):
        text = self.text_input.toPlainText()
        key = self.key_input.text()
        self.result_output.setText(decrypt(text, key))

    def load_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", "Text Files (*.txt);;All Files (*)")
        if file_name:
            with open(file_name, 'r', encoding='utf-8') as file:
                self.text_input.setText(file.read())

    def save_file(self):
        file_name, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", "", "Text Files (*.txt);;All Files (*)")
        if file_name:
            with open(file_name, 'w', encoding='utf-8') as file:
                file.write(self.result_output.toPlainText())

if __name__ == '__main__':
    qt_app = QApplication(sys.argv)
    window = CipherApp()
    window.show()
    qt_app.exec()