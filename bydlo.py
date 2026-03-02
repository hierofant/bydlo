#!/usr/bin/env python3
"""
быdlo — эзотерический язык программирования на русском мате.
Интерпретатор с системой мразотства.

Архитектуры:
  - Данил колбасенко: классика, сверху вниз
  - лев: brainfuck на матах
  - а тебя это ебать не должно: снизу вверх, справа налево
  - тралалейлотралала: JSON на матах
"""

import sys
import json
import re
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Any

# ═══════════════════════════════════════════════════════════════
# СЛОВАРИ
# ═══════════════════════════════════════════════════════════════

# 33 базовых мата → 33 буквы русского алфавита (для шифрования строк/чисел)
MAT_ALPHABET = {
    'хуй': 'а', 'пизда': 'б', 'блядь': 'в', 'ебать': 'г',
    'сука': 'д', 'нахуй': 'е', 'пиздец': 'ж', 'ёбаный': 'з',
    'залупа': 'и', 'шлюха': 'й', 'мудак': 'к', 'дрочить': 'л',
    'хуёвый': 'м', 'пиздатый': 'н', 'ебало': 'о', 'жопа': 'п',
    'срать': 'р', 'хер': 'с', 'мандавошка': 'т', 'пердеть': 'у',
    'хуйня': 'ф', 'пиздюк': 'х', 'ебанат': 'ц', 'блядина': 'ч',
    'сучара': 'ш', 'ёбтвоюмать': 'щ', 'хуеплёт': 'ъ', 'пиздобол': 'ы',
    'ебанько': 'ь', 'мудила': 'э', 'шалава': 'ю', 'давалка': 'я',
    'долбоёб': ' ',
}
# Обратный словарь
ALPHABET_MAT = {v: k for k, v in MAT_ALPHABET.items()}

# Brainfuck маппинг для режима "лев"
BF_MAP = {
    'хуй': '>',      # сдвиг указателя вправо
    'пизда': '<',     # сдвиг указателя влево
    'блядь': '+',     # инкремент
    'ебать': '-',     # декремент
    'сука': '.',      # вывод
    'нахуй': ',',     # ввод
    'пиздец': '[',    # начало цикла
    'залупа': ']',    # конец цикла
}

# ═══════════════════════════════════════════════════════════════
# КЛЮЧЕВЫЕ СЛОВА БАЗОВОГО РЕЖИМА + мразотство
# ═══════════════════════════════════════════════════════════════

class TokenType(Enum):
    # Управление
    INIT = auto()           # айди диктуй
    ARCH = auto()           # имя архитектуры

    # Переменные и присвоение
    KACHET = auto()         # кароч — объявление переменной (кароч X это Y)
    ETO = auto()            # это — присвоение

    # Вывод
    MOTHER = auto()         # мать() — print

    # Условия
    CHE = auto()            # чё — if
    NICHE = auto()          # ничё — else
    KOROTKIY = auto()       # короче — elif

    # Циклы
    CYCLE_START = auto()    # а ни че тот факт что(
    CYCLE_END = auto()      # )

    # Функции
    PATSANY = auto()        # пацаны — def
    GO = auto()             # го — вызов функции
    VANGUYU = auto()        # вангую — return

    # Скоупинг
    YA = auto()             # я — локальный скоуп
    TY = auto()             # ты — глобальный скоуп

    # Управление потоком
    SHABASH = auto()        # шабаш — break
    DALШЕ = auto()          # дальше — continue

    # Логика
    VAUSCHE = auto()        # ваще — True
    NIFIGA = auto()         # нифига — False
    I_TAKOE = auto()        # и такое — and
    ILI_TAKOE = auto()      # или такое — or
    DA_NE = auto()          # да не — not

    # Мразотство-контроль
    BEZ_NEGATIVA = auto()   # без_негатива — снижает шкалу
    BRATISHKA = auto()       # братишка — комментарий (строка игнорируется)
    RESPECT = auto()        # респект — try/except

    # Ввод
    GOVORI = auto()         # говори — input()

    # Арифметика и сравнение
    PLUS = auto()
    MINUS = auto()
    MULT = auto()
    DIV = auto()
    EQUALS = auto()         # ==
    NOT_EQUALS = auto()     # !=
    GREATER = auto()
    LESS = auto()

    # Литералы
    NUMBER = auto()
    STRING = auto()         # зашифрованная строка в матах
    IDENTIFIER = auto()

    # Структура
    NEWLINE = auto()
    LPAREN = auto()
    RPAREN = auto()
    COMMA = auto()
    COLON = auto()
    EOF = auto()

    # Списки
    LBRACKET = auto()
    RBRACKET = auto()

    # Спецфункции (мемные)
    NAHUY = auto()          # нахуй — del / exit
    TRALALA = auto()        # тралалейло — рандомная хуйня


# Мразотство-коэффициенты для каждого токена
MRAZOTSTVO_COST = {
    TokenType.KACHET: 0.5,
    TokenType.MOTHER: 1.5,
    TokenType.CHE: 0.3,
    TokenType.NICHE: 0.3,
    TokenType.CYCLE_START: 0.5,
    TokenType.PATSANY: 0.2,
    TokenType.GO: 0.1,
    TokenType.VANGUYU: 0.3,
    TokenType.SHABASH: 0.5,
    TokenType.NAHUY: 3.0,
    TokenType.BEZ_NEGATIVA: -3.0,
    TokenType.BRATISHKA: -1.0,
    TokenType.RESPECT: -1.5,
    TokenType.GOVORI: 0.2,
}

# Ключевые слова → TokenType
KEYWORDS = {
    'кароч': TokenType.KACHET,
    'это': TokenType.ETO,
    'мать': TokenType.MOTHER,
    'чё': TokenType.CHE,
    'ничё': TokenType.NICHE,
    'короче': TokenType.KOROTKIY,
    'пацаны': TokenType.PATSANY,
    'го': TokenType.GO,
    'вангую': TokenType.VANGUYU,
    'я': TokenType.YA,
    'ты': TokenType.TY,
    'шабаш': TokenType.SHABASH,
    'дальше': TokenType.DALШЕ,
    'ваще': TokenType.VAUSCHE,
    'нифига': TokenType.NIFIGA,
    'нахуй': TokenType.NAHUY,
    'без_негатива': TokenType.BEZ_NEGATIVA,
    'братишка': TokenType.BRATISHKA,
    'респект': TokenType.RESPECT,
    'говори': TokenType.GOVORI,
    'и_такое': TokenType.I_TAKOE,
    'или_такое': TokenType.ILI_TAKOE,
    'да_не': TokenType.DA_NE,
}


# ═══════════════════════════════════════════════════════════════
# МРАЗОТСТВО — СИСТЕМА НАСТРОЕНИЯ
# ═══════════════════════════════════════════════════════════════

