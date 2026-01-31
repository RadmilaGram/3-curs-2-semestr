import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import math
import mido
from mido import MidiFile, MidiTrack, Message

# ========================
# 1. Базовые функции
# ========================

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
    return key + 2 * (index - 2)

def chord_from_midi(midi):
    if midi % 2 == 0:
        chord = [midi, midi + 4, midi + 7]
    else:
        chord = [midi, midi + 3, midi + 7]
    if is_prime(midi):
        chord.append(midi + 10)
    return [n for n in chord if 0 <= n <= 127]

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
                shifted_midi = min(base_midi + shift, 127)
                rhythm = "Triplet" if is_prime(shifted_midi) else ("Quarter" if ch in vowels else "Eighth")
                chord = chord_from_midi(shifted_midi)
                result.append({
                    "letter": ch,
                    "base_midi": base_midi,
                    "shift": shift,
                    "shifted_midi": shifted_midi,
                    "note_name": midi_to_note_name(shifted_midi),
                    "rhythm": rhythm,
                    "chord": chord
                })
            else:
                result.append({
                    "type": "pause",
                    "value": "rest",
                    "duration": 0.5
                })
    return result

def create_midi_file(note_objects, metadata, output_filename="encrypted.mid", tempo=500000):
    mid = MidiFile()
    track = MidiTrack()
    mid.tracks.append(track)

    track.append(mido.MetaMessage('set_tempo', tempo=tempo, time=0))
    track.append(mido.MetaMessage('text', text=json.dumps(metadata, ensure_ascii=False), time=0))
    mid.ticks_per_beat = 480

    rhythm_to_ticks = {
        "Whole": 1920,
        "Half": 960,
        "Quarter": 480,
        "Eighth": 240,
        "Sixteenth": 120,
        "Triplet": 160
    }

    for obj in note_objects:
        if obj.get("type") == "pause":
            duration_ticks = int(obj["duration"] * 960)
            track.append(Message('note_off', note=0, velocity=0, time=duration_ticks))
        else:
            duration_ticks = rhythm_to_ticks.get(obj["rhythm"], 480)
            for note in obj["chord"]:
                track.append(Message('note_on', note=note, velocity=64, time=0))
            for note in obj["chord"]:
                track.append(Message('note_off', note=note, velocity=64, time=duration_ticks))

    mid.save(output_filename)
    return output_filename

# ========================
# 2. Дешифрование
# ========================

def decrypt_notes(note_objects, key):
    inv_mapping = {v[0]: k for k, v in english_mapping.items()}
    result = ""
    for obj in note_objects:
        if obj.get("type") == "pause":
            result += " "
        else:
            letter = inv_mapping.get(obj.get("base_midi"), "?")
            result += letter
    return result

def extract_metadata_from_midi(midi_filename):
    mid = MidiFile(midi_filename)
    for track in mid.tracks:
        for msg in track:
            if msg.is_meta and msg.type == 'text':
                try:
                    return json.loads(msg.text)
                except:
                    return None
    return None

# ========================
# 3. GUI
# ========================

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
        ttk.Label(key_frame, text="Ключ динамического сдвига:").pack(side='left')
        self.key_entry = ttk.Entry(key_frame, width=5)
        self.key_entry.insert(0, "3")
        self.key_entry.pack(side='left', padx=5)

        self.encrypt_button = ttk.Button(frame, text="Зашифровать", command=self.encrypt_action)
        self.encrypt_button.pack(pady=10)

    def encrypt_action(self):
        text = self.text_entry.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Предупреждение", "Введите текст!")
            return
        try:
            key = int(self.key_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Ключ должен быть числом.")
            return

        note_objects = encrypt_text_to_notes(text, key)
        metadata = {
            "key": key,
            "note_objects": note_objects
        }

        filename = filedialog.asksaveasfilename(defaultextension=".mid", filetypes=[("MIDI files", "*.mid")])
        if filename:
            create_midi_file(note_objects, metadata, output_filename=filename)
            messagebox.showinfo("Готово", f"MIDI-файл сохранён: {filename}")

    def create_decrypt_tab(self, frame):
        ttk.Label(frame, text="Загрузите зашифрованный MIDI-файл:").pack(pady=5)
        self.load_button = ttk.Button(frame, text="Открыть MIDI-файл", command=self.load_midi_file)
        self.load_button.pack(pady=10)
        ttk.Label(frame, text="Дешифрованный текст:").pack(pady=5)
        self.decrypted_text = tk.Text(frame, height=5, width=50)
        self.decrypted_text.pack(pady=5)

    def load_midi_file(self):
        filename = filedialog.askopenfilename(filetypes=[("MIDI files", "*.mid")])
        if filename:
            metadata = extract_metadata_from_midi(filename)
            if not metadata:
                messagebox.showerror("Ошибка", "Не удалось извлечь метаданные.")
                return
            note_objects = metadata.get("note_objects")
            key = metadata.get("key")
            if not note_objects:
                messagebox.showerror("Ошибка", "Нет объектов нот.")
                return
            decrypted = decrypt_notes(note_objects, key)
            self.decrypted_text.delete("1.0", tk.END)
            self.decrypted_text.insert(tk.END, decrypted)
            messagebox.showinfo("Успех", "Сообщение расшифровано.")

if __name__ == "__main__":
    root = tk.Tk()
    app = HarmoniaCryptographicaApp(root)
    root.mainloop()
