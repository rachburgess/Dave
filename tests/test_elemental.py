import ast
import importlib
import importlib.util
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from dave.Dave.elemental import (
    MODULE_CACHE_KEY,
    MODULE_DIRECTORY_KEY,
    editor_line_prefix,
    execute_source,
    execute_statements,
    main,
    new_elemental_environment,
    repl,
    run_file,
)


class ElementalFeatureTests(unittest.TestCase):
    def run_program(self, source: str) -> dict[str, object]:
        environment: dict[str, object] = {}
        execute_statements(ast.parse(source).body, environment)
        return environment

    def test_for_loops_and_loop_else(self) -> None:
        environment = self.run_program(
            """\
total = 0
for number in range(5):
    if number == 2:
        continue
    total += number
else:
    completed = true
for number in [1, 2, 3]:
    if number == 2:
        break
else:
    broken_else = true
"""
        )
        self.assertEqual(environment["total"], 8)
        self.assertTrue(environment["completed"])
        self.assertNotIn("broken_else", environment)

    def test_boolean_short_circuiting_and_chained_comparisons(self) -> None:
        environment = self.run_program(
            """\
calls = []
def record(value):
    calls.append(value)
    return value
and_result = 0 and record("and")
or_result = "ready" or record("or")
ascending = 1 < 2 < 3
not_ascending = 1 < 2 > 3
"""
        )
        self.assertEqual(environment["calls"], [])
        self.assertEqual(environment["and_result"], 0)
        self.assertEqual(environment["or_result"], "ready")
        self.assertTrue(environment["ascending"])
        self.assertFalse(environment["not_ascending"])

    def test_while_loop_else_and_try_finally(self) -> None:
        environment = self.run_program(
            """\
number = 0
while number < 3:
    number += 1
else:
    loop_finished = number
events = []
try:
    events.append("try")
except ValueError:
    events.append("except")
else:
    events.append("else")
finally:
    events.append("finally")
"""
        )
        self.assertEqual(environment["loop_finished"], 3)
        self.assertEqual(environment["events"], ["try", "else", "finally"])

    def test_collection_indexing_slicing_and_assignment(self) -> None:
        environment = self.run_program(
            """\
items = [10, 20, 30, 40]
first, second = items[0], items[1]
items[1:3] = [25, 35]
person = {"name": "Ada"}
person["age"] = 36
del items[0]
"""
        )
        self.assertEqual(environment["first"], 10)
        self.assertEqual(environment["second"], 20)
        self.assertEqual(environment["items"], [25, 35, 40])
        self.assertEqual(environment["person"], {"name": "Ada", "age": 36})

    def test_collection_methods_builtins_and_formatted_strings(self) -> None:
        environment = self.run_program(
            """\
names = ["ada", "grace"]
names.append("lin")
names[0] = names[0].title()
person = {"name": names[0]}
message = f"Hello, {person['name']}!"
count = len(names)
total = sum(range(1, 4))
ordered = sorted([3, 1, 2])
squares = [number * number for number in range(5) if number > 1]
lookup = {name: len(name) for name in names}
"""
        )
        self.assertEqual(environment["names"], ["Ada", "grace", "lin"])
        self.assertEqual(environment["message"], "Hello, Ada!")
        self.assertEqual(environment["count"], 3)
        self.assertEqual(environment["total"], 6)
        self.assertEqual(environment["ordered"], [1, 2, 3])
        self.assertEqual(environment["squares"], [4, 9, 16])
        self.assertEqual(environment["lookup"], {"Ada": 3, "grace": 5, "lin": 3})
        self.assertNotIn("number", environment)
        self.assertNotIn("name", environment)

    def test_multiline_strings_quotes_and_newline_escapes(self) -> None:
        source = (
            'message = """The "quoted" word\n'
            "It\'s on another line.\"\"\"\n"
            'escaped_quotes = "She said \\"hello\\"."\n'
            'escaped = "First line\\nSecond line"\n'
            "print(message)\n"
            "print(escaped_quotes)\n"
            "print(escaped)\n"
        )
        output = StringIO()
        with redirect_stdout(output):
            succeeded = execute_source(source, {})
        self.assertTrue(succeeded)
        self.assertEqual(
            output.getvalue(),
            'The "quoted" word\n'
            "It's on another line.\n"
            'She said "hello".\n'
            "First line\n"
            "Second line\n",
        )

    def test_repl_accepts_multiline_strings_and_blank_lines(self) -> None:
        output = StringIO()
        with redirect_stdout(output), patch(
            "builtins.input",
            side_effect=[
                'message = """First line',
                "",
                "quit",
                'Third line"""',
                "print(message)",
                "quit",
            ],
        ):
            repl()
        self.assertEqual(output.getvalue(), "First line\n\nquit\nThird line\n")

    def test_repl_dave_command_opens_legacy_calculator(self) -> None:
        with (
            patch("dave.Dave.elemental.run_legacy_calculator") as calculator,
            patch("builtins.input", side_effect=["dave", "quit"]),
        ):
            repl()
        calculator.assert_called_once_with()

    def test_quantities_convert_and_combine_with_dimensions(self) -> None:
        environment = self.run_program(
            """\
distance = quantity(1500, "m")
kilometers = distance.to("km")
total = quantity(1, "km") + quantity(500, "m")
speed = quantity(100, "m") / quantity(10, "s")
speed_kmh = speed.to("km/h")
area = quantity(3, "m") ** 2
same_distance = quantity(1000, "m") == quantity(1, "km")
total_distance = sum([quantity(1, "km"), quantity(500, "m")])
"""
        )
        self.assertEqual(environment["kilometers"].value, 1.5)
        self.assertEqual(environment["kilometers"].unit, "km")
        self.assertEqual(environment["total"].value, 1.5)
        self.assertEqual(environment["total"].unit, "km")
        self.assertEqual(environment["speed"].value, 10)
        self.assertEqual(environment["speed"].unit, "m/s")
        self.assertEqual(environment["speed_kmh"].value, 36)
        self.assertEqual(environment["area"].value, 9)
        self.assertTrue(environment["same_distance"])
        self.assertEqual(environment["total_distance"].value, 1.5)
        self.assertEqual(environment["total_distance"].unit, "km")
        output = StringIO()
        with redirect_stdout(output):
            execute_source('print(speed)\nprint(speed_kmh)', environment)
        self.assertEqual(output.getvalue(), "10 m/s\n36 km/h\n")

    def test_quantities_reject_incompatible_units_and_unknown_units(self) -> None:
        with self.assertRaisesRegex(TypeError, "Incompatible units"):
            self.run_program('quantity(1, "m") + quantity(1, "s")')
        with self.assertRaisesRegex(ValueError, "incompatible unit"):
            self.run_program('quantity(1, "m").to("kg")')
        with self.assertRaisesRegex(ValueError, "Unknown unit"):
            self.run_program('quantity(1, "furlong")')
        with self.assertRaisesRegex(TypeError, "must be a number"):
            self.run_program('quantity("one", "m")')

    def test_raise_assert_and_exception_handling(self) -> None:
        environment = self.run_program(
            """\
try:
    raise ValueError("invalid input")
except ValueError as error:
    message = str(error)
assert message == "invalid input"
"""
        )
        self.assertEqual(environment["message"], "invalid input")

    def test_custom_exceptions_rethrow_and_exception_chaining(self) -> None:
        environment = self.run_program(
            """\
class DataError(ValueError):
    pass
try:
    try:
        raise DataError("invalid data")
    except ValueError as error:
        caught = isinstance(error, DataError) and str(error) == "invalid data"
        raise
except (TypeError, DataError) as error:
    reraised = isinstance(error, DataError) and isinstance(error, ValueError)
try:
    raise DataError
except DataError as error:
    raised_type = isinstance(error, DataError)
try:
    try:
        raise ValueError("original")
    except ValueError as error:
        raise DataError("wrapped") from error
except DataError as error:
    chained = str(error) + ":" + str(error.__cause__)
try:
    raise DataError("suppressed") from None
except DataError as error:
    suppressed = error.__suppress_context__
"""
        )
        self.assertTrue(environment["caught"])
        self.assertTrue(environment["reraised"])
        self.assertTrue(environment["raised_type"])
        self.assertEqual(environment["chained"], "wrapped:original")
        self.assertTrue(environment["suppressed"])

    def test_match_case_patterns_and_guards(self) -> None:
        environment = self.run_program(
            """\
value = {"kind": "point", "coords": [3, 4], "extra": true}
match value:
    case {"kind": "point", "coords": [x, y], **remaining} if x < y:
        result = (x, y, remaining)
    case _:
        result = "no match"
match [1, 2, 3, 4]:
    case [first, *middle, last]:
        sequence = (first, middle, last)
match 8:
    case 0 | 1 | 2:
        alternative = "small"
    case number if number > 5:
        alternative = "large"
"""
        )
        self.assertEqual(
            environment["result"],
            (3, 4, {"extra": True}),
        )
        self.assertEqual(environment["sequence"], (1, [2, 3], 4))
        self.assertEqual(environment["alternative"], "large")

    def test_match_class_patterns_and_capture_rollback(self) -> None:
        environment = self.run_program(
            """\
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
point = Point(2, 5)
previous = "unchanged"
match point:
    case Point(x, y) if x > y:
        previous = "wrong branch"
    case Point(x, y):
        result = (x, y)
match None:
    case None:
        singleton = "none"
"""
        )
        self.assertEqual(environment["result"], (2, 5))
        self.assertEqual(environment["previous"], "unchanged")
        self.assertEqual(environment["singleton"], "none")

    def test_async_functions_and_await(self) -> None:
        environment = self.run_program(
            """\
import asyncio
async def increment(value):
    await asyncio.sleep(0)
    return value + 1
async def main():
    values = await asyncio.gather(increment(1), increment(4))
    total = 0
    for value in values:
        total += value
    return total + (await increment(2)) * 2
result = asyncio.run(main())
"""
        )
        self.assertEqual(environment["result"], 13)

    def test_async_exception_handling_and_match(self) -> None:
        environment = self.run_program(
            """\
import asyncio
async def fail():
    await asyncio.sleep(0)
    raise ValueError("async failure")
async def main():
    try:
        await fail()
    except ValueError as error:
        match error:
            case ValueError():
                return str(error)
    return "not caught"
result = asyncio.run(main())
"""
        )
        self.assertEqual(environment["result"], "async failure")

    def test_richer_function_parameters_and_unpacking(self) -> None:
        environment = self.run_program(
            """\
def collect(first, /, second=2, *items, label, **options):
    return (first, second, items, label, options)
result = collect(*(1, 3, 4), label="ok", **{"enabled": true})
mapped = list(map(lambda value: value * 2, [1, 2, 3]))
ordered = sorted(["bbb", "a", "cc"], key=lambda value: len(value))
first, *middle, last = [1, 2, 3, 4]
combined = [0, *middle, 5]
combined_mapping = {**{"one": 1}, "two": 2}
binary_number = int("101", 2)
"""
        )
        self.assertEqual(environment["result"], (1, 3, (4,), "ok", {"enabled": True}))
        self.assertEqual(environment["mapped"], [2, 4, 6])
        self.assertEqual(environment["ordered"], ["a", "cc", "bbb"])
        self.assertEqual(environment["combined"], [0, 2, 3, 5])
        self.assertEqual(environment["combined_mapping"], {"one": 1, "two": 2})
        self.assertEqual(environment["binary_number"], 5)

    def test_positional_only_arguments_are_rejected_as_keywords(self) -> None:
        with self.assertRaisesRegex(TypeError, "positional-only"):
            self.run_program(
                """\
def collect(first, /, second=2, **options):
    return (first, second, options)
collect(first=1, second=3)
"""
            )

    def test_global_and_nonlocal_function_scopes(self) -> None:
        environment = self.run_program(
            """\
counter = 0
def increment():
    global counter
    counter += 1
def make_counter():
    value = 0
    def next_value():
        nonlocal value
        value += 1
        return value
    return next_value
increment()
counter_function = make_counter()
first = counter_function()
second = counter_function()
"""
        )
        self.assertEqual(environment["counter"], 1)
        self.assertEqual(environment["first"], 1)
        self.assertEqual(environment["second"], 2)

    def test_classes_methods_and_inheritance(self) -> None:
        environment = self.run_program(
            """\
class Animal:
    kind = "animal"
    def __init__(self, name):
        self.name = name
    def speak(self, suffix="!"):
        return self.name + suffix
class Dog(Animal):
    kind = "dog"
pet = Dog("Rex")
message = pet.speak(suffix=" barks")
kind = pet.kind
valid = isinstance(pet, Animal) and isinstance(pet, Dog)
"""
        )
        self.assertEqual(environment["message"], "Rex barks")
        self.assertEqual(environment["kind"], "dog")
        self.assertTrue(environment["valid"])

    def test_multiple_inheritance_uses_c3_order_and_super(self) -> None:
        environment = self.run_program(
            """\
class Root:
    def describe(self):
        return "root"
class Left(Root):
    def describe(self):
        return "left>" + super().describe()
class Right(Root):
    def describe(self):
        return "right>" + super().describe()
class Leaf(Left, Right):
    def describe(self):
        return "leaf>" + super().describe()
result = Leaf().describe()
valid = isinstance(Leaf(), Root) and issubclass(Leaf, Right)
"""
        )
        self.assertEqual(environment["result"], "leaf>left>right>root")
        self.assertTrue(environment["valid"])

    def test_inconsistent_multiple_inheritance_is_rejected(self) -> None:
        with self.assertRaisesRegex(TypeError, "consistent method resolution order"):
            self.run_program(
                """\
class First:
    pass
class Second:
    pass
class FirstThenSecond(First, Second):
    pass
class SecondThenFirst(Second, First):
    pass
class Conflict(FirstThenSecond, SecondThenFirst):
    pass
"""
            )

    def test_function_class_and_method_decorators(self) -> None:
        environment = self.run_program(
            """\
def identity(value):
    return value
def doubled(function):
    def wrapped(*arguments):
        return function(*arguments) * 2
    return wrapped
@identity
class Number:
    @doubled
    def value(self, number):
        return number + 1
@doubled
def calculate(number):
    return number + 1
result = Number().value(3) + calculate(3)
"""
        )
        self.assertEqual(environment["result"], 16)

    def test_generators_yield_from_and_generator_expressions(self) -> None:
        environment = self.run_program(
            """\
def values(limit):
    for number in range(limit):
        yield number
    yield from [10, 11]
    return "finished"
items = list(values(3))
squares = list(number * number for number in items)
"""
        )
        self.assertEqual(environment["items"], [0, 1, 2, 10, 11])
        self.assertEqual(environment["squares"], [0, 1, 4, 100, 121])

    def test_file_io_and_standard_library_imports(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            data_path = Path(directory) / "data.txt"
            output = StringIO()
            with redirect_stdout(output):
                environment = self.run_program(
                    f"""\
import json
import re
import functools
with open({str(data_path)!r}, "w") as file:
    file.write(json.dumps({{"answer": 42}}))
with open({str(data_path)!r}) as file:
    data = json.loads(file.read())
match = re.search("answer", "the answer")
reduced = functools.reduce(lambda left, right: left + right, [1, 2, 3])
substituted = re.sub("a", lambda match: "b", "aaa")
result = (data["answer"], match.group(0), reduced, substituted)
"""
                )
        self.assertEqual(environment["result"], (42, "answer", 6, "bbb"))

    def test_binary_file_io(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            data_path = Path(directory) / "data.bin"
            output = StringIO()
            with redirect_stdout(output):
                environment = self.run_program(
                    f"""\
with open({str(data_path)!r}, "wb") as file:
    file.write(b"hello")
with open({str(data_path)!r}, "rb") as file:
    content = file.read()
"""
                )
        self.assertEqual(environment["content"], b"hello")

    def test_errors_show_specific_messages_and_source_lines(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            execute_source("value = 1\nresult = 1 / 0", {})
        self.assertIn("line 2", output.getvalue())
        self.assertIn("Cannot divide by zero", output.getvalue())
        self.assertIn("2 | result = 1 / 0", output.getvalue())
        self.assertIn("     | ^", output.getvalue())

        output = StringIO()
        with redirect_stdout(output):
            execute_source("value = (", {})
        self.assertIn("was never closed", output.getvalue())
        self.assertNotIn("Not proper code", output.getvalue())

    def test_unknown_names_suggest_corrections(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            execute_source("pritn('hello')", {})
        self.assertIn("Unknown variable 'pritn'", output.getvalue())
        self.assertIn("Did you mean 'print'?", output.getvalue())

    def test_unknown_attributes_suggest_corrections(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            execute_source("items = []\nitems.appned(1)", {})
        self.assertIn("No accessible attribute named 'appned'", output.getvalue())
        self.assertIn("Did you mean 'append'?", output.getvalue().replace("\n", " "))

    def test_help_is_available_inside_elemental(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            succeeded = execute_source(
                'help("range")\nhelp("json")\nhelp("typo")\n'
                'help("exceptions")\nhelp("asyncio")\nhelp("ValueError")',
                {},
            )
        self.assertTrue(succeeded)
        self.assertIn("range(stop)", output.getvalue())
        self.assertIn("json module exports:", output.getvalue())
        self.assertIn("Try:", output.getvalue())
        self.assertIn("preserves the cause", output.getvalue())
        self.assertIn("asyncio module exports:", output.getvalue())
        self.assertIn("built-in exception type", output.getvalue())

        output = StringIO()
        with redirect_stdout(output):
            succeeded = execute_source('help()\nhelp("async")\nhelp("match")', {})
        self.assertTrue(succeeded)
        self.assertIn("Elemental Help", output.getvalue())
        self.assertIn("asyncio.run(main())", output.getvalue())
        self.assertIn("case patterns", output.getvalue())

        output = StringIO()
        with redirect_stdout(output):
            succeeded = execute_source('help("units")', {})
        self.assertTrue(succeeded)
        self.assertIn("quantity(value, unit)", output.getvalue())

    def test_syntax_errors_include_specific_guidance(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            succeeded = execute_source("if true\n    print('yes')", {})
        self.assertFalse(succeeded)
        self.assertIn("Syntax error", output.getvalue())
        self.assertIn("Add a colon", output.getvalue())

    def test_unsupported_constructs_report_clear_source_errors(self) -> None:
        examples = (
            ("result = (value := 1)", "This expression is not supported yet."),
            ("from .helpers import value", "Relative imports are not supported"),
            (
                "class Example(metaclass=type):\n    pass",
                "Metaclasses are not supported",
            ),
        )
        for source, message in examples:
            with self.subTest(source=source):
                output = StringIO()
                with redirect_stdout(output):
                    succeeded = execute_source(source, {}, filename="example.el")
                rendered = output.getvalue()
                self.assertFalse(succeeded)
                self.assertIn("Runtime error in example.el, line 1", rendered)
                self.assertIn(message, rendered)
                self.assertIn("1 | " + source.splitlines()[0], rendered)

    def test_editor_continuation_prompt_numbers_lines(self) -> None:
        self.assertEqual(editor_line_prefix(80, 1, False), "002 | ")
        self.assertEqual(editor_line_prefix(8, 1, True), "        ")

    def test_unsafe_attribute_access_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.run_program("value = (1).__class__")

    def test_importing_local_elemental_modules(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            module_path = Path(directory) / "helpers.el"
            module_path.write_text(
                "def double(value):\n    return value * 2\n",
                encoding="utf-8",
            )
            environment: dict[str, object] = {
                MODULE_DIRECTORY_KEY: Path(directory),
                MODULE_CACHE_KEY: {},
            }
            execute_source(
                "import helpers as h\n"
                "from helpers import double as twice\n"
                "result = twice(h.double(5))",
                environment,
                raise_errors=True,
            )
        self.assertEqual(environment["result"], 20)

    def test_science_calculator_functions_are_available_lazily(self) -> None:
        environment = new_elemental_environment()
        science_module = environment["science"]
        self.assertIsNone(science_module._exports)
        output = StringIO()
        with redirect_stdout(output), patch(
            "importlib.import_module",
            wraps=importlib.import_module,
        ) as import_module:
            succeeded = execute_source(
                "import science as lab\n"
                "from science import bmi\n"
                "result = lab.bmi(70, 1.75)\n"
                "imported_result = bmi(70, 1.75)\n",
                environment,
                raise_errors=True,
            )
        self.assertTrue(succeeded)
        self.assertEqual(output.getvalue(), "")
        self.assertFalse(
            any(
                call.args and call.args[0] == "mendeleev"
                for call in import_module.call_args_list
            )
        )
        self.assertAlmostEqual(environment["result"], 70 / (1.75 ** 2))
        self.assertAlmostEqual(environment["imported_result"], 70 / (1.75 ** 2))
        self.assertGreaterEqual(len(science_module.exports), 1300)
        self.assertNotIn("main", science_module.exports)
        self.assertIn("astronomy_selftest", science_module.exports)
        self.assertIn("dna_translate", science_module.exports)

    def test_legacy_calculator_ui_is_available_without_startup_install(self) -> None:
        output = StringIO()
        with redirect_stdout(output), patch(
            "builtins.input",
            side_effect=["quit"],
        ):
            result = main(["calculator"])
        self.assertEqual(result, 0)
        self.assertIn("Goodbye", output.getvalue())
        self.assertNotIn("Installing missing packages", output.getvalue())

    def test_legacy_calculator_module_import_has_no_startup_side_effects(self) -> None:
        module_name = "_elemental_import_safety_test"
        module_path = Path(__file__).parents[1] / "dave" / "dave_macos.py"
        spec = importlib.util.spec_from_file_location(module_name, module_path)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        output = StringIO()
        sys.modules[module_name] = module
        try:
            with (
                redirect_stdout(output),
                patch("subprocess.check_call") as install,
                patch("pickle.load") as load_saved_variables,
                patch("readline.read_history_file") as read_history,
            ):
                spec.loader.exec_module(module)
        finally:
            del sys.modules[module_name]

        self.assertEqual(output.getvalue(), "")
        install.assert_not_called()
        load_saved_variables.assert_not_called()
        read_history.assert_not_called()
        self.assertTrue(callable(module.main))

    def test_run_file_resolves_modules_next_to_program(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "helpers.el").write_text(
                "def answer():\n    return 42\n",
                encoding="utf-8",
            )
            program_path = Path(directory) / "main.el"
            program_path.write_text(
                "from helpers import answer\nprint(answer())\n",
                encoding="utf-8",
            )
            output = StringIO()
            with redirect_stdout(output):
                result = run_file(str(program_path))
        self.assertEqual(result, 0)
        self.assertEqual(output.getvalue(), "42\n")

    def test_run_file_returns_nonzero_on_program_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            program_path = Path(directory) / "main.el"
            program_path.write_text("answer = 1 / 0\n", encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                result = run_file(str(program_path))
        self.assertEqual(result, 1)
        self.assertIn("Cannot divide by zero", output.getvalue())

    def test_module_cli_runs_a_program(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            program_path = Path(directory) / "main.el"
            program_path.write_text('print("hello")\n', encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                result = main([str(program_path)])
        self.assertEqual(result, 0)
        self.assertEqual(output.getvalue(), "hello\n")

    def test_module_cli_rejects_multiple_program_arguments(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            result = main(["first.el", "second.el"])
        self.assertEqual(result, 2)
        self.assertIn("Usage: dave [program.el] | dave calculator", output.getvalue())

    def test_imported_module_errors_report_their_own_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            module_path = Path(directory) / "broken.el"
            module_path.write_text("answer = 1 / 0\n", encoding="utf-8")
            program_path = Path(directory) / "main.el"
            program_path.write_text("import broken\n", encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                run_file(str(program_path))
        self.assertIn("broken.el", output.getvalue())
        self.assertIn("line 1", output.getvalue())
        self.assertIn("answer = 1 / 0", output.getvalue())


if __name__ == "__main__":
    unittest.main()
