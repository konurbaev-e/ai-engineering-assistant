from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "week-01" / "paired_context_input_experiment.py"
SPEC = spec_from_file_location("paired_context_input_experiment", SCRIPT)
MODULE = module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def test_calculate_cost_uses_per_million_rates():
    assert MODULE.calculate_cost(1_000_000, 1_000_000, 0.10, 0.50) == 0.60


def test_quality_checks_accept_expected_kotlin_function():
    answer = """```kotlin
fun greet(name: String) {
    println(name)
}
```"""
    assert MODULE.quality_checks(answer) == (True, True, True)


def test_quality_checks_reject_missing_parameter_print():
    answer = """```kotlin
fun greet() {
    println("Hello")
}
```"""
    assert MODULE.quality_checks(answer) == (True, False, False)


def test_quality_checks_require_code_fence():
    answer = "fun greet(name: String) { println(name) }"
    assert MODULE.quality_checks(answer) == (False, True, True)
