"""Tells whether a paint is still the one the last import made, so that an import which changes nothing saves nothing.

Unreal marks a paint as changed as soon as a script touches it, even when every value stays the same, and the import then saves it again with new bytes.
So build_weapons.py asks here first and only touches what really differs. Nothing in here needs Unreal: test_paint_recipe.py runs anywhere.
"""
import hashlib, json

PLAIN = (str, bytes, int, float, bool, type(None))


def fingerprint(*things):
    """One short text for a paint's whole recipe. It changes when the recipe does, and stays the same from one start of the editor to the next.

    A value counts as it is. A function counts with what it does, its usual values, and with every function, class, text and number that it uses by name from its own script, and those with theirs:
    change a number in a helper, and every paint that helper builds gets a new fingerprint. Comments, blank lines and the place of the lines in the file don't count.
    Lists and dictionaries that a function only uses by name don't count either, because they can differ from run to run. Hand them over as a thing of their own if they belong to the recipe."""
    seen = set()

    def value(x):
        if isinstance(x, PLAIN): return repr(x)
        if isinstance(x, (tuple, list)): return [value(v) for v in x]
        if isinstance(x, (set, frozenset)): return sorted(json.dumps(value(v)) for v in x)  # their order differs from run to run
        if isinstance(x, dict): return sorted([json.dumps(value(k)), value(v)] for k, v in x.items())
        if hasattr(x, 'co_code') or hasattr(x, '__code__') or isinstance(x, type): return code(x, {})
        return repr(x)

    def code(x, world):
        if isinstance(x, type): return [type(x).__name__, x.__name__] + [[n, code(v, world)] for n, v in sorted(vars(x).items()) if hasattr(v, '__code__')]
        world = getattr(x, '__globals__', world); c = getattr(x, '__code__', x)
        if c in seen: return c.co_name  # it is in there already
        seen.add(c)
        consts = [code(k, world) if hasattr(k, 'co_code') else value(k) for k in c.co_consts]
        used = [[n, named(world[n], world)] for n in c.co_names if n in world]
        usual = [named(v, world) for v in (getattr(x, '__defaults__', None) or ())] + sorted([k, named(v, world)] for k, v in (getattr(x, '__kwdefaults__', None) or {}).items())
        return [c.co_name, c.co_code.hex(), consts, [u for u in used if u[1] is not None], usual]

    def named(x, world):
        """What a function reaches by name: other functions and classes of the same scripts, and plain values."""
        if isinstance(x, PLAIN): return repr(x)
        if isinstance(x, tuple) and all(isinstance(v, PLAIN) for v in x): return repr(x)
        if hasattr(x, '__code__') and getattr(x, '__globals__', None) is world: return code(x, world)
        if isinstance(x, type) and x.__module__ == world.get('__name__'): return code(x, world)
        return None

    return hashlib.sha1(json.dumps([value(t) for t in things]).encode()).hexdigest()


def near(a, b):
    """Whether two numbers are the same as far as Unreal keeps them. It keeps 32 bits, so 0.92 comes back as 0.9200000166893005."""
    return a is not None and b is not None and abs(float(a) - float(b)) <= 1e-6 * max(1.0, abs(float(a)), abs(float(b)))


def same_numbers(has, want):
    """Whether a paint already has every number that is wanted. has, want: name to number, or name to a row of numbers for a colour. More numbers than wanted are no difference, as before."""
    for name, v in want.items():
        old = has.get(name)
        if isinstance(v, (tuple, list)):
            if old is None or len(old) != len(v) or not all(near(a, b) for a, b in zip(old, v)): return False
        elif not near(old, v): return False
    return True
