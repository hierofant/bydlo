# быdlo

**быdlo** is an esoteric programming language based on Russian obscene vocabulary. It combines a high-level imperative syntax with a unique behavioral code analysis system and four interchangeable execution architectures.

> 🇷🇺 [Документация на русском](README.md)

## Features

- **Four execution architectures** within a single language: a high-level imperative mode, a Brainfuck-compatible low-level mode, a steganographic mode with code hidden in plain text, and a structured data format
- **"Mrazotstvo" system** (behavioral analysis) — a built-in mechanism that tracks stylistic aggressiveness of the source code in real time. When the threshold is exceeded, the interpreter terminates execution
- **Cryptographic alphabet** — string literals are encoded using a lookup table of 33 lexemes mapped to the 33 letters of the Russian alphabet
- **Two-level scoping** — explicit control over local and global context at the instruction level
- **Steganographic encoding** — executable code can be hidden within the text of a literary work by modifying letter case

## Installation

```bash
git clone https://github.com/hierofant/bydlo.git
cd bydlo
python3 bydlo.py                # interactive mode (REPL)
python3 bydlo.py program.bydlo  # execute a file
```

Requirements: Python 3.8+. No external dependencies.

## Architectures

Every `.bydlo` file begins with a two-line header: an initialization directive and an architecture identifier.

```
айди диктуй
<architecture identifier>
```

### Данил колбасенко — Imperative Mode

A high-level interpreted language with Python-like semantics. Supports variables, conditionals, loops, functions, and recursion.

```
айди диктуй
данил колбасенко

кароч х это 10
мать(х + 5)
```

### лев — Brainfuck-Compatible Mode

Eight obscene lexemes are mapped to the eight Brainfuck commands. Fully compatible with existing BF algorithms.

| Lexeme    | BF Command | Description                    |
|-----------|-----------|--------------------------------|
| `хуй`    | `>`       | Move pointer right             |
| `пизда`  | `<`       | Move pointer left              |
| `блядь`  | `+`       | Increment current cell         |
| `ебать`  | `-`       | Decrement current cell         |
| `сука`   | `.`       | Output character               |
| `нахуй`  | `,`       | Input character                |
| `пиздец` | `[`       | Begin loop                     |
| `залупа` | `]`       | End loop                       |

### а тебя это ебать не должно — Steganographic Mode

Code is concealed within the text of a fixed literary work. Information is encoded through three channels:

- **Letter case** — deviation of a letter's case from the original forms a bit (0 or 1)
- **Extra spaces** — spaces absent from the original serve as command separators
- **Extra line breaks** — line breaks absent from the original serve as terminators

Execution is performed by a stack machine with 8 instructions (PUSH, ADD, SUB, DUP, POP, PRINTC, PRINTN, HALT). The literary text wraps cyclically for programs of arbitrary length.

An encoder utility is provided for generating files in this mode:

```bash
python3 polkovnik_encode.py "Hello World" > secret.bydlo
python3 bydlo.py secret.bydlo
```

### тралалейлотралала — Structured Data Format

A JSON-compatible format in which structural characters (`{}`, `[]`, `""`, `:`, `,`) are replaced by obscene lexemes, and string contents are encrypted using the cryptographic alphabet.

## Imperative Mode Syntax

### Variables

```
кароч name это value
```

### Output

```
мать(expression)
мать(expression1, expression2)
```

### String Literals

Strings are encoded inside curly braces using a lookup table mapping lexemes to letters. Each of the 33 lexemes corresponds to one letter of the Russian alphabet:

```
кароч greeting это {жопа срать залупа ёбаный ебать пердеть}
мать(greeting)
```

### Conditionals

```
чё(condition):
    я мать(value)
короче(condition):
    я мать(value)
ничё:
    я мать(value)
```

### Loops

The loop executes as long as the condition remains false. When the condition becomes true, the loop exits:

```
кароч i это 0
а ни че тот факт что(i > 5):
    я кароч i это i + 1
    я мать(i)
```

### Functions

```
пацаны add(a, b):
    я вангую a + b

кароч result это го add(3, 7)
```

### Scoping

