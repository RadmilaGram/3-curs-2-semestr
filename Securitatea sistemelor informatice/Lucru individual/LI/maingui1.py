import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import math
import mido
from mido import MidiFile, MidiTrack, Message

# ====================================
# 1. БАЗОВЫЕ ФУНКЦИИ ШИФРОВАНИЯ
# ====================================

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

def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True

def midi_to_note_name(midi):
    notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    octave = (midi // 12) - 1
    note_index = midi % 12
    return f"{notes[note_index]}{octave}"

def dynamic_shift(base_midi, index, key):
    if index < 2:
        return 0
    else:
        return key + 2 * (index - 2)

def chord_from_midi(midi):
    if midi % 2 == 0:
        chord = [midi, midi + 4, midi + 7]
    else:
        chord = [midi, midi + 3, midi + 7]
    if is_prime(midi):
        chord.append(midi + 10)
    chord = [n for n in chord if 0 <= n <= 127]
    return chord

def encrypt_text_to_notes(text, key=3):
    result = []
    for idx, ch in enumerate(text):
        if ch == ' ':
            result.append({
                "type": "pause",
                "value": "rest",
                "duration": 0.5
            })
        else:
            ch = ch.upper()
            if ch in english_mapping:
                base_midi, _ = english_mapping[ch]
                shift = dynamic_shift(base_midi, idx, key)
                shifted_midi = base_midi + shift
                if shifted_midi > 127:
                    shifted_midi = 127
                if is_prime(shifted_midi):
                    rhythm = "Triplet"
                else:
                    rhythm = "Quarter" if ch in vowels else "Eighth"
                chord = chord_from_midi(shifted_midi)
                note_obj = {
                    "letter": ch,
                    "base_midi": base_midi,  # сохраняем оригинальное значение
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

# Функция перестановки блоков
def apply_permutation(note_objects, permutation_key):
    permuted = []
    block_size = len(permutation_key)
    for i in range(0, len(note_objects), block_size):
        block = note_objects[i:i+block_size]
        if len(block) == block_size:
            new_block = [None] * block_size
            # Если ключ задан, например, как [3,1,2,4],
            # то элемент block[0] попадает на позицию new_block[3-1],
            # block[1] → new_block[1-1] и т.д.
            for idx, pos in enumerate(permutation_key):
                new_block[pos - 1] = block[idx]
            permuted.extend(new_block)
        else:
            permuted.extend(block)
    return permuted

# Функция инверсии перестановки (для восстановления исходного порядка)
def invert_permutation(note_objects, permutation_key):
    block_size = len(permutation_key)
    inverted = []
    for i in range(0, len(note_objects), block_size):
        block = note_objects[i:i+block_size]
        if len(block) == block_size:
            original_block = [None] * block_size
            # Восстанавливаем исходный порядок:
            # original_block[i] = block[ permutation_key[i]-1 ]
            for i_elem in range(block_size):
                original_block[i_elem] = block[ permutation_key[i_elem] - 1 ]
            inverted.extend(original_block)
        else:
            inverted.extend(block)
    return inverted

def create_midi_file(note_objects, metadata, output_filename="encrypted.mid", tempo=500000):
    mid = MidiFile()
    track = MidiTrack()
    mid.tracks.append(track)
    
    track.append(mido.MetaMessage('set_tempo', tempo=tempo, time=0))
    meta_text = json.dumps(metadata, ensure_ascii=False)
    track.append(mido.MetaMessage('text', text=meta_text, time=0))
    
    ticks_per_beat = 480
    mid.ticks_per_beat = ticks_per_beat

    rhythm_to_ticks = {
        "Whole": ticks_per_beat * 4,
        "Half": ticks_per_beat * 2,
        "Quarter": ticks_per_beat,
        "Eighth": ticks_per_beat // 2,
        "Sixteenth": ticks_per_beat // 4,
        "Triplet": int(ticks_per_beat / 3)
    }

    for obj in note_objects:
        if obj.get("type") == "pause":
            duration_ticks = int(obj["duration"] * ticks_per_beat / 0.5)
            track.append(Message('note_off', note=0, velocity=0, time=duration_ticks))
        else:
            duration_ticks = rhythm_to_ticks.get(obj["rhythm"], ticks_per_beat)
            for note in obj["chord"]:
                track.append(Message('note_on', note=note, velocity=64, time=0))
            for note in obj["chord"]:
                track.append(Message('note_off', note=note, velocity=64, time=duration_ticks))
    
    mid.save(output_filename)
    return output_filename

# ====================================
# 2. ФУНКЦИИ ДЕШИФРОВАНИЯ
# ====================================

# При дешифровании используем сохранённый base_midi для восстановления буквы
def decrypt_notes(note_objects, key):
    inv_mapping = {v[0]: k for k, v in english_mapping.items()}
    decrypted_text = ""
    for idx, obj in enumerate(note_objects):
        if obj.get("type") == "pause":
            decrypted_text += " "
        else:
            base_midi = obj.get("base_midi")
            letter = inv_mapping.get(base_midi, "?")
            decrypted_text += letter
    return decrypted_text

def extract_metadata_from_midi(midi_filename):
    mid = MidiFile(midi_filename)
    metadata = None
    for track in mid.tracks:
        for msg in track:
            if msg.is_meta and msg.type == 'text':
                try:
                    metadata = json.loads(msg.text)
                    return metadata
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Невозможно распарсить метадату: {e}")
    return metadata

# ====================================
# 3. GUI Приложение с использованием tkinter
# ====================================

class HarmoniaCryptographicaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Harmonia Cryptographica")
        self.create_widgets()
    
    def create_widgets(self):
        self.notebook = ttk.Notebook(self.root)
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
        
        perm_frame = ttk.Frame(frame)
        perm_frame.pack(pady=5)
        ttk.Label(perm_frame, text="Перестановочный ключ (например, 3,1,2,4):").pack(side='left')
        self.perm_entry = ttk.Entry(perm_frame, width=15)
        self.perm_entry.insert(0, "3,1,2,4")
        self.perm_entry.pack(side='left', padx=5)
        
        self.encrypt_button = ttk.Button(frame, text="Зашифровать", command=self.encrypt_action)
        self.encrypt_button.pack(pady=10)
    
    def encrypt_action(self):
        text = self.text_entry.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Предупреждение", "Введите текст для шифрования!")
            return
        try:
            key = int(self.key_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Ключ должен быть числом.")
            return
        try:
            perm_key = [int(x.strip()) for x in self.perm_entry.get().split(',')]
        except Exception as e:
            messagebox.showerror("Ошибка", "Перестановочный ключ указан неверно.")
            return
        
        note_objects = encrypt_text_to_notes(text, key=key)
        permuted_notes = apply_permutation(note_objects, perm_key)
        
        metadata = {
            "key": key,
            "permutation_key": perm_key,
            "note_objects": permuted_notes
        }
        
        filename = filedialog.asksaveasfilename(defaultextension=".mid", filetypes=[("MIDI files", "*.mid")])
        if filename:
            create_midi_file(permuted_notes, metadata, output_filename=filename)
            messagebox.showinfo("Успех", f"MIDI-файл сохранён: {filename}")
    
    def create_decrypt_tab(self, frame):
        ttk.Label(frame, text="Загрузите зашифрованный MIDI-файл:").pack(pady=5)
        self.load_button = ttk.Button(frame, text="Открыть MIDI-файл", command=self.load_midi_file)
        self.load_button.pack(pady=10)
        ttk.Label(frame, text="Дешифрованное сообщение:").pack(pady=5)
        self.decrypted_text = tk.Text(frame, height=5, width=50)
        self.decrypted_text.pack(pady=5)
    
    def load_midi_file(self):
        filename = filedialog.askopenfilename(filetypes=[("MIDI files", "*.mid")])
        if filename:
            metadata = extract_metadata_from_midi(filename)
            if metadata is None:
                messagebox.showerror("Ошибка", "В файле не найдена метадата для дешифрования.")
                return
            note_objects = metadata.get("note_objects")
            key = metadata.get("key")
            perm_key = metadata.get("permutation_key")
            if note_objects is None:
                messagebox.showerror("Ошибка", "В метаданных не содержатся данные для восстановления сообщения.")
                return
            # Восстанавливаем исходный порядок
            original_order = invert_permutation(note_objects, perm_key)
            decrypted = decrypt_notes(original_order, key)
            self.decrypted_text.delete("1.0", tk.END)
            self.decrypted_text.insert(tk.END, decrypted)
            messagebox.showinfo("Успех", "Сообщение успешно дешифровано.")

if __name__ == "__main__":
    root = tk.Tk()
    app = HarmoniaCryptographicaApp(root)
    root.mainloop()
