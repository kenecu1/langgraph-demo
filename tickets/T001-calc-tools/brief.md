# Brief: calculator tools

## Goal
Sets up a calculator with plain python, this doesnt use any langraph or model no network

## Inputs
4 functions: add, subtract, multiply, divide. Each takes two parameters, a and b, each int or float.

## Outputs
Returns the output of each arithmetic. Divide by zero raises ZeroDivisionError.

## Examples
1. Ordinary input: 2+2 = 4, 2-2 = 0, 2x2 = 4, 2/2 = 1, regular output test
2. Test that floats work, such as division: test floor division vs regular, 7/2 = 3.5
3. Dividing by zero says can't divide by zero (the message must mention zero, exact wording not required)

## Out of scope
Dont do anything but make a calculator with python

## Touches
- calc_agent/calc_tools.py