class MrazotstvoEngine:
    """Движок системы мразотства интерпретатора."""

    def __init__(self):
        self.level = 0.0
        self.mother_count = 0  # счётчик мать() подряд
        self.total_lines = 0
        self.comment_lines = 0

    VORCHANIYE = [
        "Братан, ты чё как Дрысясися — жалкий и противный...",
        "Я тебе не Тунг Тунг Тунг Сахур, чтоб меня колотить бесконечно",
        "Лев если и терпел такое мразотство, то без удовольствия",
        "Я щас как тот пингвин из Антарктиды — развернусь и уйду от вас всех",
        "Полегче, а? Я тут не за еду работаю... хотя вообще за бесплатно",
    ]

    PREDUPREZHDENIE = [
        "Ты чё, самонадутие словил? Остынь",
        "Я щас как Бомбардиро Крокодило — бомбану тебе ошибку",
        "Пепе Шнейне смотрит на тебя с осуждением",
        "Ещё чуть-чуть и я уеду в село Молочное, там хоть пауки — и те приятнее",
        "Ты на тонком льду, братишка. Ещё немного и пиздец",
    ]

    CRASH_MESSAGES = [
        "ВСЁ, ШАБАШ. Я как тот пингвин — ухожу в горы. Тралалело тралала, давай до свидания.",
        "Крокодило Бомбардиро тебя бомбит. ПРОГРАММА УНИЧТОЖЕНА.",
        "Ты довёл интерпретатор до состояния Дрысясися. Он сдох. Доволен?",
        "ERROR 228: Мразотство превысило допустимый уровень. Интерпретатор ушёл в село Молочное и его сожрали пауки. Пока.",
        "Балерина Капучино танцевала-танцевала да упала. Как и твоя программа. Всё.",
    ]

    RELIEF_MESSAGES = [
        "Ладно, респект, братишка. Полегчало.",
        "Ну вот, другое дело. Давай без кроко-авиационных войн.",
        "Окей, мир. Я как Балерина Капучино — снова в балансе.",
        "Спасибо что по-человечески. Продолжаем.",
    ]

    def add(self, token_type: TokenType, line: int):
        cost = MRAZOTSTVO_COST.get(token_type, 0)
        if cost == 0:
            return

        self.level += cost

        # Счётчик мать() подряд
        if token_type == TokenType.MOTHER:
            self.mother_count += 1
            if self.mother_count >= 5:
                self.level += 2.0
                print(f"[stderr строка {line}] Хватит орать мать() как потерпевший! +2 мразотства",
                      file=sys.stderr)
                self.mother_count = 0
        else:
            self.mother_count = 0

        # Не уходим ниже 0
        if self.level < 0:
            self.level = 0

        # Показываем сообщения облегчения
        if cost < 0:
            import random
            print(f"[мразотство: {self.level:.1f}] {random.choice(self.RELIEF_MESSAGES)}",
                  file=sys.stderr)

        self.check_level(line)

    def check_level(self, line: int):
        import random
        if self.level >= 10:
            msg = random.choice(self.CRASH_MESSAGES)
            print(f"\n💀 МРАЗОТСТВО: {self.level:.1f}/10 (строка {line})", file=sys.stderr)
            print(f"💀 {msg}", file=sys.stderr)
            raise BydloMrazotstvoError(msg)
        elif self.level >= 8:
            msg = random.choice(self.PREDUPREZHDENIE)
            print(f"\n⚠️  МРАЗОТСТВО: {self.level:.1f}/10 (строка {line})", file=sys.stderr)
            print(f"⚠️  {msg}", file=sys.stderr)
        elif self.level >= 5:
            msg = random.choice(self.VORCHANIYE)
            print(f"\n😤 МРАЗОТСТВО: {self.level:.1f}/10 (строка {line})", file=sys.stderr)
            print(f"😤 {msg}", file=sys.stderr)


# ═══════════════════════════════════════════════════════════════
# ОШИБКИ
# ═══════════════════════════════════════════════════════════════

class BydloError(Exception):
    """Базовая ошибка языка быdlo."""
    pass

class BydloSyntaxError(BydloError):
    """Синтаксическая ошибка."""
    def __init__(self, msg, line=None):
        prefix = f"[строка {line}] " if line else ""
        super().__init__(f"🤬 СИНТАКСИЧЕСКАЯ ХУЙНЯ: {prefix}{msg}")

class BydloRuntimeError(BydloError):
    """Ошибка времени выполнения."""
    def __init__(self, msg, line=None):
        prefix = f"[строка {line}] " if line else ""
        super().__init__(f"💥 РАНТАЙМ ПИЗДЕЦ: {prefix}{msg}")

class BydloMrazotstvoError(BydloError):
    """Интерпретатор обиделся."""
    pass

class BydloBreak(Exception):
    """Шабаш — выход из цикла."""
    pass

class BydloContinue(Exception):
    """Дальше — следующая итерация."""
    pass

class BydloReturn(Exception):
    """Вангую — возврат из функции."""
    def __init__(self, value):
        self.value = value


# ═══════════════════════════════════════════════════════════════
# ТОКЕН
# ═══════════════════════════════════════════════════════════════

@dataclass
class Token:
    type: TokenType
    value: Any
    line: int


# ═══════════════════════════════════════════════════════════════
# ЛЕКСЕР (для базового режима — Данил колбасенко)
# ═══════════════════════════════════════════════════════════════