Inside blocks (loops, functions, conditionals), each line must begin with a scope modifier:

- `я` — the instruction executes in the local context of the current block
- `ты` — the instruction executes in the global context

```
пацаны example():
    я кароч local_var это 1
    ты кароч global_var это 2
```

### Control Flow

| Instruction    | Description              |
|----------------|--------------------------|
| `шабаш`        | Break out of loop        |
| `дальше`       | Continue to next iteration |
| `вангую X`     | Return value             |
| `нахуй X`      | Delete variable          |
| `без_негатива` | Reduce mrazotstvo level  |
| `братишка ...` | Comment                  |
| `респект`      | Exception handling (try) |

### Logical Operators

| Operator    | Description   |
|-------------|--------------|
| `ваще`      | True         |
| `нифига`    | False        |
| `и_такое`   | Logical AND  |
| `или_такое` | Logical OR   |
| `да_не`     | Logical NOT  |

### Built-in Functions

| Function  | Description                |
|-----------|----------------------------|
| `длина`   | Length of string or list   |
| `тип`     | Type of value              |
| `число`   | Cast to integer            |
| `строка`  | Cast to string             |
| `дробь`   | Cast to float              |
| `говори`  | Read input from keyboard   |

## Mrazotstvo System

The central feature of the language is its behavioral code analysis system. Each lexeme carries a numeric coefficient that is added to an internal "mrazotstvo" (roughly: "scumbaggery") counter during processing.

### Coefficients

| Lexeme          | Coefficient |
|-----------------|------------|
| `мать()`        | +1.5       |
| `нахуй`         | +3.0       |
| `кароч`         | +0.5       |
| `крутись`       | +0.5       |
| `шабаш`         | +0.5       |
| `чё` / `ничё`  | +0.3       |
| `вангую`        | +0.3       |
| `пацаны`        | +0.2       |
| `без_негатива`  | −3.0       |
| `респект`       | −1.5       |
| `братишка`      | −1.0       |

### Thresholds

| Level    | Threshold | Behavior                                               |
|----------|-----------|--------------------------------------------------------|
| Normal   | 0–4       | Standard execution                                     |
| Grumbling| 5–7       | Warnings printed to stderr                             |
| Alert    | 8–9       | Urgent warnings about imminent termination             |
| Refusal  | ≥10       | Emergency termination with exit code 228               |

Five consecutive uses of `мать()` additionally increase the counter by 2.0.

## Examples

### Fibonacci Numbers

```
айди диктуй
данил колбасенко
братишка Fibonacci numbers

без_негатива
кароч а это 1
кароч б это 1
кароч count это 0

а ни че тот факт что(count > 8):
    я кароч в это а + б
    я мать(в)
    я кароч а это б
    я кароч б это в
    я кароч count это count + 1
```

### Hello World (Brainfuck)

```
айди диктуй
лев
блядь блядь блядь блядь блядь блядь блядь блядь блядь блядь пиздец хуй блядь блядь блядь блядь блядь блядь блядь хуй блядь блядь блядь блядь блядь блядь блядь блядь блядь блядь хуй блядь блядь блядь хуй блядь пизда пизда пизда пизда ебать залупа хуй блядь блядь сука хуй блядь сука блядь блядь блядь блядь блядь блядь блядь сука сука блядь блядь блядь сука хуй хуй сука
```

### Steganography

```bash
python3 polkovnik_encode.py "Hello" > hidden.bydlo
cat hidden.bydlo    # looks like song lyrics
python3 bydlo.py hidden.bydlo  # outputs: Hello
```

## Project Structure

```
bydlo/
├── bydlo.py                # interpreter
├── polkovnik_encode.py     # steganographic mode encoder
├── examples/
│   ├── simple.bydlo        # basic example
│   ├── hello.bydlo         # extended example
│   ├── hello_bf.bydlo      # Brainfuck mode
│   ├── challenge_for_gpt.bydlo  # Fibonacci
│   ├── mrazotstvo_test.bydlo    # mrazotstvo system test
│   └── polkovnik_hello.bydlo    # steganography
└── README.md
```

## License

MIT
