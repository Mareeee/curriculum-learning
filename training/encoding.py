import numpy as np

PAD = "_"
INPUT_CHARS = PAD + " *+-/0123456789="
OUTPUT_CHARS = PAD + "/0123456789"
INPUT_LENGTH = 16
OUTPUT_LENGTH = 7

INPUT_INDEX = {char: number for number, char in enumerate(INPUT_CHARS)}
OUTPUT_INDEX = {char: number for number, char in enumerate(OUTPUT_CHARS)}


def encode_text(text, index, length):
    if len(text) > length:
        raise ValueError(f"text too long: {text!r}")
    ids = [index[char] for char in text]
    ids += [0] * (length - len(ids))
    return ids


def encode_expressions(expressions):
    rows = [encode_text(text, INPUT_INDEX, INPUT_LENGTH) for text in expressions]
    return np.array(rows, dtype=np.int64)


def encode_answers(answers):
    rows = [encode_text(text, OUTPUT_INDEX, OUTPUT_LENGTH) for text in answers]
    return np.array(rows, dtype=np.int64)


def decode_answer(ids):
    chars = []
    for number in ids:
        if number == 0:
            break
        chars.append(OUTPUT_CHARS[number])
    return "".join(chars)
