# ДЛЯ САШИ
import tkinter as tk
from tkinter import filedialog, messagebox
import requests
import threading
from flask import Flask, request, jsonify

app = Flask(__name__)

def encrypt(text, key):
    key_order = [int(k) - 1 for k in key]
    num_cols = len(key)
    num_rows = (len(text) + num_cols - 1) // num_cols
    text += "_" * (num_rows * num_cols - len(text))
    
    table = [list(text[i * num_cols:(i + 1) * num_cols]) for i in range(num_rows)]
    sorted_cols = sorted(enumerate(key_order), key=lambda x: x[1])
    sorted_indices = [col[0] for col in sorted_cols]
    encrypted_text = ''.join([''.join(row[i] for row in table) for i in sorted_indices])
    return encrypted_text

def decrypt(text, key):
    key_order = [int(k) - 1 for k in key]
    num_cols = len(key)
    num_rows = len(text) // num_cols
    table = [[''] * num_cols for _ in range(num_rows)]
    
    sorted_cols = sorted(enumerate(key_order), key=lambda x: x[1])
    sorted_indices = [col[0] for col in sorted_cols]
    index = 0
    for col in sorted_indices:
        for row in range(num_rows):
            table[row][col] = text[index]
            index += 1
    
    decrypted_text = ''.join(''.join(row) for row in table).rstrip('_')
    return decrypted_text

@app.route('/encrypt', methods=['POST'])
def api_encrypt():
    data = request.json
    text = data.get('text', '')
    key = data.get('key', '')
    return jsonify({'encrypted': encrypt(text, key)})

@app.route('/decrypt', methods=['POST'])
def api_decrypt():
    data = request.json
    text = data.get('text', '')
    key = data.get('key', '')
    return jsonify({'decrypted': decrypt(text, key)})

class CipherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Шифр Мирчи и Василия")
        self.root.geometry("400x400")

        # Поле ввода текста
        self.text_input = tk.Text(root, height=5)
        self.text_input.pack(pady=5)

        # Поле ввода ключа
        self.key_input = tk.Entry(root)
        self.key_input.pack(pady=5)
        self.key_input.insert(0, "Введите ключ (например, 3142)")

        # Кнопки шифрования и расшифрования
        self.encrypt_button = tk.Button(root, text="Зашифровать", command=self.encrypt_text)
        self.encrypt_button.pack(pady=5)

        self.decrypt_button = tk.Button(root, text="Расшифровать", command=self.decrypt_text)
        self.decrypt_button.pack(pady=5)

        # Кнопки загрузки и сохранения файлов
        self.load_button = tk.Button(root, text="Загрузить файл", command=self.load_file)
        self.load_button.pack(pady=5)

        self.save_button = tk.Button(root, text="Сохранить файл", command=self.save_file)
        self.save_button.pack(pady=5)

        # Поле вывода результата
        self.result_output = tk.Text(root, height=5)
        self.result_output.pack(pady=5)

    def encrypt_text(self):
        text = self.text_input.get("1.0", tk.END).strip()
        key = self.key_input.get().strip()
        if not text or not key:
            messagebox.showerror("Ошибка", "Введите текст и ключ!")
            return

        response = requests.post('http://127.0.0.1:5000/encrypt', json={'text': text, 'key': key})
        self.result_output.delete("1.0", tk.END)
        self.result_output.insert(tk.END, response.json().get('encrypted', 'Ошибка'))

    def decrypt_text(self):
        text = self.text_input.get("1.0", tk.END).strip()
        key = self.key_input.get().strip()
        if not text or not key:
            messagebox.showerror("Ошибка", "Введите текст и ключ!")
            return

        response = requests.post('http://127.0.0.1:5000/decrypt', json={'text': text, 'key': key})
        self.result_output.delete("1.0", tk.END)
        self.result_output.insert(tk.END, response.json().get('decrypted', 'Ошибка'))

    def load_file(self):
        file_name = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if file_name:
            with open(file_name, 'r', encoding='utf-8') as file:
                self.text_input.delete("1.0", tk.END)
                self.text_input.insert(tk.END, file.read())

    def save_file(self):
        file_name = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if file_name:
            with open(file_name, 'w', encoding='utf-8') as file:
                file.write(self.result_output.get("1.0", tk.END).strip())

if __name__ == '__main__':
    # Запускаем Flask в отдельном потоке
    flask_thread = threading.Thread(target=lambda: app.run(debug=True, use_reloader=False))
    flask_thread.daemon = True
    flask_thread.start()

    # Запускаем GUI Tkinter
    root = tk.Tk()
    app = CipherApp(root)
    root.mainloop()
