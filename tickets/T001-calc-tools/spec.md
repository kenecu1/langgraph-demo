# Spec: calc_tools.py

## Goal
Sets up a calculator with plain python, this doesnt use any langraph or model no network

## Signatures
File: `calc_agent/calc_tools.py` (new)

```python
def add(a: int | float, b: int | float) -> int | float: ...
def subtract(a: int | float, b: int | float) -> int | float: ...
def multiply(a: int | float, b: int | float) -> int | float: ...
def divide(a: int | float, b: int | float) -> float: ...
```

## Inputs and outputs
- `a`, `b`: `int` or `float`.
- `add` returns `a + b`, `subtract` returns `a - b`, `multiply` returns `a * b`.
- `divide` returns true division `a / b`, never floor division `a // b`.
- `divide` with `b == 0` raises `ZeroDivisionError`. The message contains "zero" (any case).

## Examples
1. Ordinary input: 2+2 = 4, 2-2 = 0, 2x2 = 4, 2/2 = 1, regular output test
2. Test that floats work, such as division: test floor division vs regular, 7/2 = 3.5
3. Dividing by zero says can't divide by zero (the message must mention zero, exact wording not required)

## Edge cases
- `divide(a, 0)` raises `ZeroDivisionError` naming zero.
- `divide(7, 2)` is `3.5`, not `3`.

## Out of scope
Dont do anything but make a calculator with python

## Proposed (not covered by tests)
- `divide(1, 0.0)`: Python already raises `ZeroDivisionError` for a float zero too.
- Python's own `1 / 0` message is "division by zero", which already mentions zero, so a plain `return a / b` passes example 3.
- No type checks: strings or `None` behave however Python does. Out of scope by the brief.