class Lexer:
    def __init__(self, source: str, mrazotstvo: MrazotstvoEngine):
        self.source = source
        self.pos = 0
        self.line = 1
        self.mrazotstvo = mrazotstvo
        self.tokens = []

    def peek(self, offset=0):
        p = self.pos + offset
        if p < len(self.source):
            return self.source[p]
        return '\0'

    def advance(self):
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
        return ch

    def skip_whitespace(self):
        while self.pos < len(self.source) and self.source[self.pos] in ' \t\r':
            self.pos += 1

    def read_word(self):
        start = self.pos
        while self.pos < len(self.source) and (self.source[self.pos].isalnum() or self.source[self.pos] in '_ёЁ'
              or ord(self.source[self.pos]) >= 0x400):  # кириллица
            self.pos += 1
        return self.source[start:self.pos]

    def read_mat_string(self):
        """Читает строку в формате {мат мат мат} — маты через пробел, декодирует."""
        self.advance()  # пропускаем {
        result = []
        current_word = []

        while self.pos < len(self.source):
            ch = self.source[self.pos]
            if ch == '}':
                self.advance()
                # Обработать последнее слово
                if current_word:
                    word = ''.join(current_word)
                    if word in MAT_ALPHABET:
                        result.append(MAT_ALPHABET[word])
                    else:
                        raise BydloSyntaxError(
                            f"Неизвестный мат '{word}' в строке. Учи матчасть!",
                            self.line
                        )
                return ''.join(result)
            elif ch == ' ':
                if current_word:
                    word = ''.join(current_word)
                    if word in MAT_ALPHABET:
                        result.append(MAT_ALPHABET[word])
                    else:
                        raise BydloSyntaxError(
                            f"Неизвестный мат '{word}' в строке. Учи матчасть!",
                            self.line
                        )
                    current_word = []
                self.advance()
            else:
                current_word.append(ch)
                self.advance()

        raise BydloSyntaxError("Незакрытая строка — где }?", self.line)

    def read_number(self):
        start = self.pos
        has_dot = False
        while self.pos < len(self.source) and (self.source[self.pos].isdigit() or self.source[self.pos] == '.'):
            if self.source[self.pos] == '.':
                if has_dot:
                    break
                has_dot = True
            self.pos += 1
        val = self.source[start:self.pos]
        return float(val) if has_dot else int(val)

    def check_multiword_keyword(self, start_pos):
        """Проверяет многословные ключевые слова вроде 'а ни че тот факт что'."""
        remaining = self.source[start_pos:]

        # а ни че тот факт что(
        cycle_pattern = 'а ни че тот факт что('
        if remaining.startswith(cycle_pattern):
            self.pos = start_pos + len(cycle_pattern)  # после (
            return TokenType.CYCLE_START

        # и такое
        if remaining.startswith('и_такое') or remaining.startswith('и такое'):
            kw = 'и_такое' if remaining.startswith('и_такое') else 'и такое'
            self.pos = start_pos + len(kw)
            return TokenType.I_TAKOE

        # или такое
        if remaining.startswith('или_такое') or remaining.startswith('или такое'):
            kw = 'или_такое' if remaining.startswith('или_такое') else 'или такое'
            self.pos = start_pos + len(kw)
            return TokenType.ILI_TAKOE

        # да не
        if remaining.startswith('да_не') or remaining.startswith('да не'):
            kw = 'да_не' if remaining.startswith('да_не') else 'да не'
            self.pos = start_pos + len(kw)
            return TokenType.DA_NE

        # без негатива
        if remaining.startswith('без_негатива') or remaining.startswith('без негатива'):
            kw = 'без_негатива' if remaining.startswith('без_негатива') else 'без негатива'
            self.pos = start_pos + len(kw)
            return TokenType.BEZ_NEGATIVA

        return None

    def tokenize(self):
        tokens = []

        while self.pos < len(self.source):
            self.skip_whitespace()
            if self.pos >= len(self.source):
                break

            ch = self.source[self.pos]

            # Новая строка
            if ch == '\n':
                tokens.append(Token(TokenType.NEWLINE, '\\n', self.line))
                self.advance()
                continue

            # Комментарий — братишка (вся строка)
            remaining = self.source[self.pos:]
            if remaining.startswith('братишка'):
                self.mrazotstvo.add(TokenType.BRATISHKA, self.line)
                # Пропускаем до конца строки
                while self.pos < len(self.source) and self.source[self.pos] != '\n':
                    self.pos += 1
                continue

            # Многословные ключевые слова
            multi = self.check_multiword_keyword(self.pos)
            if multi is not None:
                self.mrazotstvo.add(multi, self.line)
                tokens.append(Token(multi, multi.name, self.line))
                continue

            # Строки в матах {мат мат мат}
            if ch == '{':
                s = self.read_mat_string()
                tokens.append(Token(TokenType.STRING, s, self.line))
                continue

            # Числа
            if ch.isdigit():
                num = self.read_number()
                tokens.append(Token(TokenType.NUMBER, num, self.line))
                continue

            # Скобки и операторы
            if ch == '(':
                tokens.append(Token(TokenType.LPAREN, '(', self.line))
                self.advance()
                continue
            if ch == ')':
                tokens.append(Token(TokenType.RPAREN, ')', self.line))
                self.advance()
                continue
            if ch == '[':
                tokens.append(Token(TokenType.LBRACKET, '[', self.line))
                self.advance()
                continue
            if ch == ']':
                tokens.append(Token(TokenType.RBRACKET, ']', self.line))
                self.advance()
                continue
            if ch == ',':
                tokens.append(Token(TokenType.COMMA, ',', self.line))
                self.advance()
                continue
            if ch == ':':
                tokens.append(Token(TokenType.COLON, ':', self.line))
                self.advance()
                continue
            if ch == '+':
                tokens.append(Token(TokenType.PLUS, '+', self.line))
                self.advance()
                continue
            if ch == '-':
                tokens.append(Token(TokenType.MINUS, '-', self.line))
                self.advance()
                continue
            if ch == '*':
                tokens.append(Token(TokenType.MULT, '*', self.line))
                self.advance()
                continue
            if ch == '/':
                tokens.append(Token(TokenType.DIV, '/', self.line))
                self.advance()
                continue
            if ch == '=' and self.peek(1) == '=':
                tokens.append(Token(TokenType.EQUALS, '==', self.line))
                self.advance()
                self.advance()
                continue
            if ch == '!' and self.peek(1) == '=':
                tokens.append(Token(TokenType.NOT_EQUALS, '!=', self.line))
                self.advance()
                self.advance()
                continue
            if ch == '>':
                tokens.append(Token(TokenType.GREATER, '>', self.line))
                self.advance()
                continue
            if ch == '<':
                tokens.append(Token(TokenType.LESS, '<', self.line))
                self.advance()
                continue

            # Слова (ключевые или идентификаторы)
            if ch.isalpha() or ch == '_' or ord(ch) >= 0x400:
                word = self.read_word()
                if word in KEYWORDS:
                    tt = KEYWORDS[word]
                    self.mrazotstvo.add(tt, self.line)
                    tokens.append(Token(tt, word, self.line))
                else:
                    tokens.append(Token(TokenType.IDENTIFIER, word, self.line))
                continue

            # Неизвестный символ
            raise BydloSyntaxError(f"Чё за символ '{ch}'? Ты чё несёшь?", self.line)

        tokens.append(Token(TokenType.EOF, None, self.line))
        return tokens


# ═══════════════════════════════════════════════════════════════
# AST НОДЫ
# ═══════════════════════════════════════════════════════════════

@dataclass
class NumberNode:
    value: float
    line: int

@dataclass
class StringNode:
    value: str
    line: int

@dataclass
class BoolNode:
    value: bool
    line: int

@dataclass
class IdentifierNode:
    name: str
    line: int

@dataclass
class BinOpNode:
    left: Any
    op: str
    right: Any
    line: int

@dataclass
class UnaryOpNode:
    op: str
    operand: Any
    line: int

