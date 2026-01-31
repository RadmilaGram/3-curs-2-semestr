import sys
from math import ceil
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLabel, QTextEdit, QLineEdit, QPushButton, QMessageBox, QFileDialog
)
#принимает индекс блока и возвращает суффикс для него
def get_suffix(idx):
    return "_"

def encrypt(text, key):
    """
    Программа шифрует текст по следующим шагам:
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
# Определяем количество строк и столбцов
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
                row.append("*")  #пустые ячейки заменяются на '*'
            pointer += 1
        matrix.append(row)
    
    # 3. Определение порядка столбцов по ключу
    #Преобразуем ключ в список и сортируем его
    key_list = list(key)
    sorted_key_list = sorted(key_list)
    # на какой позиций в оригинальном ключе key элемент находился
    col_order = [key.index(ch) for ch in sorted_key_list]#мы идём по символам отсортированного ключа, берём каждый символ ch из sorted_key_list один за другим
    
    # 4. Считываем столбцы из матрицы
    blocks = []
    for col in range(n_cols):
        #будем вписывать символы в пустую строку по одному из каждого ряда, но только из текущего столбца
        block = ""
        for r in range(rows):
            block += matrix[r][col]
        blocks.append(block)
    
    # 5. Переупорядочиваем блоки согласно col_order
    final_blocks = [blocks[i] for i in col_order]
    
    # 6. Для каждого блока добавляем суффикс согласно его позиции
    transformed_blocks = [block + get_suffix(idx) for idx, block in enumerate(final_blocks)]
    
    cipher_text = " ".join(transformed_blocks)
    return cipher_text
#ДОКСТРИНГ
def decrypt(cipher_text, key):
    """
    Дешифрует текст, зашифрованный функцией encrypt:
      1. Разбиение зашифрованного текста на блоки (по пробелу).
      2. Удаление суффиксов из каждого блока.
      3. Вычисление порядка столбцов (col_order) так же, как при шифровании.
      4. Восстановление исходного порядка блоков (обратная перестановка).
      5. Формирование матрицы, чтение текста по строкам и замена '*' обратно на пробелы.
    """
    # 1. Разбиение текста на блоки
    final_blocks = cipher_text.split()
    #Количество столбцов определяется как длина ключа
    n_cols = len(key)
    if len(final_blocks) != n_cols:
        raise ValueError("Количество блоков не соответствует длине ключа!")

    processed_blocks = []
    for block in final_blocks:
        if len(block) >= 2 and block[-2] in {"*"}:
            #добавляем все кроме последних двух элементов
            processed_blocks.append(block[:-2])
        elif block.endswith("_"):
            processed_blocks.append(block[:-1])
        else:
            processed_blocks.append(block)
    
    key_list = list(key)
    sorted_key_list = sorted(key_list)
    col_order = [key.index(ch) for ch in sorted_key_list]
# 4. Восстановление исходного порядка блоков
    blocks_original = [None] * n_cols
    for i, orig in enumerate(col_order):
        blocks_original[orig] = processed_blocks[i]
# 5. Формирование матрицы
#мы проходим по каждому блоку б из blocks_original и вычисляем его длину и запоминаем самую большую длину
    rows = max(len(b) for b in blocks_original)
#создаем двумерный список с размером rows x n_cols, заполняя его пустыми строками
    matrix = [["" for _ in range(n_cols)] for _ in range(rows)]
   #перебираем вс столбцы и заполняем их в матрице
    for col in range(n_cols):
        #мы берем столбец(блок текса) который должен быть вставлен в этот столбец таблицы
        block = blocks_original[col]
        for r in range(rows):
            matrix[r][col] = block[r] if r < len(block) else ""

    recovered = ""
    for r in range(rows):
        #объеиняем символы строки и добавляем к recovered
        recovered += "".join(matrix[r])
    recovered = recovered.replace("*", " ")
    return recovered

#графический интерфейс
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Шифратор/Дешифратор (PyQt5)")
        self.resize(800, 600)
        #отвечает за создание и расположение виджетов
        self.initUI()
    
    def initUI(self):
        #создаем центральынй виджет и устанавливаем его
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        #создаем вертикальный менеджер компоновщик, который будет располагать виджеты вертикально
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Введите текст для шифрования:"))#создается ярлык с надписью
       #создаем текстовое поле для ввода текста 
        #QTextEdit - это многострочное текстовое поле, которое позволяет пользователю вводить и редактировать текст
        #QLineEdit - это однострочное текстовое поле, которое позволяет пользователю вводить и редактировать текст
        self.plainTextEdit = QTextEdit()
        #добавляем его в компоновщик чтобы оно отобразилось на экране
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
        
        self.openPlainFileButton = QPushButton("Открыть исходный файл...")
        self.openPlainFileButton.clicked.connect(self.loadPlainFromFile)
        layout.addWidget(self.openPlainFileButton)
        
        self.openCipherFileButton = QPushButton("Открыть зашифрованный файл...")
        self.openCipherFileButton.clicked.connect(self.loadCipherFromFile)
        layout.addWidget(self.openCipherFileButton)
        
        self.saveFileButton = QPushButton("Сохранить результат...")
        self.saveFileButton.clicked.connect(self.saveToFile)
        layout.addWidget(self.saveFileButton)
        
        self.encryptButton = QPushButton("Зашифровать")
        self.encryptButton.clicked.connect(self.onEncrypt)
        layout.addWidget(self.encryptButton)
        
        self.decryptButton = QPushButton("Расшифровать")
        self.decryptButton.clicked.connect(self.onDecrypt)
        layout.addWidget(self.decryptButton)
        #установка расположения виджетов на центральном виджете
        central_widget.setLayout(layout)

    def loadPlainFromFile(self):
        #file name(путь) and file filter (фильтр текстфайл(*.txt);;All Files (*))
        fn, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", "Text Files (*.txt);;All Files (*)")
        if fn:
            try:
                with open(fn, "r", encoding="utf-8") as f:
                    #дата перменная куда сохраняется прочитанный текст
                    data = f.read()
                    #поле ввода многострочное куда пользователь вводит текст и которое отображает текст
                    #setPlainText - устанавливает текст в поле ввода
                    #plainTextEdit - это многострочное текстовое поле, которое позволяет пользователю вводить и редактировать текст 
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
                #критикал это тип окна
                QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{e}")
    
    def saveToFile(self):
        fn, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", "", "Text Files (*.txt);;All Files (*)")
        if fn:
            try:
                #берем зашифрованны текст из текстового поля encryptedTextEdit и расшифрованный текст из decryptedTextEdit
                #.toPlainText() - возвращает текстовое содержимое текстового поля
                enc = self.encryptedTextEdit.toPlainText().strip()
                dec = self.decryptedTextEdit.toPlainText().strip()
                #еслли есть зашифрованный текст - сохранчем его
                #иначе - расшифрованный 
                res = enc if enc else dec
                with open(fn, "w", encoding="utf-8") as f:
                    f.write(res)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{e}")
    
    def onEncrypt(self):
        #получаем текст который ввел пользователь в поле plainTextEdit
        #.toPlainText() - возвращает текстовое содержимое текстового поля
        plain_text = self.plainTextEdit.toPlainText()
        key = self.keyLineEdit.text().strip()
        if not plain_text or not key:
            QMessageBox.critical(self, "Ошибка", "Введите текст и ключ.")
            return
        try:
            ciph = encrypt(plain_text, key)
            #отображаем зашифрованный текст в текстовом поле encryptedTextEdit
            #.setPlainText() - устанавливает текст в поле ввода
            self.encryptedTextEdit.setPlainText(ciph)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка шифрования:\n{e}")
    
    def onDecrypt(self):
        #берем зашифрованный текст из текстового поля encryptedTextEdit
        ciph = self.encryptedTextEdit.toPlainText().strip()
        key = self.keyLineEdit.text().strip()
        if not ciph or not key:
            QMessageBox.critical(self, "Ошибка", "Введите зашифрованный текст и ключ.")
            return
        try:
            #возвращаем расшифрованный текст
            dec = decrypt(ciph, key)
            self.decryptedTextEdit.setPlainText(dec)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка дешифрования:\n{e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
