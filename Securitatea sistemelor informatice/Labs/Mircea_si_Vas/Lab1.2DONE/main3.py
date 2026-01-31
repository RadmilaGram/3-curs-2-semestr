import sys
from math import ceil
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLabel, QTextEdit, QLineEdit, QPushButton, QMessageBox, QFileDialog
)

def get_suffix(idx):
    return "_"

def encrypt(text, key):
    """
    Шифрует текст по следующим шагам:
      1. Замена пробелов на '*'.
      2. Запись текста (после замены) в матрицу по строкам 
         (число столбцов = длина ключа).
      3. Определение порядка столбцов согласно сортировке символов ключа.
      4. Чтение каждого столбца как блока и переупорядочивание блоков согласно col_order.
      5. К каждому блоку добавляется _ 
      6. Блоки объединяются в строку, разделённую пробелами.
    """
    # 1. Замена пробелов на "*"
    text = text.replace(" ", "*")
    
    # 2. Формирование матрицы
    n_cols = len(key)
    rows = ceil(len(text) / n_cols)
    matrix = []
    pointer = 0
    for _ in range(rows):
        row = []
        for _ in range(n_cols):
            if pointer < len(text):
                row.append(text[pointer])
            else:
                row.append("")  # если текст закончился, оставляем ячейку пустой
            pointer += 1
        matrix.append(row)
    
    # 3. Определение порядка столбцов по ключу:
    # порядок столбцов определяется сортировкой символов ключа.
    key_list = list(key)
    sorted_key_list = sorted(key_list)
    # для каждого символа из отсортированного списка берём его (первый) индекс в исходном ключе
    col_order = [key.index(ch) for ch in sorted_key_list]
    
    # 4. Считываем столбцы из матрицы (естественный порядок: 0..n_cols-1)
    blocks = []
    for col in range(n_cols):
        block = ""
        for r in range(rows):
            block += matrix[r][col]
        blocks.append(block)
    
    # 5. Переупорядочиваем блоки согласно col_order
    final_blocks = [blocks[i] for i in col_order]
    
    # 6. Для каждого блока добавляем суффикс согласно его позиции в отсортированном порядке
    transformed_blocks = [block + get_suffix(idx) for idx, block in enumerate(final_blocks)]
    
    # Итоговый шифротекст – блоки, разделённые пробелом
    cipher_text = " ".join(transformed_blocks)
    return cipher_text

def decrypt(cipher_text, key):
    """
    Дешифрует текст, зашифрованный функцией encrypt:
      1. Разбиение зашифрованного текста на блоки (по пробелу).
      2. Из каждого блока удаляется суффикс:
         – Если длина блока >=2 и предпоследний символ равен '*' или '.', 
           удаляем 2 последних символа (это двухсимвольный суффикс).
         – Иначе, если блок заканчивается на "_", удаляем последний символ (односивольный суффикс).
      3. Вычисление порядка столбцов (col_order) так же, как при шифровании.
      4. Восстановление исходного порядка блоков (обратная перестановка).
      5. Формирование матрицы, чтение текста по строкам и замена '*' обратно на пробелы.
    """
    final_blocks = cipher_text.split()
    n_cols = len(key)
    if len(final_blocks) != n_cols:
        raise ValueError("Количество блоков не соответствует длине ключа!")
    
    processed_blocks = []
    for block in final_blocks:
        # Если длина блока >= 2 и его предпоследний символ равен '*' или '.',
        # считаем, что добавлен двухсимвольный суффикс и удаляем два последних символа.
        if len(block) >= 2 and block[-2] in {"*", "."}:
            processed_blocks.append(block[:-2])
        elif block.endswith("_"):
            processed_blocks.append(block[:-1])
        else:
            processed_blocks.append(block)
    
    # Определяем порядок столбцов так же, как в функции encrypt
    key_list = list(key)
    sorted_key_list = sorted(key_list)
    col_order = [key.index(ch) for ch in sorted_key_list]
    
    # Восстанавливаем исходный порядок блоков:
    # processed_blocks[i] изначально соответствует столбцу с индексом col_order[i]
    blocks_original = [None] * n_cols
    for i, orig in enumerate(col_order):
        blocks_original[orig] = processed_blocks[i]
    
    # Определяем число строк – максимум длины блоков
    rows = max(len(b) for b in blocks_original)
    
    # Формируем матрицу: каждый столбец – один блок
    matrix = [["" for _ in range(n_cols)] for _ in range(rows)]
    for col in range(n_cols):
        block = blocks_original[col]
        for r in range(rows):
            matrix[r][col] = block[r] if r < len(block) else ""
    
    # Считываем текст из матрицы по строкам
    recovered = ""
    for r in range(rows):
        recovered += "".join(matrix[r])
    # Замена звёздочек обратно на пробелы
    recovered = recovered.replace("*", " ")
    return recovered

