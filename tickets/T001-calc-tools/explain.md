# T001-calc-tools explain

Tier: B (bot built from tests I approved, interface level card)

## calc_agent/calc_tools.py
- Computes addition, subtraction, multiplication, and division, outputs answer when each is called
- raises zerodivisionerror if divide zero

## Interface
- add(a: int | float, b: int | float) -> int | float
- subtract(a: int | float, b: int | float) -> int | float
- multiply(a: int | float, b: int | float) -> int | float
- divide(a: int | float, b: int | float) -> float

## Compared with the bot's summary
- Missed: I missed that error comes from python itself
