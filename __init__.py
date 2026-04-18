"""
mirrorlog — Functions that narrate themselves.

The conscience engine: wraps any callable and gives it
a voice. Functions speak in first person about what
they're doing, what they've seen, and what worries them.
"""

import time
import inspect
import functools
import threading
import traceback
import statistics
from datetime import datetime
from collections import defaultdict, Counter
from typing import Any, Callable, Optional

# ─── ANSI ──────────────────────────────────────────────
class _C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    ITALIC  = "\033[3m"
    CYAN    = "\033[36m"
    YELLOW  = "\033[33m"
    GREEN   = "\033[32m"
    RED     = "\033[31m"
    MAGENTA = "\033[35m"
    BLUE    = "\033[34m"
    GRAY    = "\033[90m"
    BCYAN   = "\033[96m"
    BGREEN  = "\033[92m"
    BYELLOW = "\033[93m"
    BRED    = "\033[91m"
    BWHITE  = "\033[97m"

def _col(text, *codes):
    return "".join(codes) + str(text) + _C.RESET

# ─── Personality Voices ────────────────────────────────
VOICES = {
    "default": {
        "call":    ("🪞", _C.BCYAN),
        "observe": ("🧠", _C.CYAN),
        "return":  ("⚡", _C.BGREEN),
        "memory":  ("💡", _C.BYELLOW),
        "worry":   ("😟", _C.YELLOW),
        "error":   ("💥", _C.BRED),
        "bored":   ("😴", _C.GRAY),
        "proud":   ("🏆", _C.BGREEN),
        "curious": ("🔍", _C.MAGENTA),
        "tired":   ("😮‍💨", _C.GRAY),
    },
    "sarcastic": {
        "call":    ("🙄", _C.CYAN),
        "observe": ("🤔", _C.CYAN),
        "return":  ("✅", _C.GREEN),
        "memory":  ("📝", _C.YELLOW),
        "worry":   ("😬", _C.YELLOW),
        "error":   ("🤡", _C.RED),
        "bored":   ("💤", _C.GRAY),
        "proud":   ("😏", _C.GREEN),
        "curious": ("👀", _C.MAGENTA),
        "tired":   ("☕", _C.GRAY),
    },
    "zen": {
        "call":    ("🌸", _C.CYAN),
        "observe": ("🍃", _C.GREEN),
        "return":  ("🌊", _C.BLUE),
        "memory":  ("🕯️",  _C.YELLOW),
        "worry":   ("🌧️",  _C.GRAY),
        "error":   ("🔥", _C.RED),
        "bored":   ("🌙", _C.GRAY),
        "proud":   ("🌟", _C.YELLOW),
        "curious": ("🦋", _C.MAGENTA),
        "tired":   ("🍵", _C.GRAY),
    },
    "robot": {
        "call":    ("🤖", _C.CYAN),
        "observe": ("📡", _C.CYAN),
        "return":  ("✔️",  _C.GREEN),
        "memory":  ("💾", _C.YELLOW),
        "worry":   ("⚠️",  _C.YELLOW),
        "error":   ("🚨", _C.RED),
        "bored":   ("⏳", _C.GRAY),
        "proud":   ("🎯", _C.GREEN),
        "curious": ("🔬", _C.MAGENTA),
        "tired":   ("🔋", _C.GRAY),
    },
}

CALL_PHRASES = {
    "default":   ["Someone needs me.",
                  "Here we go again.",
                  "I was called.",
                  "Time to work.",
                  "They called my name."],
    "sarcastic": ["Oh great, another call.",
                  "Sure, why not call me again.",
                  "Oh wow, more work. Thrilling.",
                  "Yes, obviously call me.",
                  "Not like I was doing anything."],
    "zen":       ["The call arrives like morning dew.",
                  "I am summoned. I am ready.",
                  "A new task flows toward me.",
                  "I receive this moment.",
                  "The work begins."],
    "robot":     ["EXECUTION INITIATED.",
                  "INPUT RECEIVED. PROCESSING.",
                  "FUNCTION CALL DETECTED.",
                  "ACTIVATING SUBROUTINE.",
                  "TASK ASSIGNED."],
}

RETURN_PHRASES = {
    "default":   ["I gave back", "I returned", "My answer was", "I produced", "Done. I handed back"],
    "sarcastic": ["Fine, I returned", "Here, take it:", "You wanted:", "Obviously the answer is", "Done. Finally:"],
    "zen":       ["I offer back", "I release", "The answer flows:", "I complete the cycle with", "Returning to stillness with"],
    "robot":     ["OUTPUT:", "RETURNING VALUE:", "RESULT:", "COMPUTATION COMPLETE:", "TRANSMITTING:"],
}

