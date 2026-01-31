from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QTextEdit, QLineEdit, QFileDialog
import sys

def encrypt(text, key):
    """
    Шифрование перестановочным методом по столбцам,
    при котором результат выдается в формате:
      col1_ col2_ col3_ ...
    где colN - символы столбца, прочитанные сверху вниз,
    а в конце каждого столбца добавляется '_'.
    """
    try:
        # Преобразуем ключ в список индексов (0-based)
        # Например, key='3142' -> key_order=[2,0,3,1]
        # но здесь удобнее сразу сделать (k-1)
        key_order = [int(k) - 1 for k in key]
        num_cols = len(key_order)

        # Определяем, сколько строк нужно
        from math import ceil
        num_rows = ceil(len(text) / num_cols)

        # Дополняем текст символами '_', чтобы заполнить всю таблицу
        padding_needed = num_rows * num_cols - len(text)
        text += "_" * padding_needed

        # Заполняем таблицу построчно
        table = []
        idx = 0
        for _ in range(num_rows):
            row = []
            for _ in range(num_cols):
                row.append(text[idx])
                idx += 1
            table.append(row)

        # Узнаём, в каком порядке нужно брать столбцы (сортируем key_order по возрастанию)
        # sorted_cols = список индексов столбцов в том порядке, в каком нужно их выводить
        sorted_cols = sorted(range(num_cols), key=lambda x: key_order[x])

        # Формируем выходные столбцы
        # Для каждого столбца (в порядке sorted_cols) читаем символы сверху вниз
        # и добавляем '_' в конце
        encrypted_columns = []
        for col_idx in sorted_cols:
            col_str = ""
            for row_idx in range(num_rows):
                col_str += table[row_idx][col_idx]
            col_str += "_"  # добавляем подчёркивание в конец столбца
            encrypted_columns.append(col_str)

        # Соединяем столбцы пробелами
        return " ".join(encrypted_columns)

    except Exception as e:
        return f"Ошибка шифрования: {str(e)}"


def decrypt(ciphertext, key):
    """
    Дешифрование для формата:
      col1_ col2_ col3_ ...
    где у каждого столбца в конце стоит '_', а столбцы разделены пробелами.
    """
    try:
        # Преобразуем ключ в список индексов (0-based)
        key_order = [int(k) - 1 for k in key]
        num_cols = len(key_order)

        # Разделяем строку на столбцы
        columns = ciphertext.strip().split()
        # Проверяем, что столбцов столько же, сколько символов в ключе
        if len(columns) != num_cols:
            return (f"Ошибка: Количество столбцов ({len(columns)}) "
                    f"не совпадает с длиной ключа ({num_cols})!")

        # Убираем завершающий '_' у каждого столбца
        for i in range(len(columns)):
            columns[i] = columns[i].rstrip('_')

        # Определяем, сколько строк у нас будет
        # (берём максимальную длину из всех столбцов, т.к. они могут быть не одинаковы)
        num_rows = max(len(col) for col in columns)

        # Определяем порядок столбцов при сортировке (так, как мы делали при шифровании)
        sorted_cols = sorted(range(num_cols), key=lambda x: key_order[x])

        # Создаём пустую таблицу
        table = [[""] * num_cols for _ in range(num_rows)]

        # Раскладываем символы столбцов по исходным позициям
        # i — индекс столбца в отсортированном порядке
        # col_idx — реальный индекс в исходном порядке
        for i, col_idx in enumerate(sorted_cols):
            col_data = columns[i]
            for row_idx, ch in enumerate(col_data):
                table[row_idx][col_idx] = ch

        # Читаем таблицу построчно
        decrypted_text = ""
        for row_idx in range(num_rows):
            for col_idx in range(num_cols):
                decrypted_text += table[row_idx][col_idx]

        # Убираем лишние '_' в конце (которые могли быть добавлены при шифровании)
        decrypted_text = decrypted_text.rstrip('_')

        return decrypted_text

    except Exception as e:
        return f"Ошибка расшифровки: {str(e)}"


class CipherApp(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Перестановочный шифр по столбцам")
        self.setGeometry(100, 100, 400, 400)

        layout = QVBoxLayout()

        self.text_input = QTextEdit(self)
        self.text_input.setPlaceholderText("Введите текст для шифрования/дешифрования")
        layout.addWidget(self.text_input)

        self.key_input = QLineEdit(self)
        self.key_input.setPlaceholderText("Введите ключ (например, 2635714)")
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
        result = encrypt(text, key)
        self.result_output.setText(result)

    def decrypt_text(self):
        text = self.text_input.toPlainText()
        key = self.key_input.text()
        result = decrypt(text, key)
        self.result_output.setText(result)

    def load_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", 
                                                   "Text Files (*.txt);;All Files (*)")
        if file_name:
            with open(file_name, 'r', encoding='utf-8') as file:
                self.text_input.setText(file.read())

    def save_file(self):
        file_name, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", "",
                                                   "Text Files (*.txt);;All Files (*)")
        if file_name:
            with open(file_name, 'w', encoding='utf-8') as file:
                file.write(self.result_output.toPlainText())


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = CipherApp()
    window.show()
    sys.exit(app.exec())
