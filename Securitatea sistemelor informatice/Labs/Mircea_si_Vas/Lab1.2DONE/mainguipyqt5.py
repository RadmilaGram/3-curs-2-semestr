import sys
from math import ceil
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLabel, QTextEdit, QLineEdit, QPushButton, QMessageBox
)

# Функция шифрования с обратимым форматированием
def encrypt(text, key):
    # Формирование матрицы: заполняем текст по строкам, если символов не хватает – добавляем '_'
    matrix = []
    pointer = 0
    n_cols = len(key)
    rows = ceil(len(text) / n_cols)
    for i in range(rows):
        row = []
        for j in range(n_cols):
            if pointer < len(text):
                row.append(text[pointer])
            else:
                row.append('_')
            pointer += 1
        matrix.append(row)
    
    # Определяем порядок столбцов по возрастанию символов ключа
    keyList = list(key)
    sortedKeyList = sorted(keyList)
    col_order = [key.index(d) for d in sortedKeyList]
    
    # Считываем блоки по столбцам в порядке col_order
    blocks = []
    for col in col_order:
        block = ''.join(matrix[i][col] for i in range(rows))
        blocks.append(block)
    
    # Преобразуем каждый блок согласно заданным правилам
    transformed_blocks = []
    for idx, block in enumerate(blocks):
        orig_col = col_order[idx]
        padded = (block[-1] == '_')
        
        if orig_col == 0:
            new_block = block[0] + block[1:].lower()
            new_block = new_block.replace(" ", "_")
        elif orig_col == 6:
            new_chars = []
            for i, ch in enumerate(block):
                if i == 4 and len(block) > 4:
                    new_chars.append(ch)
                else:
                    new_chars.append(ch.lower())
            new_block = ''.join(new_chars)
            new_block = new_block.replace(" ", "*")
        else:
            new_block = block.lower().replace(" ", "*")
        
        if padded:
            if orig_col == 5:
                new_block = new_block[:-1] + "._"
            elif orig_col == 6:
                new_block = new_block[:-1] + "*_"
            else:
                new_block = new_block + "_"
        else:
            if idx != len(blocks) - 1:
                new_block = new_block + "_"
        transformed_blocks.append(new_block)
    
    final_encrypted = ' '.join(transformed_blocks)
    return final_encrypted

# Функция дешифрования, обратная функции encrypt
def decrypt(cipher_text, key):
    blocks_transformed = cipher_text.split()
    n_cols = len(key)
    
    keyList = list(key)
    sortedKeyList = sorted(keyList)
    col_order = [key.index(d) for d in sortedKeyList]
    
    recovered_blocks = []
    for idx, block in enumerate(blocks_transformed):
        orig_col = col_order[idx]
        if block.endswith("._") and orig_col == 5:
            rec = block[:-2] + "_"
        elif block.endswith("*_") and orig_col == 6:
            rec = block[:-2] + "_"
        elif block.endswith("_"):
            rec = block[:-1]
        else:
            rec = block
        if orig_col == 0:
            if len(rec) > 0:
                rec = rec[0] + rec[1:].replace("_", " ")
        else:
            rec = rec.replace("*", " ")
        rec = rec.upper()
        recovered_blocks.append(rec)
    
    rows = len(recovered_blocks[0])
    matrix = [['' for _ in range(n_cols)] for _ in range(rows)]
    
    for sorted_idx, rec_block in enumerate(recovered_blocks):
        orig_col = col_order[sorted_idx]
        for row_idx in range(rows):
            matrix[row_idx][orig_col] = rec_block[row_idx]
    
    recovered_text = ''.join(''.join(row) for row in matrix)
    recovered_text = recovered_text.rstrip('_')
    return recovered_text

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Columnar Transposition Cipher (PyQt)")
        self.resize(800, 600)
        self.initUI()
    
    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout()
        
        # Поле для ввода исходного текста
        layout.addWidget(QLabel("Введите текст для шифрования:"))
        self.plainTextEdit = QTextEdit()
        layout.addWidget(self.plainTextEdit)
        
        # Поле для ввода ключа
        layout.addWidget(QLabel("Введите ключ (числовой формат):"))
        self.keyLineEdit = QLineEdit()
        layout.addWidget(self.keyLineEdit)
        
        # Кнопка шифрования
        self.encryptButton = QPushButton("Зашифровать")
        self.encryptButton.clicked.connect(self.onEncrypt)
        layout.addWidget(self.encryptButton)
        
        # Область для отображения зашифрованного текста
        layout.addWidget(QLabel("Зашифрованный текст:"))
        self.encryptedTextEdit = QTextEdit()
        self.encryptedTextEdit.setReadOnly(True)
        layout.addWidget(self.encryptedTextEdit)
        
        # Кнопка дешифрования
        self.decryptButton = QPushButton("Расшифровать")
        self.decryptButton.clicked.connect(self.onDecrypt)
        layout.addWidget(self.decryptButton)
        
        # Область для отображения расшифрованного текста
        layout.addWidget(QLabel("Расшифрованный текст:"))
        self.decryptedTextEdit = QTextEdit()
        self.decryptedTextEdit.setReadOnly(True)
        layout.addWidget(self.decryptedTextEdit)
        
        central_widget.setLayout(layout)
    
    def onEncrypt(self):
        plain_text = self.plainTextEdit.toPlainText().strip()
        key = self.keyLineEdit.text().strip()
        if not plain_text or not key:
            QMessageBox.critical(self, "Ошибка", "Введите текст и ключ.")
            return
        try:
            cipher_text = encrypt(plain_text, key)
            self.encryptedTextEdit.setPlainText(cipher_text)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка шифрования: {e}")
    
    def onDecrypt(self):
        cipher_text = self.encryptedTextEdit.toPlainText().strip()
        key = self.keyLineEdit.text().strip()
        if not cipher_text or not key:
            QMessageBox.critical(self, "Ошибка", "Сначала зашифруйте текст и введите ключ.")
            return
        try:
            decrypted_text = decrypt(cipher_text, key)
            self.decryptedTextEdit.setPlainText(decrypted_text)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка дешифрования: {e}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
