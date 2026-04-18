# 🪞 mirrorlog — Functions That Narrate Themselves

> *"I was called. Here we go again."*

`mirrorlog` is a Python library that gives your functions a **conscience**. Wrap any callable with `@mirror` and it will narrate its own execution — in first person, with personality.

```python
from mirrorlog import mirror

@mirror
def greet(name):
    return f"Hello, {name}!"

greet("Alice")
```

```
🪞  greet() — Someone needs me.
🧠  Input → 'Alice'
⚡  I returned 'Hello, Alice!' in 4µs
```

---

## ✨ Features

- 🧠 **Self-aware functions** — they observe their own inputs and outputs
- 😴 **Boredom detection** — repeated identical calls are called out
- 💥 **Error narration** — crashes are announced dramatically
- 🏆 **Personal bests** — functions celebrate their fastest runs
- 😟 **Anomaly alerts** — slow runs trigger worry
- 📊 **Runtime reports** — full stats across all mirrored functions
- 🎭 **4 personalities** — `default`, `sarcastic`, `zen`, `robot`
- ⚡ **Zero dependencies** — pure Python stdlib only

---

## 🚀 Install

```bash
pip install mirrorlog
```

Or clone and use directly:
```bash
git clone https://github.com/OrbitScript/mirrorlog
cd mirrorlog
python examples/demo.py
```

---

## 🎭 Personalities

### Default
```python
@mirror
def add(a, b): return a + b
```
```
🪞  add() — Someone needs me.
🧠  Mostly ints today — 2 of them.
🧠  Input → 1, 2
⚡  I returned 3 in 1µs
```

### Sarcastic
```python
@mirror(personality="sarcastic")
def add(a, b): return a + b
```
```
🙄  add() — Oh great, another call.
🤔  Mostly ints today — 2 of them.
🤔  Input → 1, 2
✅  Fine, I returned 3 in 1µs
```

### Zen
```python
@mirror(personality="zen")
def add(a, b): return a + b
```
```
🌸  add() — The call arrives like morning dew.
🍃  Mostly ints today — 2 of them.
🍃  Input → 1, 2
🌊  I offer back 3 in 1µs
```

### Robot
```python
@mirror(personality="robot")
def add(a, b): return a + b
```
```
🤖  add() — EXECUTION INITIATED.
📡  Mostly ints today — 2 of them.
📡  Input → 1, 2
✔️   OUTPUT: 3 in 1µs
```

---

## 🧠 Observations

mirrorlog watches your inputs and speaks up:

```python
@mirror
def process(data):
    return data

process("")           # → "Someone handed me an empty string. Suspicious."
process("SHOUTING")   # → "'SHOUTING' — someone's shouting at me in ALL CAPS."
process(None)         # → "Someone passed me None. I'll be cautious."
process([])           # → "An empty collection. A hollow vessel."
process(float('nan')) # → "NaN. Not a Number. This is a lie disguised as a float."
```

---

## 📊 Reports

```python
import mirrorlog

mirrorlog.report()          # all functions
mirrorlog.report(my_func)   # one function
```

```
  ══════════════════════════════════════
  🪞  MIRRORLOG REPORT
  ══════════════════════════════════════

  greet
    Calls  : 42
    Errors : 1  (2%)
    Avg    : 3µs
    Fastest: 1µs
    Slowest: 18ms
    Top arg: 'Alice' ×31
    Uptime : 0:04:22
```

---

## ⚙️ API

```python
from mirrorlog import mirror, stats, report, reset

# Decorator
@mirror                              # default personality
@mirror(personality="sarcastic")     # choose personality
@mirror(verbose=False)               # silent (tracking only)
@mirror(name="my_custom_name")       # override display name

# Introspection
stats(my_func)      # returns dict of runtime stats
report()            # prints report for all functions
report(my_func)     # prints report for one function
reset()             # clear all stats
reset(my_func)      # clear one function's stats
```

---

## 💡 Why?

- **Debugging** — instantly see what your functions receive and return
- **Observability** — poor man's tracing without any infra
- **Fun** — the sarcastic robot that judges your code choices
- **Teaching** — show students exactly what a function does at runtime

---

## 📄 License

MIT — free to use, modify, and deploy.

---

*Built with pure Python. Zero dependencies. Maximum personality.*
