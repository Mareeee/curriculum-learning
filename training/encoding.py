from fractions import Fraction

import numpy as np

NUMBER_COUNT = 6
VALUES_PER_NUMBER = 20
INPUT_SIZE = NUMBER_COUNT * VALUES_PER_NUMBER
NUMERATOR_DIGITS = 6
DENOMINATOR_DIGITS = 4
OUTPUT_DIGITS = NUMERATOR_DIGITS + DENOMINATOR_DIGITS


def parse_term(text):
    whole = 0
    numerator = 0
    denominator = 1
    for part in text.split():
        if "/" in part:
            top, bottom = part.split("/")
            numerator = int(top)
            denominator = int(bottom)
        else:
            whole = int(part)
    return [whole, numerator, denominator]


def parse_expression(expression):
    left, right = expression[:-1].split("-")
    return parse_term(left) + parse_term(right)


def encode_expression(expression):
    vector = np.zeros(INPUT_SIZE, dtype=np.float32)
    for position, number in enumerate(parse_expression(expression)):
        start = position * VALUES_PER_NUMBER
        vector[start + number // 10] = 1
        vector[start + 10 + number % 10] = 1
    return vector


def encode_expressions(expressions):
    return np.array([encode_expression(expression) for expression in expressions])


def encode_answer(answer):
    fraction = Fraction(answer)
    text = str(fraction.numerator).zfill(NUMERATOR_DIGITS) + str(fraction.denominator).zfill(DENOMINATOR_DIGITS)
    return [int(char) for char in text]


def encode_answers(answers):
    return np.array([encode_answer(answer) for answer in answers], dtype=np.int64)


def decode_answer(digits):
    text = "".join(str(digit) for digit in digits)
    numerator = int(text[:NUMERATOR_DIGITS])
    denominator = int(text[NUMERATOR_DIGITS:])
    if denominator == 1:
        return str(numerator)
    return f"{numerator}/{denominator}"
