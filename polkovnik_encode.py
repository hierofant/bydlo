#!/usr/bin/env python3
"""
Энкодер для режима "а тебя это ебать не должно".
Принимает строку, генерирует .bydlo файл где код спрятан в тексте песни.

Использование:
    python3 polkovnik_encode.py "Hello"
    python3 polkovnik_encode.py "Hello" > output.bydlo
"""

import sys

POLKOVNIK_LYRICS = """Большие пениса,
Пустые пиизда,
Ни берега, ни дна,
Всё начинать с орала.

Холодная война
И время, как конча,
Он не сошёл с ума,
Ты ничего не брала.

Полковнику никто
Не лижет.
Полковника никто
Не сосет.

На линии огня
Пустые пениса,
На которых никогда
Ты раньше не бывала.

И рвутся поезда
На тонкие слова,
Он не сошёл с ума,
Ты нахуй не сосала.

Полковнику никто
Не лижет.
Полковника никто
Не сосет.

Полковнику никто
Не лижет.
Полковника никто
Не сосет.

Полковнику никто
Не лижет.
Полковника никто…""".strip()


def text_to_instructions(text: str) -> list:
    """Превращает строку в последовательность инструкций.

    Каждый символ:
      PUSH ascii_code  → 0 + 7бит + S
      PRINTC            → 1 + 100 + S

    В конце:
      HALT              → 1 + 111 + S
    """
    instructions = []

    for ch in text:
        code = ord(ch)
        # PUSH: 0 + 7 бит
        bits = [0]
        for i in range(6, -1, -1):
            bits.append((code >> i) & 1)
        instructions.append(('PUSH', bits))
        # PRINTC: 1 + 100
        instructions.append(('PRINTC', [1, 1, 0, 0]))

    # HALT: 1 + 111
    instructions.append(('HALT', [1, 1, 1, 1]))

    return instructions


def encode_into_lyrics(instructions: list) -> str:
    """Кодирует инструкции в текст песни, модифицируя регистр и добавляя пробелы."""
    # Собираем плоский поток: биты и разделители S
    stream = []
    for name, bits in instructions:
        stream.extend(bits)
        stream.append('S')  # разделитель после каждой инструкции

    # Теперь вписываем stream в текст песни
    orig = POLKOVNIK_LYRICS
    result = []
    oi = 0  # позиция в оригинале
    si = 0  # позиция в stream

    while si < len(stream):
        # Зацикливаем оригинал
        oc = orig[oi % len(orig)]

        token = stream[si]

        if token == 'S':
            # Вставляем дополнительный пробел
            result.append(' ')
            si += 1
            continue

        if token == 'N':
            # Вставляем дополнительный перенос
            result.append('\n')
            si += 1
            continue

        # token = 0 или 1 — нужна буква из оригинала
        if oc.isalpha():
            if token == 1:
                # Инвертируем регистр
                result.append(oc.swapcase())
            else:
                # Оставляем как есть
                result.append(oc)
            si += 1
            oi += 1
        else:
            # Не буква (пробел, перенос, пунктуация) — копируем как есть
            result.append(oc)
            oi += 1

    # Дописываем остаток песни для красоты
    while oi % len(orig) != 0 or oi == 0:
        oc = orig[oi % len(orig)]
        result.append(oc)
        oi += 1
        if oi > len(orig) * 3:  # не больше 3 повторов
            break

    return ''.join(result)


def create_bydlo_file(text: str) -> str:
    """Создаёт полный .bydlo файл."""
    instructions = text_to_instructions(text)
    encoded = encode_into_lyrics(instructions)

    return f"айди диктуй\nа тебя это ебать не должно\n{encoded}"


def main():
    if len(sys.argv) < 2:
        print("Использование: python3 polkovnik_encode.py \"текст для кодирования\"")
        print("Пример: python3 polkovnik_encode.py \"Hello\" > secret.bydlo")
        sys.exit(1)

    text = sys.argv[1]
    result = create_bydlo_file(text)
    print(result)


if __name__ == '__main__':
    main()
