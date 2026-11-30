"""Regression: caller-supplied sort names must be canonicalized.

`variables={"n": "Int"}` used to miss `SORT_INT`, so the z3 constant fell back
to an uninterpreted sort and every arithmetic operator raised
``TypeError: unsupported operand type(s) ... 'ExprRef' and 'int'``.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server"))

from rigor.translate import normalize_sort  # noqa: E402
from rigor.verify import find_counterexample, verify_forall, verify_inequality  # noqa: E402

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


print("=== normalize_sort ===")
expect("Int is canonicalized", normalize_sort("Int"), "int")
expect("Z is canonicalized", normalize_sort("Z"), "int")
expect("Real is canonicalized", normalize_sort("Real"), "real")
expect("Boolean is canonicalized", normalize_sort("Boolean"), "bool")
expect("lowercase stays canonical", normalize_sort("int"), "int")

print("=== verifiers accept capitalised sorts ===")
forall_result = verify_forall(
    "forall n in Z: n + 1 = 1 + n", variables={"n": "Int"}
)
expect("verify_forall with Int proves", forall_result["verdict"], "proven")

inequality_result = verify_inequality(
    "n^2", ">", "2", variables={"n": "Int"}
)
expect("verify_inequality with Int refutes", inequality_result["verdict"], "refuted")
expect("verify_inequality witness", inequality_result["counterexample"], {"n": "0"})

counterexample_result = find_counterexample(
    "x*x = 4 and x > 0", variables={"x": "Real"}
)
expect("find_counterexample with Real refutes", counterexample_result["verdict"], "refuted")

print(f"\npassed {PASS}, failed {FAIL}")
sys.exit(1 if FAIL else 0)