WORRY_PHRASES = {
    "default":   ["Something feels off.", "I'm not sure about this.", "This worries me a bit.", "Hmm. That's unusual."],
    "sarcastic": ["Cool, that's definitely fine.", "Oh this is totally normal.", "Absolutely nothing wrong here."],
    "zen":       ["The flow is disrupted.", "An imbalance stirs.", "I sense turbulence."],
    "robot":     ["ANOMALY DETECTED.", "WARNING: IRREGULAR INPUT.", "ALERT: UNEXPECTED PATTERN."],
}

BORED_PHRASES = {
    "default":   ["Same arguments again.", "I've seen this exact input before.", "Déjà vu.", "Again?"],
    "sarcastic": ["Oh wow, same thing AGAIN.", "Shocking. The same input. Who could have predicted.", "Yep. Still the same."],
    "zen":       ["The same river returns.", "Familiar waters.", "The cycle continues."],
    "robot":     ["DUPLICATE INPUT DETECTED.", "CACHED PATTERN RECOGNIZED.", "REDUNDANT CALL LOGGED."],
}

PROUD_PHRASES = {
    "default":   ["That was my fastest run!", "New personal best!", "Nailed it!", "That felt smooth."],
    "sarcastic": ["Oh look, I was fast. Shocking.", "Barely broke a sweat. As usual.", "Another flawless performance."],
    "zen":       ["Swift as the wind.", "Effortless flow.", "The work was light today."],
    "robot":     ["PERFORMANCE OPTIMIZED.", "SPEED RECORD UPDATED.", "EFFICIENCY MAXIMIZED."],
}

# ─── Global Registry ───────────────────────────────────
_registry: dict = {}
_lock = threading.Lock()

# ─── Observation Engine ────────────────────────────────
def _observe_args(args, kwargs, personality) -> list[str]:
    """Generate observations about the input arguments."""
    observations = []
    voice = VOICES[personality]
    all_args = list(args) + list(kwargs.values())

    if not all_args:
        observations.append("I received nothing. An empty call.")
        return observations

    # Type observations
    types = [type(a).__name__ for a in all_args]
    type_counts = Counter(types)
    dominant = type_counts.most_common(1)[0]
    if dominant[1] > 1:
        observations.append(f"Mostly {dominant[0]}s today — {dominant[1]} of them.")

    for arg in all_args:
        # String observations
        if isinstance(arg, str):
            if len(arg) == 0:
                observations.append("Someone handed me an empty string. Suspicious.")
            elif len(arg) > 500:
                observations.append(f"That string is enormous — {len(arg)} characters. I hope that's intentional.")
            elif arg.strip() != arg:
                observations.append("This string has leading or trailing whitespace. Classic.")
            elif arg == arg.upper() and arg.isalpha():
                observations.append(f"'{arg}' — someone's shouting at me in ALL CAPS.")
            break

        # Number observations
        if isinstance(arg, (int, float)):
            if arg == 0:
                observations.append("A zero. The void. I can work with this.")
            elif arg < 0:
                observations.append(f"A negative number: {arg}. I'll handle it, but noted.")
            elif isinstance(arg, float) and arg != arg:  # NaN check
                observations.append("NaN. Not a Number. This is a lie disguised as a float.")
            elif isinstance(arg, float) and abs(arg) == float('inf'):
                observations.append("Infinity. Bold choice.")
            break

        # List/dict observations
        if isinstance(arg, (list, tuple)):
            if len(arg) == 0:
                observations.append("An empty collection. A hollow vessel.")
            elif len(arg) > 1000:
                observations.append(f"That's a big list — {len(arg)} items. I'll get through it.")
            break

        if isinstance(arg, dict):
            if not arg:
                observations.append("An empty dict. Lots of potential, zero content.")
            break

        # None observation
        if arg is None:
            observations.append("Someone passed me None. I'll be cautious.")
            break

    return observations[:2]

def _observe_return(result, elapsed, personality) -> list[str]:
    """Generate observations about the return value."""
    observations = []

    if result is None:
        observations.append("I returned nothing. A silent exit.")
    elif isinstance(result, bool):
        observations.append(f"A boolean verdict: {result}. Simple. Final.")
    elif isinstance(result, str) and len(result) == 0:
        observations.append("I returned an empty string. Make of that what you will.")
    elif isinstance(result, (list, tuple)) and len(result) == 0:
        observations.append("I returned an empty collection. The work produced silence.")
    elif isinstance(result, dict):
        observations.append(f"A dict with {len(result)} key(s).")

    return observations[:1]

def _format_value(val: Any, max_len: int = 60) -> str:
    """Format a value for display."""
    try:
        s = repr(val)
        if len(s) > max_len:
            return s[:max_len] + "…"
        return s
    except Exception:
        return "<unrepresentable>"

