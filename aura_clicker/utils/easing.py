"""Pure easing / interpolation maths. No pygame, no state -- safe to import anywhere."""


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def smoothstep(x):
    """0..1 -> 0..1 with zero slope at both ends (Hermite)."""
    x = clamp(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def lerp(a, b, t):
    return a + (b - a) * t