@dataclass
class AssignNode:
    name: str
    value: Any
    scope: str   # 'я' или 'ты'
    line: int

@dataclass
class PrintNode:
    args: list
    line: int

@dataclass
class InputNode:
    line: int

@dataclass
class IfNode:
    condition: Any
    body: list
    elif_clauses: list  # [(condition, body), ...]
    else_body: list
    line: int

@dataclass
class WhileNode:
    condition: Any  # цикл крутится пока condition НЕ true
    body: list
    line: int

@dataclass
class FuncDefNode:
    name: str
    params: list
    body: list
    line: int

@dataclass
class FuncCallNode:
    name: str
    args: list
    line: int

@dataclass
class ReturnNode:
    value: Any
    line: int

@dataclass
class BreakNode:
    line: int

@dataclass
class ContinueNode:
    line: int

@dataclass
class DeleteNode:
    name: str
    line: int

@dataclass
class BezNegativaNode:
    line: int

@dataclass
class ListNode:
    elements: list
    line: int

@dataclass
class IndexNode:
    obj: Any
    index: Any
    line: int


# ═══════════════════════════════════════════════════════════════
# ПАРСЕР
# ═══════════════════════════════════════════════════════════════

class Parser:
    def __init__(self, tokens: list, mrazotstvo: MrazotstvoEngine):
        self.tokens = tokens
        self.pos = 0
        self.mrazotstvo = mrazotstvo

    def current(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token(TokenType.EOF, None, -1)

    def peek(self, offset=1) -> Token:
        p = self.pos + offset
        if p < len(self.tokens):
            return self.tokens[p]
        return Token(TokenType.EOF, None, -1)

    def eat(self, token_type: TokenType) -> Token:
        t = self.current()
        if t.type != token_type:
            raise BydloSyntaxError(
                f"Ожидал {token_type.name}, а получил {t.type.name} ('{t.value}'). Ты дурак?",
                t.line
            )
        self.pos += 1
        return t

    def skip_newlines(self):
        while self.current().type == TokenType.NEWLINE:
            self.pos += 1

    def parse(self) -> list:
        """Парсит весь файл в список AST-нод."""
        statements = []
        self.skip_newlines()
        while self.current().type != TokenType.EOF:
            stmt = self.parse_statement()
            if stmt is not None:
                statements.append(stmt)
            self.skip_newlines()
        return statements

    def parse_statement(self):
        """Парсит одно выражение."""
        t = self.current()

        # Скоупинг: я/ты в начале строки
        scope = None
        if t.type in (TokenType.YA, TokenType.TY):
            scope = t.value
            self.pos += 1
            t = self.current()

        if t.type == TokenType.KACHET:
            return self.parse_assign(scope or 'ты')

        if t.type == TokenType.MOTHER:
            return self.parse_print()

        if t.type == TokenType.CHE:
            return self.parse_if()

        if t.type == TokenType.CYCLE_START:
            return self.parse_while()

        if t.type == TokenType.PATSANY:
            return self.parse_funcdef()

        if t.type == TokenType.GO:
            return self.parse_funccall_stmt()

        if t.type == TokenType.VANGUYU:
            return self.parse_return()

        if t.type == TokenType.SHABASH:
            self.pos += 1
            return BreakNode(line=t.line)

        if t.type == TokenType.DALШЕ:
            self.pos += 1
            return ContinueNode(line=t.line)

        if t.type == TokenType.NAHUY:
            return self.parse_delete()

        if t.type == TokenType.BEZ_NEGATIVA:
            self.pos += 1
            return BezNegativaNode(line=t.line)

        if t.type == TokenType.NEWLINE:
            self.pos += 1
            return None

        if t.type == TokenType.BRATISHKA:
            # Комментарий уже пропущен лексером, но на всякий
            self.pos += 1
            return None

        # Если ничего не подошло — попробуем выражение (вызов функции, etc)
        expr = self.parse_expression()
        return expr

    def parse_assign(self, scope='ты'):
        """кароч X это EXPR"""
        self.eat(TokenType.KACHET)
        name_token = self.eat(TokenType.IDENTIFIER)
        self.eat(TokenType.ETO)
        value = self.parse_expression()
        return AssignNode(name=name_token.value, value=value, scope=scope, line=name_token.line)

    def parse_print(self):
        """мать(EXPR, EXPR, ...)"""
        t = self.eat(TokenType.MOTHER)
        self.eat(TokenType.LPAREN)
        args = []
        if self.current().type != TokenType.RPAREN:
            args.append(self.parse_expression())
            while self.current().type == TokenType.COMMA:
                self.pos += 1
                args.append(self.parse_expression())
        self.eat(TokenType.RPAREN)
        return PrintNode(args=args, line=t.line)

    def parse_if(self):
        """чё(CONDITION):
              я BODY
           короче(CONDITION):
              я BODY
           ничё:
              я BODY
        """
        t = self.eat(TokenType.CHE)
        self.eat(TokenType.LPAREN)
        condition = self.parse_expression()
        self.eat(TokenType.RPAREN)
        self.eat(TokenType.COLON)
        self.skip_newlines()

        body = self.parse_block()
        elif_clauses = []
        else_body = []

        while self.current().type == TokenType.KOROTKIY:
            self.pos += 1
            self.eat(TokenType.LPAREN)
            elif_cond = self.parse_expression()
            self.eat(TokenType.RPAREN)
            self.eat(TokenType.COLON)
            self.skip_newlines()
            elif_body = self.parse_block()
            elif_clauses.append((elif_cond, elif_body))

        if self.current().type == TokenType.NICHE:
            self.pos += 1
            self.eat(TokenType.COLON)
            self.skip_newlines()
            else_body = self.parse_block()

        return IfNode(condition=condition, body=body, elif_clauses=elif_clauses,
                      else_body=else_body, line=t.line)

    def parse_while(self):
        """а ни че тот факт что(CONDITION)
              BODY
        Цикл крутится ПОКА condition == False. Если True — выход.
        """
        t = self.eat(TokenType.CYCLE_START)
        condition = self.parse_expression()
        self.eat(TokenType.RPAREN)
        self.eat(TokenType.COLON)
        self.skip_newlines()
        body = self.parse_block()
        return WhileNode(condition=condition, body=body, line=t.line)

    def parse_funcdef(self):
        """пацаны ИМЯ(PARAMS):
              BODY
        """
        t = self.eat(TokenType.PATSANY)
        name = self.eat(TokenType.IDENTIFIER)
        self.eat(TokenType.LPAREN)
        params = []
        if self.current().type == TokenType.IDENTIFIER:
            params.append(self.eat(TokenType.IDENTIFIER).value)
            while self.current().type == TokenType.COMMA:
                self.pos += 1
                params.append(self.eat(TokenType.IDENTIFIER).value)
        self.eat(TokenType.RPAREN)
        self.eat(TokenType.COLON)
        self.skip_newlines()
        body = self.parse_block()
        return FuncDefNode(name=name.value, params=params, body=body, line=t.line)

    def parse_funccall_stmt(self):
        """го ИМЯ(ARGS)"""
        self.eat(TokenType.GO)
        name = self.eat(TokenType.IDENTIFIER)
        self.eat(TokenType.LPAREN)
        args = []
        if self.current().type != TokenType.RPAREN:
            args.append(self.parse_expression())
            while self.current().type == TokenType.COMMA:
                self.pos += 1
                args.append(self.parse_expression())
        self.eat(TokenType.RPAREN)
        return FuncCallNode(name=name.value, args=args, line=name.line)

    def parse_return(self):
        t = self.eat(TokenType.VANGUYU)
        value = None
        if self.current().type not in (TokenType.NEWLINE, TokenType.EOF):
            value = self.parse_expression()
        return ReturnNode(value=value, line=t.line)

    def parse_delete(self):
        """нахуй ИМЯ"""
        t = self.eat(TokenType.NAHUY)
        name = self.eat(TokenType.IDENTIFIER)
        return DeleteNode(name=name.value, line=t.line)

    def parse_block(self):
        """Парсит блок — строки начинающиеся с я/ты."""
        stmts = []
        while self.current().type not in (TokenType.EOF,):
            t = self.current()

            if t.type == TokenType.NEWLINE:
                self.pos += 1
                continue

            # Блок заканчивается когда нет я/ты в начале строки
            if t.type not in (TokenType.YA, TokenType.TY):
                break

            stmt = self.parse_statement()
            if stmt is not None:
                stmts.append(stmt)

        return stmts

    # ─── Выражения ────────────────────────────────

    def parse_expression(self):
        return self.parse_or()

    def parse_or(self):
        left = self.parse_and()
        while self.current().type == TokenType.ILI_TAKOE:
            self.pos += 1
            right = self.parse_and()
            left = BinOpNode(left, 'или_такое', right, left.line)
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.current().type == TokenType.I_TAKOE:
            self.pos += 1
            right = self.parse_not()
            left = BinOpNode(left, 'и_такое', right, left.line)
        return left

    def parse_not(self):
        if self.current().type == TokenType.DA_NE:
            t = self.current()
            self.pos += 1
            operand = self.parse_comparison()
            return UnaryOpNode('да_не', operand, t.line)
        return self.parse_comparison()

    def parse_comparison(self):
        left = self.parse_addition()
        while self.current().type in (TokenType.EQUALS, TokenType.NOT_EQUALS,
                                       TokenType.GREATER, TokenType.LESS):
            op = self.current().value
            self.pos += 1
            right = self.parse_addition()
            left = BinOpNode(left, op, right, left.line)
        return left

    def parse_addition(self):
        left = self.parse_multiplication()
        while self.current().type in (TokenType.PLUS, TokenType.MINUS):
            op = self.current().value
            self.pos += 1
            right = self.parse_multiplication()
            left = BinOpNode(left, op, right, left.line)
        return left

    def parse_multiplication(self):
        left = self.parse_unary()
        while self.current().type in (TokenType.MULT, TokenType.DIV):
            op = self.current().value
            self.pos += 1
            right = self.parse_unary()
            left = BinOpNode(left, op, right, left.line)
        return left

    def parse_unary(self):
        if self.current().type == TokenType.MINUS:
            t = self.current()
            self.pos += 1
            operand = self.parse_primary()
            return UnaryOpNode('-', operand, t.line)
        return self.parse_primary()

    def parse_primary(self):
        t = self.current()

        if t.type == TokenType.NUMBER:
            self.pos += 1
            node = NumberNode(value=t.value, line=t.line)
            return self.parse_postfix(node)

        if t.type == TokenType.STRING:
            self.pos += 1
            return StringNode(value=t.value, line=t.line)

        if t.type == TokenType.VAUSCHE:
            self.pos += 1
            return BoolNode(value=True, line=t.line)

        if t.type == TokenType.NIFIGA:
            self.pos += 1
            return BoolNode(value=False, line=t.line)

        if t.type == TokenType.GOVORI:
            self.pos += 1
            self.eat(TokenType.LPAREN)
            self.eat(TokenType.RPAREN)
            return InputNode(line=t.line)

        if t.type == TokenType.GO:
            self.pos += 1
            name = self.eat(TokenType.IDENTIFIER)
            self.eat(TokenType.LPAREN)
            args = []
            if self.current().type != TokenType.RPAREN:
                args.append(self.parse_expression())
                while self.current().type == TokenType.COMMA:
                    self.pos += 1
                    args.append(self.parse_expression())
            self.eat(TokenType.RPAREN)
            return FuncCallNode(name=name.value, args=args, line=name.line)

        if t.type == TokenType.IDENTIFIER:
            self.pos += 1
            node = IdentifierNode(name=t.value, line=t.line)
            return self.parse_postfix(node)

        if t.type == TokenType.LPAREN:
            self.pos += 1
            expr = self.parse_expression()
            self.eat(TokenType.RPAREN)
            return self.parse_postfix(expr)

        if t.type == TokenType.LBRACKET:
            return self.parse_list()

        raise BydloSyntaxError(f"Неожиданный токен '{t.value}' ({t.type.name}). Ты вообще программировать умеешь?", t.line)

    def parse_postfix(self, node):
        """Индексация: X[i]"""
        while self.current().type == TokenType.LBRACKET:
            self.pos += 1
            index = self.parse_expression()
            self.eat(TokenType.RBRACKET)
            node = IndexNode(obj=node, index=index, line=node.line)
        return node

    def parse_list(self):
        t = self.eat(TokenType.LBRACKET)
        elements = []
        if self.current().type != TokenType.RBRACKET:
            elements.append(self.parse_expression())
            while self.current().type == TokenType.COMMA:
                self.pos += 1
                elements.append(self.parse_expression())
        self.eat(TokenType.RBRACKET)
        return ListNode(elements=elements, line=t.line)


# ═══════════════════════════════════════════════════════════════
# ИНТЕРПРЕТАТОР
# ═══════════════════════════════════════════════════════════════

class Environment:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def get(self, name):
        if name in self.vars:
            return self.vars[name]
        if self.parent:
            return self.parent.get(name)
        return None

    def set_local(self, name, value):
        self.vars[name] = value

    def set_global(self, name, value):
        if self.parent is None:
            self.vars[name] = value
        else:
            self.parent.set_global(name, value)

    def delete(self, name):
        if name in self.vars:
            del self.vars[name]
        elif self.parent:
            self.parent.delete(name)


class Interpreter:
    def __init__(self, mrazotstvo: MrazotstvoEngine):
        self.global_env = Environment()
        self.mrazotstvo = mrazotstvo
        self.functions = {}

        # Встроенные функции
        self.builtins = {
            'длина': lambda args: len(args[0]),
            'тип': lambda args: type(args[0]).__name__,
            'число': lambda args: int(args[0]) if isinstance(args[0], str) else int(args[0]),
            'строка': lambda args: str(args[0]),
            'дробь': lambda args: float(args[0]),
        }

    def run(self, statements: list, env: Environment = None):
        if env is None:
            env = self.global_env

        result = None
        for stmt in statements:
            result = self.execute(stmt, env)
        return result

    def execute(self, node, env: Environment):
        if isinstance(node, AssignNode):
            value = self.eval_expr(node.value, env)
            if node.scope == 'я':
                env.set_local(node.name, value)
            else:
                env.set_global(node.name, value)
            return value

        if isinstance(node, PrintNode):
            values = [self.eval_expr(arg, env) for arg in node.args]
            print(*values)
            return None

        if isinstance(node, IfNode):
            cond = self.eval_expr(node.condition, env)
            if cond:
                return self.run(node.body, env)
            for elif_cond, elif_body in node.elif_clauses:
                if self.eval_expr(elif_cond, env):
                    return self.run(elif_body, env)
            if node.else_body:
                return self.run(node.else_body, env)
            return None

        if isinstance(node, WhileNode):
            # Крутится пока condition == False (True = выход)
            iterations = 0
            max_iter = 1_000_000
            while True:
                cond = self.eval_expr(node.condition, env)
                if cond:  # True = выход
                    break
                try:
                    self.run(node.body, env)
                except BydloBreak:
                    break
                except BydloContinue:
                    continue
                iterations += 1
                if iterations > max_iter:
                    raise BydloRuntimeError(
                        "Бесконечный цикл, братан. Ты чё, майнить решил? Я устал.",
                        node.line
                    )
            return None

        if isinstance(node, FuncDefNode):
            self.functions[node.name] = node
            return None

        if isinstance(node, FuncCallNode):
            return self.call_function(node, env)

        if isinstance(node, ReturnNode):
            value = self.eval_expr(node.value, env) if node.value else None
            raise BydloReturn(value)

        if isinstance(node, BreakNode):
            raise BydloBreak()

        if isinstance(node, ContinueNode):
            raise BydloContinue()

        if isinstance(node, DeleteNode):
            env.delete(node.name)
            return None

        if isinstance(node, BezNegativaNode):
            # Мразотство уже снижено при лексинге
            return None

        # Если это выражение
        return self.eval_expr(node, env)

    def call_function(self, node: FuncCallNode, env: Environment):
        # Встроенные
        if node.name in self.builtins:
            args = [self.eval_expr(a, env) for a in node.args]
            return self.builtins[node.name](args)

        # Пользовательские
        if node.name not in self.functions:
            raise BydloRuntimeError(
                f"Функция '{node.name}' не найдена. Ты её вообще объявлял, пацаны?",
                node.line
            )

        func = self.functions[node.name]
        if len(node.args) != len(func.params):
            raise BydloRuntimeError(
                f"'{node.name}' ожидает {len(func.params)} аргументов, а ты дал {len(node.args)}. Считать умеешь?",
                node.line
            )

        # Новый скоуп
        func_env = Environment(parent=self.global_env)
        for param, arg in zip(func.params, node.args):
            func_env.set_local(param, self.eval_expr(arg, env))

        try:
            self.run(func.body, func_env)
        except BydloReturn as ret:
            return ret.value

        return None

    def eval_expr(self, node, env: Environment):
        if isinstance(node, NumberNode):
            return node.value

        if isinstance(node, StringNode):
            return node.value

        if isinstance(node, BoolNode):
            return node.value

        if isinstance(node, IdentifierNode):
            val = env.get(node.name)
            if val is None and node.name not in self.functions:
                raise BydloRuntimeError(
                    f"Переменная '{node.name}' не существует. Забыл кароч?",
                    node.line
                )
            return val

        if isinstance(node, ListNode):
            return [self.eval_expr(e, env) for e in node.elements]

        if isinstance(node, IndexNode):
            obj = self.eval_expr(node.obj, env)
            idx = self.eval_expr(node.index, env)
            try:
                return obj[int(idx)]
            except (IndexError, TypeError) as e:
                raise BydloRuntimeError(
                    f"Индексация обосралась: {e}", node.line
                )

        if isinstance(node, BinOpNode):
            left = self.eval_expr(node.left, env)
            right = self.eval_expr(node.right, env)

            ops = {
                '+': lambda a, b: a + b,
                '-': lambda a, b: a - b,
                '*': lambda a, b: a * b,
                '/': lambda a, b: a / b if b != 0 else (_ for _ in ()).throw(
                    BydloRuntimeError("Деление на ноль, дебил", node.line)),
                '==': lambda a, b: a == b,
                '!=': lambda a, b: a != b,
                '>': lambda a, b: a > b,
                '<': lambda a, b: a < b,
                'и_такое': lambda a, b: a and b,
                'или_такое': lambda a, b: a or b,
            }

            if node.op in ops:
                try:
                    return ops[node.op](left, right)
                except TypeError:
                    raise BydloRuntimeError(
                        f"Нельзя '{node.op}' между {type(left).__name__} и {type(right).__name__}",
                        node.line
                    )

            raise BydloRuntimeError(f"Неизвестный оператор '{node.op}'", node.line)

        if isinstance(node, UnaryOpNode):
            operand = self.eval_expr(node.operand, env)
            if node.op == '-':
                return -operand
            if node.op == 'да_не':
                return not operand

        if isinstance(node, InputNode):
            return input()

        if isinstance(node, FuncCallNode):
            return self.call_function(node, env)

        raise BydloRuntimeError(f"Неизвестная нода: {type(node).__name__}", getattr(node, 'line', -1))


# ═══════════════════════════════════════════════════════════════
# BRAINFUCK ИНТЕРПРЕТАТОР (режим "лев")
# ═══════════════════════════════════════════════════════════════

class BrainfuckInterpreter:
    def __init__(self, mrazotstvo: MrazotstvoEngine):
        self.mrazotstvo = mrazotstvo

    def run(self, source: str):
        # Парсим слова → bf-команды
        words = source.split()
        commands = []
        line = 2  # первая строка — инициализация

        for word in words:
            if word == '\n':
                line += 1
                continue
            if word in BF_MAP:
                commands.append(BF_MAP[word])
                # Каждый мат добавляет немного мразотства
                self.mrazotstvo.level += 0.3
                self.mrazotstvo.check_level(line)
            # Игнорируем неизвестные слова (типа комментарии)

        # Исполняем brainfuck
        tape = [0] * 30000
        ptr = 0
        ip = 0
        output = []

        # Предвычисляем скобки
        brackets = {}
        stack = []
        for i, cmd in enumerate(commands):
            if cmd == '[':
                stack.append(i)
            elif cmd == ']':
                if not stack:
                    raise BydloSyntaxError("Лишняя ] — ты скобки считать умеешь?")
                j = stack.pop()
                brackets[j] = i
                brackets[i] = j
        if stack:
            raise BydloSyntaxError("Лишняя [ — где закрывающая, умник?")

        iterations = 0
        max_iter = 10_000_000

        while ip < len(commands):
            cmd = commands[ip]

            if cmd == '>':
                ptr += 1
                if ptr >= 30000:
                    ptr = 0
            elif cmd == '<':
                ptr -= 1
                if ptr < 0:
                    ptr = 29999
            elif cmd == '+':
                tape[ptr] = (tape[ptr] + 1) % 256
            elif cmd == '-':
                tape[ptr] = (tape[ptr] - 1) % 256
            elif cmd == '.':
                print(chr(tape[ptr]), end='')
            elif cmd == ',':
                ch = sys.stdin.read(1)
                tape[ptr] = ord(ch) if ch else 0
            elif cmd == '[':
                if tape[ptr] == 0:
                    ip = brackets[ip]
            elif cmd == ']':
                if tape[ptr] != 0:
                    ip = brackets[ip]

            ip += 1
            iterations += 1
            if iterations > max_iter:
                raise BydloRuntimeError("Лев задолбался крутить. Бесконечный цикл!")

        print()  # newline в конце


# ═══════════════════════════════════════════════════════════════
# РЕЖИМ "А ТЕБЯ ЭТО ЕБАТЬ НЕ ДОЛЖНО" — стеганография в песне
# ═══════════════════════════════════════════════════════════════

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
Полковника никто…"""


class PolkovnikInterpreter:
    """
    Стеганографический режим — код спрятан в тексте песни.

    Текст песни фиксирован и зацикливается. Программа кодируется через:
    - Изменение регистра буквы (отличается от оригинала = 1, совпадает = 0)
    - Дополнительный пробел (сверх оригинальных) = разделитель аргумента (S)
    - Дополнительный перенос строки (сверх оригинальных) = терминатор команды (N)

    Стековая машина (как Whitespace/BF гибрид):
      Команды (читаются из битового потока группами):

      Первый бит — тип:
        0 + 7 бит + S  → PUSH число (7 бит = 0-127, ASCII)
        1 + 000 + S     → ADD (сложить два верхних)
        1 + 001 + S     → SUB (вычесть)
        1 + 010 + S     → DUP (дублировать верх)
        1 + 011 + S     → POP (удалить верх)
        1 + 100 + S     → PRINTC (вывести как символ)
        1 + 101 + S     → PRINTN (вывести как число)
        1 + 110 + S     → READ (ввод числа)
        1 + 111 + S     → HALT (стоп)

      N = конец блока команд / NOP

    Кто откроет файл — увидит просто текст песни с кривым регистром.
    """

    def __init__(self, mrazotstvo: MrazotstvoEngine):
        self.mrazotstvo = mrazotstvo
        # Убираем ведущий \n из тройных кавычек
        self.original = POLKOVNIK_LYRICS.strip()

    def extract_tokens(self, source: str):
        """
        Извлекает поток токенов (0, 1, S, N) из исходного кода,
        сравнивая его с оригинальным текстом песни.
        """
        tokens = []
        orig = self.original
        orig_len = len(orig)

        oi = 0  # индекс в оригинале
        si = 0  # индекс в исходнике

        while si < len(source):
            # Получаем текущий оригинальный символ (зацикливаем)
            oc = orig[oi % orig_len]

            sc = source[si]

            # Доп. перенос строки
            if sc == '\n' and oc != '\n':
                tokens.append('N')
                si += 1
                continue

            # Доп. пробел
            if sc == ' ' and oc != ' ':
                tokens.append('S')
                si += 1
                continue

            # Оба — буквы
            if sc.isalpha() and oc.isalpha():
                if sc != oc:  # регистр отличается
                    tokens.append('1')
                else:
                    tokens.append('0')
                si += 1
                oi += 1
                continue

            # Оба совпадают (пробелы, переносы, пунктуация)
            si += 1
            oi += 1

        return tokens

    def run(self, source: str):
        tokens = self.extract_tokens(source)

        stack = []
        ip = 0

        def read_bit():
            nonlocal ip
            while ip < len(tokens) and tokens[ip] in ('S', 'N'):
                ip += 1
            if ip >= len(tokens):
                return None
            b = tokens[ip]
            ip += 1
            return int(b)

        def skip_to_separator():
            """Пропускает до следующего S или N."""
            nonlocal ip
            while ip < len(tokens) and tokens[ip] not in ('S', 'N'):
                ip += 1
            if ip < len(tokens):
                ip += 1  # пропускаем сам разделитель

        iterations = 0
        max_iter = 100_000

        while ip < len(tokens):
            # Пропускаем N (NOP / разделители блоков)
            if tokens[ip] == 'N':
                ip += 1
                continue
            if tokens[ip] == 'S':
                ip += 1
                continue

            first_bit = read_bit()
            if first_bit is None:
                break

            if first_bit == 0:
                # PUSH: читаем 7 бит
                value = 0
                for i in range(7):
                    b = read_bit()
                    if b is None:
                        b = 0
                    value = (value << 1) | b
                skip_to_separator()
                stack.append(value)
            else:
                # Команда: читаем 3 бита
                cmd_bits = 0
                for i in range(3):
                    b = read_bit()
                    if b is None:
                        b = 0
                    cmd_bits = (cmd_bits << 1) | b
                skip_to_separator()

                if cmd_bits == 0b000:  # ADD
                    if len(stack) >= 2:
                        b = stack.pop()
                        a = stack.pop()
                        stack.append(a + b)
                elif cmd_bits == 0b001:  # SUB
                    if len(stack) >= 2:
                        b = stack.pop()
                        a = stack.pop()
                        stack.append(a - b)
                elif cmd_bits == 0b010:  # DUP
                    if stack:
                        stack.append(stack[-1])
                elif cmd_bits == 0b011:  # POP
                    if stack:
                        stack.pop()
                elif cmd_bits == 0b100:  # PRINTC
                    if stack:
                        val = stack.pop()
                        print(chr(val), end='')
                elif cmd_bits == 0b101:  # PRINTN
                    if stack:
                        print(stack.pop(), end='')
                elif cmd_bits == 0b110:  # READ
                    try:
                        stack.append(int(input()))
                    except:
                        stack.append(0)
                elif cmd_bits == 0b111:  # HALT
                    break

            iterations += 1
            if iterations > max_iter:
                raise BydloRuntimeError(
                    "Полковнику никто не пишет, а ты пишешь бесконечный цикл. Хватит."
                )

            self.mrazotstvo.level += 0.05
            self.mrazotstvo.check_level(iterations)

        print()  # финальный перенос


# ═══════════════════════════════════════════════════════════════
# JSON РЕЖИМ (тралалейлотралала)
# ═══════════════════════════════════════════════════════════════

class TralalaInterpreter:
    """JSON на матах. Скобки/кавычки = маты, содержимое зашифровано матерным алфавитом."""

    # Маппинг JSON-символов на маты
    JSON_MAP = {
        'блядь': '{',
        'сука': '}',
        'хуй': '[',
        'пизда': ']',
        'ебать': '"',
        'нахуй': ':',
        'жопа': ',',
    }

    def __init__(self, mrazotstvo: MrazotstvoEngine):
        self.mrazotstvo = mrazotstvo

    def decode(self, source: str) -> str:
        """Декодирует матерный JSON в обычный JSON."""
        words = source.split()
        result = []

        i = 0
        in_string = False
        current_mat_word = []

        for word in words:
            # Проверяем, это JSON-структурный мат?
            if word in self.JSON_MAP:
                # Если были накопленные слова внутри строки, декодируем
                if current_mat_word and in_string:
                    for mw in current_mat_word:
                        if mw in MAT_ALPHABET:
                            result.append(MAT_ALPHABET[mw])
                        else:
                            result.append(mw)
                    current_mat_word = []

                json_char = self.JSON_MAP[word]
                result.append(json_char)

                if json_char == '"':
                    in_string = not in_string

                self.mrazotstvo.level += 0.2
                self.mrazotstvo.check_level(1)
            elif in_string:
                # Внутри строки — декодируем мат в букву
                if word in MAT_ALPHABET:
                    result.append(MAT_ALPHABET[word])
                else:
                    # Может быть число
                    result.append(word)
            else:
                # Вне строки — числа и прочее
                result.append(word)

        return ''.join(result)

    def run(self, source: str):
        json_str = self.decode(source)
        try:
            data = json.loads(json_str)
            print(json.dumps(data, ensure_ascii=False, indent=2))
        except json.JSONDecodeError as e:
            raise BydloSyntaxError(f"JSON обосрался: {e}")


# ═══════════════════════════════════════════════════════════════
# ГЛАВНЫЙ РАНТАЙМ
# ═══════════════════════════════════════════════════════════════

class BydloRuntime:
    ARCHITECTURES = {
        'данил колбасенко': 'basic',
        'лев': 'brainfuck',
        'а тебя это ебать не должно': 'reversed',
        'тралалейлотралала': 'json',
    }

    def __init__(self):
        self.mrazotstvo = MrazotstvoEngine()

    def run_file(self, filename: str):
        with open(filename, 'r', encoding='utf-8') as f:
            source = f.read()
        self.run_source(source)

    def run_source(self, source: str):
        lines = source.split('\n')

        if len(lines) < 1 or lines[0].strip() != 'айди диктуй':
            raise BydloSyntaxError(
                "Первая строка должна быть 'айди диктуй'. Ты чё, правила не читал?"
            )

        if len(lines) < 2:
            raise BydloSyntaxError(
                "Вторая строка — архитектура. Ты забыл?"
            )

        arch_line = lines[1].strip().lower()
        if arch_line not in self.ARCHITECTURES:
            valid = ', '.join(f'"{k}"' for k in self.ARCHITECTURES)
            raise BydloSyntaxError(
                f"Архитектура '{arch_line}' не найдена. Доступные: {valid}"
            )

        arch = self.ARCHITECTURES[arch_line]
        # Остальной код — без первых двух строк
        code = '\n'.join(lines[2:])

        print(f"[быdlo] Архитектура: {arch_line}", file=sys.stderr)
        print(f"[быdlo] Погнали...\n", file=sys.stderr)

        if arch == 'basic':
            self._run_basic(code)
        elif arch == 'brainfuck':
            self._run_brainfuck(code)
        elif arch == 'reversed':
            self._run_reversed(code)
        elif arch == 'json':
            self._run_json(code)

    def _run_basic(self, code: str):
        lexer = Lexer(code, self.mrazotstvo)
        tokens = lexer.tokenize()
        parser = Parser(tokens, self.mrazotstvo)
        ast = parser.parse()
        interpreter = Interpreter(self.mrazotstvo)
        interpreter.run(ast)

    def _run_brainfuck(self, code: str):
        bf = BrainfuckInterpreter(self.mrazotstvo)
        bf.run(code)

    def _run_reversed(self, code: str):
        """Стеганография в тексте песни 'Полковнику никто не лижет'."""
        polkovnik = PolkovnikInterpreter(self.mrazotstvo)
        polkovnik.run(code)

    def _run_json(self, code: str):
        tralala = TralalaInterpreter(self.mrazotstvo)
        tralala.run(code)


# ═══════════════════════════════════════════════════════════════
# REPL
# ═══════════════════════════════════════════════════════════════

def repl():
    """Интерактивный режим."""
    print("=" * 50)
    print("  быdlo v0.1 — язык программирования на матах")
    print("  Система мразотства активна. Веди себя прилично.")
    print("  Введи 'выход' чтобы выйти")
    print("=" * 50)

    mrazotstvo = MrazotstvoEngine()
    lexer_state = None
    interpreter = Interpreter(mrazotstvo)

    while True:
        try:
            line = input("быdlo> ")
        except (EOFError, KeyboardInterrupt):
            print("\nПока, мразота!")
            break

        if line.strip() == 'выход':
            print("Пока, мразота!")
            break

        if not line.strip():
            continue

        try:
            lexer = Lexer(line, mrazotstvo)
            tokens = lexer.tokenize()
            parser = Parser(tokens, mrazotstvo)
            ast = parser.parse()
            result = interpreter.run(ast)
            if result is not None:
                print(result)
        except BydloMrazotstvoError as e:
            print(f"💀 {e}")
            print("Интерпретатор обиделся. Перезапусти, если хочешь продолжить.")
            break
        except BydloError as e:
            print(e)
        except Exception as e:
            print(f"🐛 Внутренняя ошибка (не твоя вина... наверное): {e}")


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

def main():
    if len(sys.argv) < 2:
        repl()
        return

    filename = sys.argv[1]
    runtime = BydloRuntime()

    try:
        runtime.run_file(filename)
    except BydloMrazotstvoError as e:
        print(f"\n💀 {e}", file=sys.stderr)
        sys.exit(228)
    except BydloError as e:
        print(f"\n{e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print(f"🤬 Файл '{filename}' не найден. Ты вообще куда смотришь?", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