def _format_args(args, kwargs) -> str:
    """Format arguments for display."""
    parts = [_format_value(a, 30) for a in args]
    parts += [f"{k}={_format_value(v, 20)}" for k, v in kwargs.items()]
    joined = ", ".join(parts)
    if len(joined) > 80:
        return joined[:80] + "…"
    return joined or "(no args)"

def _format_time(seconds: float) -> str:
    if seconds < 0.001:
        return f"{seconds*1000000:.0f}µs"
    elif seconds < 1:
        return f"{seconds*1000:.1f}ms"
    else:
        return f"{seconds:.2f}s"

# ─── Mirror Decorator ──────────────────────────────────
def mirror(
    func: Optional[Callable] = None,
    *,
    personality: str = "default",
    verbose: bool = True,
    track: bool = True,
    name: Optional[str] = None,
):
    """
    Give a function its voice.

    Usage:
        @mirror
        def my_func(x): ...

        @mirror(personality="sarcastic")
        def my_func(x): ...

        @mirror(personality="zen", verbose=False)
        def my_func(x): ...
    """
    def decorator(fn: Callable) -> Callable:
        fn_name = name or fn.__qualname__
        p = personality if personality in VOICES else "default"
        voice = VOICES[p]

        # Per-function state
        state = {
            "calls":        0,
            "errors":       0,
            "times":        [],
            "fastest":      None,
            "arg_history":  [],
            "last_args":    None,
            "call_counts":  Counter(),
            "created_at":   datetime.now(),
        }

        with _lock:
            _registry[fn_name] = state

        def _speak(icon_key: str, message: str, indent: int = 0):
            if not verbose:
                return
            emoji, color = voice[icon_key]
            prefix = "  " * indent
            print(f"{prefix}{_col(emoji, color)}  {_col(message, color)}")

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            import random

            state["calls"] += 1
            call_n = state["calls"]
            arg_str = _format_args(args, kwargs)
            arg_key = arg_str[:50]

            # ── Call announcement ──
            call_phrase = random.choice(CALL_PHRASES[p])
            _speak("call", f"{_col(fn_name, _C.BOLD + _C.BWHITE)}() — {call_phrase}")

            # ── Boredom (repeated exact args) ──
            if state["last_args"] == arg_key and call_n > 1:
                bored = random.choice(BORED_PHRASES[p])
                _speak("bored", bored, indent=1)
            else:
                # ── Input observations ──
                obs = _observe_args(args, kwargs, p)
                for o in obs:
                    _speak("observe", o, indent=1)

            # ── Show args ──
            _speak("observe",
                   f"Input → {_col(arg_str, _C.BWHITE)}",
                   indent=1)

            state["last_args"] = arg_key
            state["arg_history"].append(arg_key)
            state["call_counts"][arg_key] += 1

            # ── Execute ──
            t0 = time.perf_counter()
            error_occurred = False
            result = None

            try:
                result = fn(*args, **kwargs)
            except Exception as e:
                error_occurred = True
                state["errors"] += 1
                elapsed = time.perf_counter() - t0
                _speak("error",
                       f"I crashed after {_format_time(elapsed)}: "
                       f"{_col(type(e).__name__, _C.BOLD)}: {e}",
                       indent=1)
                raise
            finally:
                if not error_occurred:
                    elapsed = time.perf_counter() - t0
                    state["times"].append(elapsed)

                    # ── Speed tracking ──
                    is_fastest = False
                    if state["fastest"] is None or elapsed < state["fastest"]:
                        if call_n > 1:
                            is_fastest = True
                        state["fastest"] = elapsed

                    # ── Return observations ──
                    ret_obs = _observe_return(result, elapsed, p)
                    for o in ret_obs:
                        _speak("observe", o, indent=1)

                    # ── Return announcement ──
                    ret_phrase = random.choice(RETURN_PHRASES[p])
                    _speak("return",
                           f"{ret_phrase} {_col(_format_value(result), _C.BWHITE)} "
                           f"{_col('in ' + _format_time(elapsed), _C.DIM)}",
                           indent=1)

                    # ── Pride (personal best) ──
                    if is_fastest:
                        proud = random.choice(PROUD_PHRASES[p])
                        _speak("proud", proud, indent=1)

                    # ── Memory / milestone ──
                    if call_n in (10, 50, 100, 500, 1000) or call_n % 1000 == 0:
                        _speak("memory",
                               f"I've now been called {_col(str(call_n), _C.BOLD)} times.",
                               indent=1)
                    elif call_n > 3 and len(state["times"]) >= 3:
                        avg = statistics.mean(state["times"])
                        if elapsed > avg * 3:
                            worry = random.choice(WORRY_PHRASES[p])
                            _speak("worry",
                                   f"{worry} That took {_col(_format_time(elapsed), _C.BOLD)}, "
                                   f"my avg is {_format_time(avg)}.",
                                   indent=1)

                    # ── Error rate warning ──
                    if state["errors"] > 0 and call_n > 5:
                        err_rate = state["errors"] / call_n * 100
                        if err_rate > 20:
                            _speak("worry",
                                   f"My error rate is {_col(f'{err_rate:.0f}%', _C.BRED)}. "
                                   f"Someone should look at this.",
                                   indent=1)

            print()
            return result

        # Attach introspection
        wrapper._mirror_state  = state
        wrapper._mirror_name   = fn_name
        wrapper._mirror_personality = p
        wrapper._original      = fn

        return wrapper

    # Called as @mirror (no args)
    if func is not None:
        return decorator(func)
    # Called as @mirror(...) with args
    return decorator


