"""
mirrorlog examples — see functions come alive.
Run: python examples/demo.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import mirrorlog
from mirrorlog import mirror


# ─── Example 1: Default personality ───────────────────
print("\n" + "═"*55)
print("  Example 1: Default personality")
print("═"*55)

@mirror
def greet(name: str) -> str:
    return f"Hello, {name}!"

greet("Alice")
greet("Alice")   # triggers boredom
greet("Bob")


# ─── Example 2: Sarcastic personality ─────────────────
print("═"*55)
print("  Example 2: Sarcastic personality")
print("═"*55)

@mirror(personality="sarcastic")
def add(a: int, b: int) -> int:
    return a + b

add(1, 2)
add(0, 0)
add(1000000, -1)


# ─── Example 3: Zen personality ───────────────────────
print("═"*55)
print("  Example 3: Zen personality")
print("═"*55)

@mirror(personality="zen")
def meditate(thought: str) -> str:
    import time
    time.sleep(0.001)
    return thought[::-1]

meditate("peace")
meditate("")
meditate("A" * 600)


# ─── Example 4: Robot personality ─────────────────────
print("═"*55)
print("  Example 4: Robot personality")
print("═"*55)

@mirror(personality="robot")
def compute(data: list) -> dict:
    return {"sum": sum(data), "count": len(data)}

compute([1, 2, 3])
compute([])
compute(list(range(2000)))


# ─── Example 5: Error handling ────────────────────────
print("═"*55)
print("  Example 5: Error handling")
print("═"*55)

@mirror
def divide(a, b):
    return a / b

divide(10, 2)
try:
    divide(5, 0)
except ZeroDivisionError:
    pass
divide(9, 3)


# ─── Example 6: Stats report ──────────────────────────
print("═"*55)
print("  Example 6: Full report")
print("═"*55)

mirrorlog.report()
