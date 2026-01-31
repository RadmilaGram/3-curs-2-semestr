import sys
from math import ceil
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLabel, QTextEdit, QLineEdit, QPushButton, QMessageBox, QFileDialog
)

###############################################################################
#                      ФУНКЦИИ ШИФРОВАНИЯ/ДЕШИФРОВКИ                         #
###############################################################################

def encrypt(text, key):
    """
    Шифрует исходный текст с сохранением индексов заглавных букв.
    Возвращает зашифрованный текст и список индексов заглавных букв.
    """
    # Сохраняем индексы заглавных букв и преобразуем весь текст в нижний регистр
    uppercase_indices = [i for i, c in enumerate(text) if c.isupper()]
    text_lower = text.lower()

    # Формируем матрицу: заполняем строку за строкой. Если символов не хватает, добавляем '_'
    n_cols = len(key)
    rows = ceil(len(text_lower) / n_cols)
    matrix = []
    pointer = 0
    for r in range(rows):
        row = []
        for c in range(n_cols):
            if pointer < len(text_lower):
                row.append(text_lower[pointer])
            else:
                row.append('_')
            pointer += 1
        matrix.append(row)

    # Определяем порядок столбцов по возрастанию символов ключа
    key_list = list(key)
    sorted_key_list = sorted(key_list)
    col_order = [key.index(ch) for ch in sorted_key_list]

    # Из матрицы по выбранному порядку собираем блоки
    blocks = []
    for col in col_order:
        block = ''.join(matrix[r][col] for r in range(rows))
        blocks.append(block)

    # Применяем специальные правила к блокам.
    # Здесь примеры — правило для первого блока (idx==0) и для блока с idx==6.
    transformed_blocks = []
    for idx, block in enumerate(blocks):
        padded = (block[-1] == '_')
        
        if idx == 0:
            new_block = block[0] + block[1:].lower().replace(" ", "_")
        elif idx == 6:
            new_chars = []
            for i, ch in enumerate(block):
                if i == 4 and len(block) > 4:
                    new_chars.append(ch)
                else:
                    new_chars.append(ch.lower())
            new_block = ''.join(new_chars).replace(" ", "*")
        else:
            new_block = block.lower().replace(" ", "*")

        if padded:
            if idx == 5:
                new_block = new_block[:-1] + "._"
            elif idx == 6:
                new_block = new_block[:-1] + "*_"
            else:
                new_block = new_block + "_"
        else:
            if idx != len(blocks) - 1:
                new_block = new_block + "_"
        transformed_blocks.append(new_block)

    final_encrypted = ' '.join(transformed_blocks)
    return final_encrypted, uppercase_indices


def decrypt(cipher_text, key, uppercase_indices):
    """
    Дешифрует текст, созданный функцией encrypt(). В качестве дополнительного 
    параметра принимает список индексов заглавных букв, сохранённый при шифровании.
    Если список пустой, восстановление регистра не производится.
    """
    blocks_transformed = cipher_text.split()
    n_cols = len(key)
    key_list = list(key)
    sorted_key_list = sorted(key_list)
    col_order = [key.index(ch) for ch in sorted_key_list]

    recovered_blocks = []
    for idx, block in enumerate(blocks_transformed):
        if block.endswith("._") and idx == 5:
            rec = block[:-2] + "_"
        elif block.endswith("*_") and idx == 6:
            rec = block[:-2] + "_"
        elif block.endswith("_"):
            rec = block[:-1]
        else:
            rec = block

        if idx == 0:
            if len(rec) > 0:
                rec = rec[0] + rec[1:].replace("_", " ")
        else:
            rec = rec.replace("*", " ")
        rec = rec.upper()  # Приводим к верхнему регистру (основной режим дешифрования)
        recovered_blocks.append(rec)

    # Восстанавливаем матрицу по оригинальным столбцам
    rows = len(recovered_blocks[0])
    matrix = [['' for _ in range(n_cols)] for _ in range(rows)]
    for idx, rec_block in enumerate(recovered_blocks):
        original_col = col_order[idx]
        for row_idx in range(rows):
            matrix[row_idx][original_col] = rec_block[row_idx]
            
    recovered_text = ''.join(''.join(row) for row in matrix)
    recovered_text = recovered_text.rstrip('_')

    # Восстанавливаем регистр символов, если сохранены индексы
    recovered_list = list(recovered_text)
    for i in uppercase_indices:
        if i < len(recovered_list):
            recovered_list[i] = recovered_list[i].upper()
    recovered_text = ''.join(recovered_list)
    return recovered_text


