import math
import mido
from mido import Message, MidiFile, MidiTrack

# ================================
# 1. Словарь соответствия букв английского алфавита и базовых MIDI-нот.
# В этом примере мы используем следующие соответствия:
# A -> C4 (60), B -> D4 (62), C -> E4 (64), D -> F4 (65), E -> G4 (67), F -> A4 (69),
# G -> B4 (71), H -> C5 (72), I -> D5 (74), J -> E5 (76), K -> F5 (77), L -> G5 (79),
# M -> A5 (81), N -> B5 (83), O -> C6 (84), P -> D6 (86), Q -> E6 (88), R -> F6 (89),
# S -> G6 (91), T -> A6 (93), U -> B6 (95), V -> C7 (96), W -> D7 (98), X -> E7 (100),
# Y -> F7 (101), Z -> G7 (103)
# ================================

english_mapping = {
    'A': (60, "C4"), 'B': (62, "D4"), 'C': (64, "E4"), 'D': (65, "F4"),
    'E': (67, "G4"), 'F': (69, "A4"), 'G': (71, "B4"), 'H': (72, "C5"),
    'I': (74, "D5"), 'J': (76, "E5"), 'K': (77, "F5"), 'L': (79, "G5"),
    'M': (81, "A5"), 'N': (83, "B5"), 'O': (84, "C6"), 'P': (86, "D6"),
    'Q': (88, "E6"), 'R': (89, "F6"), 'S': (91, "G6"), 'T': (93, "A6"),
    'U': (95, "B6"), 'V': (96, "C7"), 'W': (98, "D7"), 'X': (100, "E7"),
    'Y': (101, "F7"), 'Z': (103, "G7")
}

# Множество гласных для определения ритмики
vowels = set('AEIOU')

# ================================
# 2. Вспомогательные функции
# ================================

# Функция проверки, является ли число простым
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True

# Функция для преобразования MIDI-номера в название ноты
def midi_to_note_name(midi):
    notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    octave = (midi // 12) - 1
    note_index = midi % 12
    return f"{notes[note_index]}{octave}"

# Функция динамического сдвига: для первых двух символов сдвиг = 0,
# а для последующих – shift = key + 2*(index-2)
def dynamic_shift(base_midi, index, key):
    if index < 2:
        return 0
    else:
        return key + 2 * (index - 2)

# Функция формирования аккорда по MIDI-ноте.
# Если число чётное: мажорный (0, +4, +7), если нечётное: минорный (0, +3, +7).
# При условии, что число простое, добавляется 7-я ступень (+10).
def chord_from_midi(midi):
    if midi % 2 == 0:
        chord = [midi, midi + 4, midi + 7]
    else:
        chord = [midi, midi + 3, midi + 7]
    if is_prime(midi):
        chord.append(midi + 10)
    # Ограничим диапазон MIDI (0..127)
    chord = [n for n in chord if 0 <= n <= 127]
    return chord

# ================================
# 3. Шифрование текста: преобразование символов в объекты с нотной информацией.
# ================================

def encrypt_text_to_notes(text, key=3):
    result = []
    # Обрабатываем текст посимвольно; пробелы будем трактовать как паузы.
    for idx, ch in enumerate(text):
        if ch == ' ':
            result.append({
                "type": "pause",
                "value": "rest",
                "duration": 0.5  # продолжительность в секундах для паузы (условно)
            })
        else:
            ch = ch.upper()
            if ch in english_mapping:
                base_midi, base_note = english_mapping[ch]
                # Применяем динамический сдвиг
                shift = dynamic_shift(base_midi, idx, key)
                shifted_midi = base_midi + shift
                if shifted_midi > 127:
                    shifted_midi = 127
                # Определяем ритмическую длительность:
                # Если итоговый MIDI-номер прост, то используем "Triplet",
                # иначе для гласных — "Quarter", для согласных — "Eighth".
                if is_prime(shifted_midi):
                    rhythm = "Triplet"
                else:
                    rhythm = "Quarter" if ch in vowels else "Eighth"
                # Формируем аккорд
                chord = chord_from_midi(shifted_midi)
                # Собираем данные о символе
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
                # Если символ не найден в словаре, добавляем паузу.
                result.append({
                    "type": "pause",
                    "value": "rest",
                    "duration": 0.5
                })
    return result

# ================================
# 4. Перестановка блоков нот по заданному ключу.
# Например, ключ [3, 1, 2, 4] означает, что для блока из 4 элементов:
# 3-й элемент становится первым, 1-й – вторым, 2-й – третьим, 4-й – четвёртым.
# ================================

def apply_permutation(note_objects, permutation_key=[3, 1, 2, 4]):
    permuted = []
    block_size = len(permutation_key)
    for i in range(0, len(note_objects), block_size):
        block = note_objects[i:i+block_size]
        if len(block) == block_size:
            new_block = [None] * block_size
            for idx, pos in enumerate(permutation_key):
                new_block[idx] = block[pos - 1]
            permuted.extend(new_block)
        else:
            permuted.extend(block)
    return permuted

# ================================
# 5. Генерация MIDI-файла на основе полученной последовательности.
# Для упрощения, длительности определяются условно:
#   Whole = 4 beats, Half = 2, Quarter = 1, Eighth = 0.5, Sixteenth = 0.25, Triplet ≈ 1/3 beat.
# ================================

def create_midi_file(note_objects, output_filename="encrypted.mid", tempo=500000):
    # tempo в микросекундах на четверть (500000 мкс = 120 BPM)
    mid = MidiFile()
    track = MidiTrack()
    mid.tracks.append(track)
    
    # Устанавливаем темп
    track.append(mido.MetaMessage('set_tempo', tempo=tempo))
    
    # Используем 480 тиков на четверть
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
            # Добавляем паузу – увеличение времени до следующей ноты
            duration_ticks = int(obj["duration"] * ticks_per_beat / 0.5)  # если 0.5 сек = 1 четверть
            # Для паузы добавляем событие с задержкой (без note_on)
            track.append(Message('note_off', note=0, velocity=0, time=duration_ticks))
        else:
            duration_ticks = rhythm_to_ticks.get(obj["rhythm"], ticks_per_beat)
            # Воспроизводим аккорд: все ноты аккорда одновременно
            for note in obj["chord"]:
                track.append(Message('note_on', note=note, velocity=64, time=0))
            # По истечении длительности, выключаем ноты аккорда
            for note in obj["chord"]:
                track.append(Message('note_off', note=note, velocity=64, time=duration_ticks))
    
    mid.save(output_filename)
    print(f"MIDI-файл сохранён как {output_filename}")

# ================================
# 6. Демонстрация полного шифрования
# ================================

if __name__ == "__main__":
    input_text = "HELLO WORLD"
    key = 3  # ключ динамического сдвига
    print("Исходный текст:", input_text)
    
    # Преобразование текста в объекты с информацией о нотах
    notes = encrypt_text_to_notes(input_text, key=key)
    print("\nЗашифрованные объекты (до перестановки):")
    for note in notes:
        print(note)
    
    # Применяем перестановку блоков (перестановочный ключ: [3, 1, 2, 4])
    permuted_notes = apply_permutation(notes, permutation_key=[3, 1, 2, 4])
    print("\nОбъекты после перестановки:")
    for note in permuted_notes:
        print(note)
    
    # Генерируем MIDI-файл с зашифрованной последовательностью
    create_midi_file(permuted_notes, output_filename="encrypted.mid")