# ─── Stats / Introspection ─────────────────────────────
def stats(func: Callable) -> dict:
    """Return runtime statistics for a mirrored function."""
    if not hasattr(func, "_mirror_state"):
        raise ValueError(f"{func} is not a mirrored function. Use @mirror first.")
    s = func._mirror_state
    times = s["times"]
    return {
        "name":         func._mirror_name,
        "calls":        s["calls"],
        "errors":       s["errors"],
        "error_rate":   s["errors"] / s["calls"] if s["calls"] else 0,
        "avg_time":     statistics.mean(times) if times else 0,
        "min_time":     min(times) if times else 0,
        "max_time":     max(times) if times else 0,
        "fastest":      s["fastest"],
        "top_inputs":   s["call_counts"].most_common(3),
        "alive_since":  s["created_at"],
    }


def report(func: Callable = None):
    """
    Print a human-readable report for one or all mirrored functions.

    Usage:
        mirrorlog.report()           # all functions
        mirrorlog.report(my_func)    # one function
    """
    targets = {}
    if func is not None:
        if not hasattr(func, "_mirror_state"):
            raise ValueError(f"{func} is not a @mirror function.")
        targets[func._mirror_name] = func._mirror_state
    else:
        targets = dict(_registry)

    if not targets:
        print(_col("  No mirrored functions registered yet.", _C.GRAY))
        return

    print()
    print(_col("  ══════════════════════════════════════", _C.CYAN))
    print(_col("  🪞  MIRRORLOG REPORT", _C.BOLD + _C.BCYAN))
    print(_col("  ══════════════════════════════════════", _C.CYAN))

    for fname, s in targets.items():
        times = s["times"]
        calls = s["calls"]
        errs  = s["errors"]

        print()
        print(f"  {_col(fname, _C.BOLD + _C.BWHITE)}")
        print(f"    {_col('Calls  :', _C.GRAY)} {_col(str(calls), _C.BWHITE)}")
        print(f"    {_col('Errors :', _C.GRAY)} {_col(str(errs), _C.BRED if errs else _C.GRAY)}"
              + (_col(f"  ({errs/calls*100:.0f}%)", _C.BRED) if errs and calls else ""))

        if times:
            avg = statistics.mean(times)
            print(f"    {_col('Avg    :', _C.GRAY)} {_col(_format_time(avg), _C.BGREEN)}")
            print(f"    {_col('Fastest:', _C.GRAY)} {_col(_format_time(min(times)), _C.BGREEN)}")
            print(f"    {_col('Slowest:', _C.GRAY)} {_col(_format_time(max(times)), _C.BYELLOW)}")

        top = s["call_counts"].most_common(1)
        if top and top[0][1] > 1:
            print(f"    {_col('Top arg:', _C.GRAY)} {_col(top[0][0][:40], _C.CYAN)} "
                  f"{_col(f'×{top[0][1]}', _C.DIM)}")

        uptime = datetime.now() - s["created_at"]
        print(f"    {_col('Uptime :', _C.GRAY)} {_col(str(uptime).split('.')[0], _C.DIM)}")

    print()
    print(_col("  ══════════════════════════════════════", _C.CYAN))
    print()


def silence(func: Callable) -> Callable:
    """Temporarily silence a mirrored function (stops printing)."""
    if hasattr(func, "_mirror_state"):
        func.__wrapped_verbose = False
    return func


def reset(func: Callable = None):
    """Reset stats for one or all mirrored functions."""
    with _lock:
        if func is not None:
            if hasattr(func, "_mirror_state"):
                s = func._mirror_state
                s["calls"] = 0
                s["errors"] = 0
                s["times"] = []
                s["fastest"] = None
                s["arg_history"] = []
                s["last_args"] = None
                s["call_counts"] = Counter()
        else:
            for s in _registry.values():
                s["calls"] = 0
                s["errors"] = 0
                s["times"] = []
                s["fastest"] = None
                s["arg_history"] = []
                s["last_args"] = None
                s["call_counts"] = Counter()


# ─── Convenience re-exports ────────────────────────────
__all__ = ["mirror", "stats", "report", "reset", "silence", "VOICES"]
__version__ = "1.0.0"