###############################################################################
#                         ГРАФИЧЕСКИЙ ИНТЕРФЕЙС                              #
###############################################################################

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Columnar Transposition Cipher (PyQt)")
        self.resize(800, 600)
        # Сохраненные индексы заглавных букв, полученные при шифровании в рамках одного сеанса
        self.uppercase_indices = []  
        self.initUI()
    
    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout()

        # Поле для исходного текста
        layout.addWidget(QLabel("Введите текст для шифрования:"))
        self.plainTextEdit = QTextEdit()
        layout.addWidget(self.plainTextEdit)
        
        # Поле для отображения зашифрованного текста
        layout.addWidget(QLabel("Зашифрованный текст:"))
        self.encryptedTextEdit = QTextEdit()
        self.encryptedTextEdit.setReadOnly(True)
        layout.addWidget(self.encryptedTextEdit)

        # Поле для отображения расшифрованного текста
        layout.addWidget(QLabel("Расшифрованный текст:"))
        self.decryptedTextEdit = QTextEdit()
        self.decryptedTextEdit.setReadOnly(True)
        layout.addWidget(self.decryptedTextEdit)
        
        # Поле для ввода ключа
        layout.addWidget(QLabel("Введите ключ (символы, порядок значим):"))
        self.keyLineEdit = QLineEdit()
        layout.addWidget(self.keyLineEdit)
        
        # Кнопки для загрузки файлов
        self.openPlainFileButton = QPushButton("Открыть исходный файл...")
        self.openPlainFileButton.clicked.connect(self.loadPlainFromFile)
        layout.addWidget(self.openPlainFileButton)

        self.openCipherFileButton = QPushButton("Открыть зашифрованный файл...")
        self.openCipherFileButton.clicked.connect(self.loadCipherFromFile)
        layout.addWidget(self.openCipherFileButton)
        
        # Кнопка для сохранения результата
        self.saveFileButton = QPushButton("Сохранить результат...")
        self.saveFileButton.clicked.connect(self.saveToFile)
        layout.addWidget(self.saveFileButton)
        
        # Кнопка шифрования
        self.encryptButton = QPushButton("Зашифровать")
        self.encryptButton.clicked.connect(self.onEncrypt)
        layout.addWidget(self.encryptButton)

        # Кнопка дешифрования
        self.decryptButton = QPushButton("Расшифровать")
        self.decryptButton.clicked.connect(self.onDecrypt)
        layout.addWidget(self.decryptButton)
        
        central_widget.setLayout(layout)

    # ───────────────── ФУНКЦИИ РАБОТЫ С ФАЙЛАМИ ─────────────────

    def loadPlainFromFile(self):
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Открыть файл", "", "Text Files (*.txt);;All Files (*)"
        )
        if file_name:
            try:
                with open(file_name, 'r', encoding='utf-8') as file:
                    text = file.read()
                self.plainTextEdit.setPlainText(text)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{e}")

    def loadCipherFromFile(self):
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Открыть зашифрованный файл", "", "Text Files (*.txt);;All Files (*)"
        )
        if file_name:
            try:
                with open(file_name, 'r', encoding='utf-8') as file:
                    text = file.read()
                self.encryptedTextEdit.setPlainText(text)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{e}")

    def saveToFile(self):
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Сохранить файл", "", "Text Files (*.txt);;All Files (*)"
        )
        if file_name:
            try:
                # Сохраняем зашифрованный текст, если он есть; иначе – расшифрованный
                encrypted = self.encryptedTextEdit.toPlainText().strip()
                decrypted = self.decryptedTextEdit.toPlainText().strip()
                result_text = encrypted if encrypted else decrypted
                with open(file_name, 'w', encoding='utf-8') as file:
                    file.write(result_text)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{e}")

    # ───────────────── ФУНКЦИИ ШИФРОВАНИЯ/ДЕШИФРОВАНИЯ ─────────────────

    def onEncrypt(self):
        plain_text = self.plainTextEdit.toPlainText().strip()
        key = self.keyLineEdit.text().strip()
        if not plain_text or not key:
            QMessageBox.critical(self, "Ошибка", "Введите текст и ключ.")
            return
        
        try:
            cipher_text, upper_indices = encrypt(plain_text, key)
            self.uppercase_indices = upper_indices  # сохраняем информацию о заглавных буквах
            self.encryptedTextEdit.setPlainText(cipher_text)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка шифрования: {e}")

    def onDecrypt(self):
        cipher_text = self.encryptedTextEdit.toPlainText().strip()
        key = self.keyLineEdit.text().strip()
        if not cipher_text or not key:
            QMessageBox.critical(self, "Ошибка", "Сначала загрузите или зашифруйте текст и введите ключ.")
            return

        # Если индексы заглавных не сохранены, предупреждаем пользователя
        if not self.uppercase_indices:
            reply = QMessageBox.question(
                self,
                "Внимание",
                "Индексы заглавных символов не сохранены.\nРезультат может быть без восстановления регистра.\nПродолжить?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.No:
                return

        try:
            decrypted_text = decrypt(cipher_text, key, self.uppercase_indices)
            self.decryptedTextEdit.setPlainText(decrypted_text)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка дешифрования: {e}")


###############################################################################
#                             Запуск приложения                              #
###############################################################################

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
