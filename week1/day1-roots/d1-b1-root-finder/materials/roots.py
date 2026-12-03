# D1-B1: bisection and Newton's method for f(x) = 0, with their tests.
# Run it whole (python roots.py), or cell by cell in VS Code: each "# %%"
# line starts a cell, with a "Run Cell" link above it.

# %% The test problem: f(x) = x^2 - 2, whose root is sqrt(2)
import math

import matplotlib.pyplot as plt
import numpy as np


def f(x):
    return x**2 - 2


def df(x):
    return 2 * x


ROOT = math.sqrt(2)  # the exact root, to measure errors against

x = np.linspace(0.0, 2.0, 201)
fig, ax = plt.subplots(figsize=(5, 3))
ax.plot(x, f(x))
ax.axhline(0.0, color="0.6", linewidth=0.8)
ax.set_xlabel("$x$")
ax.set_ylabel("$f(x)$")
print(f"f(1) = {f(1.0)}, f(2) = {f(2.0)}")


# %% Bisection
def bisect(f, a, b, tol):
    """Halve the bracket [a, b] until its midpoint is within tol of a root.

    Returns the midpoints x_0, x_1, ..., x_n; the last is the answer.
    """
    fa = f(a)
    if np.sign(fa) * np.sign(f(b)) > 0:
        raise ValueError("[a, b] is not a bracket: f(a) and f(b) have the same sign")
    midpoints = []
    while True:
        x = (a + b) / 2
        midpoints.append(x)
        # Stop when the error bound is small enough, or when no number lies
        # between a and b (the closest floating point can get).
        if abs(b - a) / 2 <= tol or x in (a, b):
            return midpoints
        fx = f(x)
        if np.sign(fx) == np.sign(fa):  # the sign change is in [x, b]
            a, fa = x, fx
        else:  # the sign change is in [a, x]
            b = x


# %% Tests of bisection: a problem whose answer we know
def test_bisect_finds_sqrt2():
    midpoints = bisect(f, 1.0, 2.0, 1e-10)
    assert abs(midpoints[-1] - ROOT) <= 1e-10


def test_bisect_takes_the_predicted_steps():
    # |x_n - x*| <= (b - a) / 2^(n+1), so n >= log2((b - a) / tol) - 1
    midpoints = bisect(f, 1.0, 2.0, 1e-6)
    assert len(midpoints) - 1 == math.ceil(math.log2(1.0 / 1e-6) - 1)


def test_bisect_rejects_a_non_bracket():
    try:
        bisect(f, 2.0, 3.0, 1e-6)  # f > 0 at both ends
    except ValueError:
        return
    raise AssertionError("bisect accepted [2, 3], where f does not change sign")


# %% Steps against tolerance
print("tolerance  steps  log2((b - a)/tol) - 1")
for tol in [1e-2, 1e-4, 1e-6, 1e-8, 1e-10, 1e-12]:
    steps = len(bisect(f, 1.0, 2.0, tol)) - 1
    print(f"{tol:9.0e}  {steps:5d}  {math.log2(1.0 / tol) - 1:8.2f}")


# %% Newton's method
def newton(f, df, x0, tol, max_steps=50):
    """Newton's method from x0, until a step is no larger than tol.

    Returns the iterates x_0, x_1, ..., x_n; the last is the answer.
    Raises an error if f'(x_n) = 0, or after max_steps steps without converging.
    """
    iterates = [x0]
    for _ in range(max_steps):
        x = iterates[-1]
        slope = df(x)
        if slope == 0:
            raise ZeroDivisionError(f"f'(x) = 0 at x = {x}: the tangent is flat")
        x_next = x - f(x) / slope
        iterates.append(x_next)
        if abs(x_next - x) <= tol:
            return iterates
    raise RuntimeError(f"no convergence after {max_steps} steps")


# %% Tests of Newton's method: success, and two ways to fail
def test_newton_finds_sqrt2():
    iterates = newton(f, df, 1.0, 1e-12)
    assert abs(iterates[-1] - ROOT) <= 1e-12
    assert len(iterates) - 1 <= 6  # a handful of steps, not dozens


def test_newton_stops_at_a_flat_tangent():
    try:
        newton(f, df, 0.0, 1e-12)  # f'(0) = 0
    except ZeroDivisionError:
        return
    raise AssertionError("newton did not report f'(x0) = 0")


def test_newton_gives_up_on_a_cycle():
    # From x0 = 0, the iterates for x^3 - 2x + 2 are 0, 1, 0, 1, ...
    try:
        newton(lambda x: x**3 - 2 * x + 2, lambda x: 3 * x**2 - 2, 0.0, 1e-12)
    except RuntimeError:
        return
    raise AssertionError("newton did not give up on a cycle")


# %% Compare the two methods: error against step
bisection = bisect(f, 1.0, 2.0, 1e-12)
newtons = newton(f, df, 1.0, 1e-12)
for name, xs in [("bisection", bisection), ("Newton", newtons)]:
    error = abs(xs[-1] - ROOT)
    print(f"{name:9}: {len(xs) - 1:2d} steps, x = {xs[-1]:.15f}, error {error:.1e}")

fig, ax = plt.subplots(figsize=(5, 3))
for name, xs, marker in [("bisection", bisection, "."), ("Newton", newtons, "o")]:
    steps = np.arange(len(xs))
    errors = np.abs(np.array(xs) - ROOT)
    shown = errors > 0  # a log scale cannot show an error of exactly 0
    ax.semilogy(steps[shown], errors[shown], marker=marker, label=name)
steps = np.arange(len(bisection))
bound = (2.0 - 1.0) / 2.0 ** (steps + 1)  # (b - a) / 2^(n+1)
ax.semilogy(steps, bound, "--", color="0.5", label="bisection bound")
ax.set_xlabel("step $n$")
ax.set_ylabel(r"error $|x_n - \sqrt{2}|$")
ax.legend()
fig.savefig("convergence.png", dpi=200, bbox_inches="tight")
print("saved convergence.png")

# %% Run every test in this file
tests = [test for name, test in sorted(globals().items()) if name.startswith("test_")]
for test in tests:
    test()
print(f"all {len(tests)} tests pass")