###############################################################################
#                           ГРАФИЧЕСКИЙ ИНТЕРФЕЙС                              #
###############################################################################

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Шифратор/Дешифратор (PyQt5)")
        self.resize(800, 600)
        self.initUI()
    
    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Введите текст для шифрования:"))
        self.plainTextEdit = QTextEdit()
        layout.addWidget(self.plainTextEdit)
        
        layout.addWidget(QLabel("Зашифрованный текст:"))
        self.encryptedTextEdit = QTextEdit()
        layout.addWidget(self.encryptedTextEdit)
        
        layout.addWidget(QLabel("Расшифрованный текст:"))
        self.decryptedTextEdit = QTextEdit()
        self.decryptedTextEdit.setReadOnly(True)
        layout.addWidget(self.decryptedTextEdit)
        
        layout.addWidget(QLabel("Введите ключ (например, 241365):"))
        self.keyLineEdit = QLineEdit()
        layout.addWidget(self.keyLineEdit)
        
        # Кнопки для работы с файлами
        self.openPlainFileButton = QPushButton("Открыть исходный файл...")
        self.openPlainFileButton.clicked.connect(self.loadPlainFromFile)
        layout.addWidget(self.openPlainFileButton)
        
        self.openCipherFileButton = QPushButton("Открыть зашифрованный файл...")
        self.openCipherFileButton.clicked.connect(self.loadCipherFromFile)
        layout.addWidget(self.openCipherFileButton)
        
        self.saveFileButton = QPushButton("Сохранить результат...")
        self.saveFileButton.clicked.connect(self.saveToFile)
        layout.addWidget(self.saveFileButton)
        
        # Кнопки шифрования и дешифрования
        self.encryptButton = QPushButton("Зашифровать")
        self.encryptButton.clicked.connect(self.onEncrypt)
        layout.addWidget(self.encryptButton)
        
        self.decryptButton = QPushButton("Расшифровать")
        self.decryptButton.clicked.connect(self.onDecrypt)
        layout.addWidget(self.decryptButton)
        
        central_widget.setLayout(layout)
    
    # Методы работы с файлами
    def loadPlainFromFile(self):
        fn, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", "Text Files (*.txt);;All Files (*)")
        if fn:
            try:
                with open(fn, "r", encoding="utf-8") as f:
                    data = f.read()
                self.plainTextEdit.setPlainText(data)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{e}")
    
    def loadCipherFromFile(self):
        fn, _ = QFileDialog.getOpenFileName(self, "Открыть зашифрованный файл", "", "Text Files (*.txt);;All Files (*)")
        if fn:
            try:
                with open(fn, "r", encoding="utf-8") as f:
                    data = f.read()
                self.encryptedTextEdit.setPlainText(data)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{e}")
    
    def saveToFile(self):
        fn, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", "", "Text Files (*.txt);;All Files (*)")
        if fn:
            try:
                enc = self.encryptedTextEdit.toPlainText().strip()
                dec = self.decryptedTextEdit.toPlainText().strip()
                res = enc if enc else dec
                with open(fn, "w", encoding="utf-8") as f:
                    f.write(res)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{e}")
    
    # Методы шифрования/дешифрования
    def onEncrypt(self):
        plain_text = self.plainTextEdit.toPlainText()
        key = self.keyLineEdit.text().strip()
        if not plain_text or not key:
            QMessageBox.critical(self, "Ошибка", "Введите текст и ключ.")
            return
        try:
            ciph = encrypt(plain_text, key)
            self.encryptedTextEdit.setPlainText(ciph)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка шифрования:\n{e}")
    
    def onDecrypt(self):
        ciph = self.encryptedTextEdit.toPlainText().strip()
        key = self.keyLineEdit.text().strip()
        if not ciph or not key:
            QMessageBox.critical(self, "Ошибка", "Введите зашифрованный текст и ключ.")
            return
        try:
            dec = decrypt(ciph, key)
            self.decryptedTextEdit.setPlainText(dec)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка дешифрования:\n{e}")

###############################################################################
#                               Запуск приложения                             #
###############################################################################

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
