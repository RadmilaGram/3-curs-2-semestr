import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import math
import mido
from mido import MidiFile, MidiTrack, Message

# 1. Базовые функции

english_mapping = {
    'A': (60, "C4"), 'B': (62, "D4"), 'C': (64, "E4"), 'D': (65, "F4"),
    'E': (67, "G4"), 'F': (69, "A4"), 'G': (71, "B4"), 'H': (72, "C5"),
    'I': (74, "D5"), 'J': (76, "E5"), 'K': (77, "F5"), 'L': (79, "G5"),
    'M': (81, "A5"), 'N': (83, "B5"), 'O': (84, "C6"), 'P': (86, "D6"),
    'Q': (88, "E6"), 'R': (89, "F6"), 'S': (91, "G6"), 'T': (93, "A6"),
    'U': (95, "B6"), 'V': (96, "C7"), 'W': (98, "D7"), 'X': (100, "E7"),
    'Y': (101, "F7"), 'Z': (103, "G7")
}

vowels = set('AEIOU')
#Проверка на простое число
def is_prime(n):
    if n < 2:
        return False
    #range - последовательность  от a до b-1, не включая b
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0: #делится ли число нацело
            return False
    return True
#Превращение MIDI в имя нотыа
def midi_to_note_name(midi):
    #список нот в одной октавесм
    notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    octave = (midi // 12) - 1#на какой октаве
    note_index = midi % 12 #на какой ноте
    return f"{notes[note_index]}{octave}"
#динамический сдвиг с третьего элемента чтобы первые два не были слишком звонкими
def dynamic_shift(base_midi, index, key):
    if index < 2:
        return 0
    #чем дальше тем выше нота
    return key + 2 * (index - 2)
#Создание аккорда
def chord_from_midi(midi):
    if midi % 2 == 0:#четная ли нота
        chord = [midi, midi + 4, midi + 7]#4полутона-большая терция 7 полутона - квинта
    else:
        chord = [midi, midi + 3, midi + 7]
    if is_prime(midi):
        chord.append(midi + 10)
        #возвращаем только те элементы н из списка корд которые нахоядтся в пределах от 0 до 127
    return [n for n in chord if 0 <= n <= 127]

#преобразуем текст в список музыкальных нот с учётом сдвигов,ритма, аккордов и пауз
def encrypt_text_to_notes(text, key=3):
    result = []
    #прохож по номеру символа и по текущему символу
    for idx, ch in enumerate(text):
        if ch == ' ':
            result.append({
                "type": "pause",
                "value": "rest",
                "duration": 0.5 #доля
            })
        else:
            ch = ch.upper()#перевод в заглвную букву
            if ch in english_mapping:
                base_midi, base_note_name = english_mapping[ch]
                #чем дальше тем выше звук
                shift = dynamic_shift(base_midi, idx, key)
                shifted_midi = min(base_midi + shift, 127)
                if is_prime(shifted_midi):
                    rhythm = "Triplet"
                else:
                    rhythm = "Quarter" if ch in vowels else "Eighth"
                #Создаём аккорд (несколько нот), используя текущую ноту как основу
                chord = chord_from_midi(shifted_midi)
                # создаем словарь с полной информаией о ноте
                note_obj = {
                    "letter": ch,
                    "base_midi": base_midi,
                    "shift": shift,
                    "shifted_midi": shifted_midi,
                    "note_name": midi_to_note_name(shifted_midi),
                    "rhythm": rhythm,
                    "chord": chord
                }
                result.append(note_obj)
            else:
                result.append({
                    "type": "pause",
                    "value": "rest",
                    "duration": 0.5
                })
    return result
# создаем миди файл
# metadata - соварь с доп инф ключ пароль
def create_midi_file(note_objects, metadata, output_filename="encrypted.mid", tempo=500000):
    mid = MidiFile()
    track = MidiTrack()
    mid.tracks.append(track)
    
    track.append(mido.MetaMessage('set_tempo', tempo=tempo, time=0))
    # превращаем metadata в строку
    meta_text = json.dumps(metadata, ensure_ascii=False) #ensure_ascii=False-чтобы русские буквы признавал и другие символы и вставлял паузы
    track.append(mido.MetaMessage('text', text=meta_text, time=0))
    #1 доля музыки = 480 тиков (единицы времени в MIDI)
    ticks_per_beat = 480
    mid.ticks_per_beat = ticks_per_beat

    rhythm_to_ticks = {
        "Whole": ticks_per_beat * 4, # 	4 доли = 1920 тиков
        "Half": ticks_per_beat * 2, # 2 доли = 960
        # один beat = одна четвертная нота
        "Quarter": ticks_per_beat, # 1 доля = 480 . не умножается т.к. и есть четвертная нота
        "Eighth": ticks_per_beat // 2, # 	0.5 доли = 240
        "Sixteenth": ticks_per_beat // 4, # 0.25 доли = 120
        "Triplet": int(ticks_per_beat / 3) # треть доли = 160
    }
# note_off с note=0 — это "тишина"
# velocity=0 — громкость
# time=duration_ticks — указываем, сколько должна длиться пауза
    for obj in note_objects:
        if obj.get("type") == "pause":
            duration_ticks = int(obj["duration"] * ticks_per_beat / 0.5)
            track.append(Message('note_off', note=0, velocity=0, time=duration_ticks))
        else:
            duration_ticks = rhythm_to_ticks.get(obj["rhythm"], ticks_per_beat)
            for note in obj["chord"]:
                # 'note_on' — начать играть
                # time=0 — все ноты нажимаются одновременно
                track.append(Message('note_on', note=note, velocity=64, time=0))
            for note in obj["chord"]:
                track.append(Message('note_off', note=note, velocity=64, time=duration_ticks))
    mid.save(output_filename)
    return output_filename

# 2. Дешифрование
# k — это буква. v[0] — это base_midi, например 60
def decrypt_notes(note_objects, key):
    inv_mapping = {v[0]: k for k, v in english_mapping.items()}
    decrypted_text = ""
    for idx, obj in enumerate(note_objects):
        if obj.get("type") == "pause":
            decrypted_text += " "
        else:
            # 🔧 Новый способ восстановления base_midi:
            base_midi = obj.get("base_midi")  # ✅ Изначальная попытка взять base_midi
            
            # 🔧 Если base_midi отсутствует — восстанавливаем его по букве
            if base_midi is None:
                letter = obj.get("letter")
                if letter in english_mapping:
                    base_midi = english_mapping[letter][0]
                else:
                    decrypted_text += "?"
                    continue  # если даже letter нет — пропускаем
            
            letter = inv_mapping.get(base_midi, "?")
            decrypted_text += letter
    return decrypted_text

# достать метаданные (ключ, пароль и список нот) из MIDI-файла
def extract_metadata_from_midi(midi_filename):
    # Загружаем MIDI-файл с помощью библиотеки mido
    mid = MidiFile(midi_filename)
    for track in mid.tracks:
        for msg in track:
            if msg.is_meta and msg.type == 'text':
                try:
                    return json.loads(msg.text)
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Невозможно распарсить метадату: {e}")
    return None

# 3. GUI 
class HarmoniaCryptographicaApp:
    def __init__(self, root):
        self.root = root
        # Сохраняем переданное окно root в атрибут self.root, чтобы потом использовать его в других методах
        self.root.title("Harmonia Cryptographica")
        self.create_widgets()
    
    def create_widgets(self):
        self.notebook = ttk.Notebook(self.root) #self.root — размещаем всё это внутри главного окна
        # .pack() — размещаем виджет в окне. fill='both' — растягиваем по ширине и высоте. expand=True — разрешаем занимать всё свободное место
        self.notebook.pack(fill='both', expand=True)
        
        self.encrypt_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.encrypt_frame, text="Шифрование")
        self.create_encrypt_tab(self.encrypt_frame)
        
        self.decrypt_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.decrypt_frame, text="Дешифрование")
        self.create_decrypt_tab(self.decrypt_frame)
    
    def create_encrypt_tab(self, frame):
        ttk.Label(frame, text="Введите текст для шифрования:").pack(pady=5)
        self.text_entry = tk.Text(frame, height=5, width=50)
        self.text_entry.pack(pady=5)
        
        key_frame = ttk.Frame(frame)
        key_frame.pack(pady=5)
        ttk.Label(key_frame, text="Ключ динамического сдвига (число):").pack(side='left')
        self.key_entry = ttk.Entry(key_frame, width=5)
        self.key_entry.insert(0, "3")
        self.key_entry.pack(side='left', padx=5)
        
        pass_frame = ttk.Frame(frame)
        pass_frame.pack(pady=5)
        ttk.Label(pass_frame, text="Введите пароль шифрования:").pack(side='left')
        self.enc_pass_entry = ttk.Entry(pass_frame, width=15, show="*")
        self.enc_pass_entry.pack(side='left', padx=5)
        
        self.encrypt_button = ttk.Button(frame, text="Зашифровать", command=self.encrypt_action)
        self.encrypt_button.pack(pady=10)
    
    def encrypt_action(self):
        text = self.text_entry.get("1.0", tk.END).strip() #получаем весь текст, от первой строки, первого символа ("1.0") до конца (tk.END)
        if not text:
            messagebox.showwarning("Предупреждение", "Введите текст для шифрования!")
            return
        try:
            key = int(self.key_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Ключ должен быть числом.")
            return
        
        password = self.enc_pass_entry.get()
        if not password:
            messagebox.showerror("Ошибка", "Введите пароль для шифрования!")
            return
        
        note_objects = encrypt_text_to_notes(text, key)
        # словарь позже будет сохранён в MIDI-файл как встроенный JSON-текст
        metadata = {
            "key": key,
            "password": password,
            "note_objects": note_objects
        }
        
        filename = filedialog.asksaveasfilename(defaultextension=".mid", filetypes=[("MIDI files", "*.mid")])
        if filename: #Если пользователь не отменил выбор файла
            create_midi_file(note_objects, metadata, output_filename=filename)
            messagebox.showinfo("Успех", f"MIDI-файл сохранён: {filename}")
    
    def create_decrypt_tab(self, frame):
        ttk.Label(frame, text="Загрузите зашифрованный MIDI-файл:").pack(pady=5)
        self.load_button = ttk.Button(frame, text="Открыть MIDI-файл", command=self.load_midi_file)
        self.load_button.pack(pady=10)
        
        key_frame = ttk.Frame(frame)
        key_frame.pack(pady=5)
        ttk.Label(key_frame, text="Введите ключ дешифрования:").pack(side='left')
        self.dec_key_entry = ttk.Entry(key_frame, width=5)
        self.dec_key_entry.pack(side='left', padx=5)
        
        pass_frame = ttk.Frame(frame)
        pass_frame.pack(pady=5)
        ttk.Label(pass_frame, text="Введите пароль дешифрования:").pack(side='left')
        self.dec_pass_entry = ttk.Entry(pass_frame, width=15, show="*")
        self.dec_pass_entry.pack(side='left', padx=5)
        
        ttk.Label(frame, text="Дешифрованное сообщение:").pack(pady=5)
        self.decrypted_text = tk.Text(frame, height=5, width=50)
        self.decrypted_text.pack(pady=5)
    
    def load_midi_file(self):
        #filedialog.askopenfilename() — открывает окно выбора файла
        filename = filedialog.askopenfilename(filetypes=[("MIDI files", "*.mid")])
        #Проверка: пользователь выбрал файл (а не закрыл окно)
        if filename:
            #достаём встроенные данные (ключ, пароль, список нот), которые были сохранены в MIDI-файл при шифровании.
            metadata = extract_metadata_from_midi(filename)
            if metadata is None:
                messagebox.showerror("Ошибка", "В файле не найдена метадата для дешифрования.")
                return
            note_objects = metadata.get("note_objects")
            stored_key = metadata.get("key")
            stored_password = metadata.get("password")
            if note_objects is None:
                messagebox.showerror("Ошибка", "В метаданных не содержатся данные для восстановления сообщения.")
                return
            #Получаем ключ, который пользователь ввёл вручную. Преобразуем его в число. Если не число — показываем ошибку.
            try:
                entered_key = int(self.dec_key_entry.get())
            except ValueError:
                messagebox.showerror("Ошибка", "Ключ дешифрования должен быть числом.")
                return
            #Получаем пароль, введённый пользователем
            entered_password = self.dec_pass_entry.get()
            if entered_key != stored_key:
                messagebox.showerror("Ошибка", "Введённый ключ не совпадает с ключом шифрования!")
                return
            if entered_password != stored_password:
                messagebox.showerror("Ошибка", "Введённый пароль не совпадает с паролем шифрования!")
                return
            #Вызываем функцию decrypt_notes(...), передаём список нот и ключ. Получаем обратно расшифрованный текст
            decrypted = decrypt_notes(note_objects, stored_key)
            #очищаем текстовое поле перед тем, как вставить новый текст
            self.decrypted_text.delete("1.0", tk.END)
            #вставляем расшифрованный текст в очищенное поле
            self.decrypted_text.insert(tk.END, decrypted)
            messagebox.showinfo("Успех", "Сообщение успешно дешифровано.")

if __name__ == "__main__":
    root = tk.Tk() #создаем главное окно
    app = HarmoniaCryptographicaApp(root)
    root.mainloop()
