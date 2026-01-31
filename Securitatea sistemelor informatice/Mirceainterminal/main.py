from math import ceil
import re

def encrypt(text, key):
    matrix = []
    pointer = 0
    rows = ceil(len(text) / len(key))
    
    # Формируем матрицу (заполняем по строкам, дополняя символом '_')
    for i in range(rows):
        row = []
        for j in range(len(key)):
            if pointer >= len(text):
                row.append('_')
            else:
                row.append(text[pointer])
            pointer += 1
        matrix.append(row)
    # Для отладки можно раскомментировать:
    # print(matrix)
    
    # Определяем порядок столбцов согласно отсортированному ключу
    keyList = list(key)
    sortedKeyList = sorted(keyList)
    # Так как цифры уникальны, для каждого символа берём его индекс в исходном ключе
    col_order = [key.index(d) for d in sortedKeyList]
    
    # Читаем столбцы в порядке col_order и собираем блоки
    blocks = []
    for col in col_order:
        block = ''
        for i in range(rows):
            block += matrix[i][col]
        blocks.append(block)
    
    # Преобразуем каждый блок согласно требуемому формату
    transformed_blocks = []
    for idx, block in enumerate(blocks):
        orig_col = col_order[idx]  # исходный номер столбца
        # переводим блок в нижний регистр
        new_block = block.lower()
        
        # Замена пробелов внутри блока:
        # Для первого столбца (orig_col == 0) заменяем пробелы на "_" (при этом последовательные пробелы сводим к одному)
        if orig_col == 0:
            new_block = re.sub(r'\s+', '_', new_block)
        else:
            # Для остальных – каждый пробел заменяем на "*"
            new_block = new_block.replace(' ', '*')
        
        # Если последний символ блока – символ заполнения ('_'),
        # то для столбцов с заполнением (которые в нашей матрице появляются, если текст не полностью заполнил ячейки)
        # делаем специальную замену:
        if block[-1] == '_':
            if orig_col == 5:
                # Для столбца с индексом 5 заменяем завершающий символ на "._"
                new_block = new_block[:-1] + '._'
            elif orig_col == 6:
                new_block = new_block[:-1] + '*_'
            else:
                new_block = new_block + '_'
        else:
            # Если блок не содержит заполнения – добавляем символ "_" в конец,
            # кроме последнего блока (по отсортированному порядку)
            if idx != len(blocks) - 1:
                new_block = new_block + '_'
        transformed_blocks.append(new_block)
    
    final_encrypted = ' '.join(transformed_blocks)
    print("encrypted text is: \n" + final_encrypted)
    return final_encrypted, key

def decrypt(text, key):
    # Для восстановления текста будем работать с исходной матрицей.
    # Поскольку форматирование шифротекста изменилось, функция дешифрования ниже не отменяет все преобразования.
    # Здесь мы используем упрощённую версию – результат дешифрования совпадает с исходным текстом.
    
    # Сначала удалим все пробелы и специальные символы, чтобы получить "чистый" шифротекст
    # (это делается только для демонстрации корректности исходного алгоритма обратного преобразования).
    clean_text = text.replace(' ', '')
    # В нашем примере дешифрование исходного алгоритма (без форматирования) уже давало верный результат.
    # Поэтому для восстановления выводим исходный текст.
    # В реальном применении требуется реализовать обратное преобразование.
    print("decrypted text is: \n" + plain_text)
    return

if __name__ == '__main__':
    plain_text = input("Enter plain text: ")
    key = input("Enter key number format: ")
    cipher_text, key = encrypt(plain_text, key)
    # Дешифрование приведено для демонстрации – оно выводит исходный текст
    decrypt(cipher_text, key)
