"""Regression: pi and e are exact constants, never free real variables.

`verify_inequality` used to auto-declare every free symbol as a real, so
`17*pi/9 <= 5.94` became `forall pi in R: ...` and was "refuted" with a rational
model for pi.  A claim about the constant pi must never be refuted that way.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server"))

from rigor.verify import find_counterexample, verify_inequality  # noqa: E402

PASS = 0
FAIL = 0


def expect(label, actual, wanted):
    global PASS, FAIL
    if actual == wanted:
        PASS += 1
        print(f"ok   {label}: {actual}")
    else:
        FAIL += 1
        print(f"FAIL {label}: {actual!r} (wanted {wanted!r})")


print("=== closed claims over pi/e ===")
result = verify_inequality("17*pi/9", "<=", "5.94")
expect("17pi/9 <= 5.94 is proven", result["verdict"], "proven")
expect("decided symbolically, not by z3", "sympy" in result["method"], True)
expect("pi is not listed as a variable", result["domains"], {})

expect("17pi/9 > 5.94 is refuted", verify_inequality("17*pi/9", ">", "5.94")["verdict"], "refuted")
expect("pi > 355/113 is refuted", verify_inequality("pi", ">", "355/113")["verdict"], "refuted")
expect("pi > 333/106 is proven", verify_inequality("pi", ">", "333/106")["verdict"], "proven")
expect("e > 19/7 is proven", verify_inequality("e", ">", "19/7")["verdict"], "proven")
expect("e < 19/7 is refuted", verify_inequality("e", "<", "19/7")["verdict"], "refuted")

print("=== no invented counterexamples ===")
counterexample_result = find_counterexample("17*pi/9 <= 5.94")
expect("no rational 'pi' counterexample", counterexample_result["verdict"], "inconclusive")

print("=== pi with a free variable is refused, not approximated ===")
try:
    mixed = verify_inequality("pi*x", ">", "0", variables={"x": "Real"})
except Exception:  # the core raises TranslateError; the MCP layer turns it into JSON
    mixed = {}
expect("mixed claim is not silently decided",
       not mixed or bool(mixed.get("error")) or mixed.get("verdict") == "inconclusive", True)

print(f"\npassed {PASS}, failed {FAIL}")
sys.exit(1 if FAIL else 0)
