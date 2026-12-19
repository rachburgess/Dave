from __future__ import annotations

import ast
import asyncio
import builtins
import contextlib
import copy
import datetime
import difflib
import functools
import importlib.util
import inspect
import itertools
import json
import math
import operator
import random
import re
import statistics
import sys
import tokenize
from collections.abc import Callable, Iterator
from io import IOBase, StringIO
from pathlib import Path

from prompt_toolkit import PromptSession
from prompt_toolkit.document import Document
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.lexers import PygmentsLexer
from prompt_toolkit.styles import Style
from pygments.lexers.python import PythonLexer as PygmentsPythonLexer
from rich import print as rich_print
from rich.markup import escape

BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.BitAnd: operator.and_,
    ast.BitOr: operator.or_,
    ast.BitXor: operator.xor,
    ast.LShift: operator.lshift,
    ast.RShift: operator.rshift,
}
UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
    ast.Not: operator.not_,
    ast.Invert: operator.invert,
}
COMPARISON_OPERATORS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Is: operator.is_,
    ast.IsNot: operator.is_not,
    ast.In: lambda left, right: left in right,
    ast.NotIn: lambda left, right: left not in right,
}
MATH_FUNCTIONS = {
    "acos": math.acos,
    "asin": math.asin,
    "atan": math.atan,
    "atan2": math.atan2,
    "ceil": math.ceil,
    "cos": math.cos,
    "degrees": math.degrees,
    "exp": math.exp,
    "fabs": math.fabs,
    "factorial": math.factorial,
    "floor": math.floor,
    "gcd": math.gcd,
    "hypot": math.hypot,
    "lcm": math.lcm,
    "log": math.log,
    "log10": math.log10,
    "log2": math.log2,
    "pow": math.pow,
    "radians": math.radians,
    "sin": math.sin,
    "sqrt": math.sqrt,
    "tan": math.tan,
}
MATH_CONSTANTS = {"e": math.e, "pi": math.pi, "tau": math.tau}
UNIT_DIMENSIONS = {
    "length": (1, 0, 0, 0, 0, 0, 0),
    "mass": (0, 1, 0, 0, 0, 0, 0),
    "time": (0, 0, 1, 0, 0, 0, 0),
}
ELEMENTAL_UNITS = {
    "m": ("m", UNIT_DIMENSIONS["length"], 1.0),
    "km": ("km", UNIT_DIMENSIONS["length"], 1000.0),
    "cm": ("cm", UNIT_DIMENSIONS["length"], 0.01),
    "mm": ("mm", UNIT_DIMENSIONS["length"], 0.001),
    "s": ("s", UNIT_DIMENSIONS["time"], 1.0),
    "ms": ("ms", UNIT_DIMENSIONS["time"], 0.001),
    "min": ("min", UNIT_DIMENSIONS["time"], 60.0),
    "h": ("h", UNIT_DIMENSIONS["time"], 3600.0),
    "kg": ("kg", UNIT_DIMENSIONS["mass"], 1.0),
    "g": ("g", UNIT_DIMENSIONS["mass"], 0.001),
    "mg": ("mg", UNIT_DIMENSIONS["mass"], 0.000001),
    "Hz": ("Hz", (0, 0, -1, 0, 0, 0, 0), 1.0),
    "N": ("N", (1, 1, -2, 0, 0, 0, 0), 1.0),
    "Pa": ("Pa", (-1, 1, -2, 0, 0, 0, 0), 1.0),
    "J": ("J", (2, 1, -2, 0, 0, 0, 0), 1.0),
    "W": ("W", (2, 1, -3, 0, 0, 0, 0), 1.0),
    "L": ("L", (3, 0, 0, 0, 0, 0, 0), 0.001),
    "mL": ("mL", (3, 0, 0, 0, 0, 0, 0), 0.000001),
    "m/s": ("m/s", (1, 0, -1, 0, 0, 0, 0), 1.0),
    "km/h": ("km/h", (1, 0, -1, 0, 0, 0, 0), 1000.0 / 3600.0),
    "m/s^2": ("m/s^2", (1, 0, -2, 0, 0, 0, 0), 1.0),
    "kg/m^3": ("kg/m^3", (-3, 1, 0, 0, 0, 0, 0), 1.0),
}
ELEMENTAL_UNITS.update({
    "meter": ELEMENTAL_UNITS["m"],
    "meters": ELEMENTAL_UNITS["m"],
    "kilometer": ELEMENTAL_UNITS["km"],
    "kilometers": ELEMENTAL_UNITS["km"],
    "centimeter": ELEMENTAL_UNITS["cm"],
    "centimeters": ELEMENTAL_UNITS["cm"],
    "millimeter": ELEMENTAL_UNITS["mm"],
    "millimeters": ELEMENTAL_UNITS["mm"],
    "second": ELEMENTAL_UNITS["s"],
    "seconds": ELEMENTAL_UNITS["s"],
    "minute": ELEMENTAL_UNITS["min"],
    "minutes": ELEMENTAL_UNITS["min"],
    "hour": ELEMENTAL_UNITS["h"],
    "hours": ELEMENTAL_UNITS["h"],
    "gram": ELEMENTAL_UNITS["g"],
    "grams": ELEMENTAL_UNITS["g"],
    "liter": ELEMENTAL_UNITS["L"],
    "liters": ELEMENTAL_UNITS["L"],
    "litre": ELEMENTAL_UNITS["L"],
    "litres": ELEMENTAL_UNITS["L"],
})
ELEMENTAL_EXCEPTIONS = {
    "BaseException": BaseException,
    "Error": Exception,
    "Exception": Exception,
    "ArithmeticError": ArithmeticError,
    "AssertionError": AssertionError,
    "AttributeError": AttributeError,
    "EOFError": EOFError,
    "FileNotFoundError": FileNotFoundError,
    "ImportError": ImportError,
    "IndexError": IndexError,
    "KeyError": KeyError,
    "LookupError": LookupError,
    "ModuleNotFoundError": ModuleNotFoundError,
    "NameError": NameError,
    "NotImplementedError": NotImplementedError,
    "OverflowError": OverflowError,
    "OSError": OSError,
    "PermissionError": PermissionError,
    "RuntimeError": RuntimeError,
    "StopIteration": StopIteration,
    "TypeError": TypeError,
    "ValueError": ValueError,
    "ZeroDivisionError": ZeroDivisionError,
}
EDITOR_PAGE_SIZE = 12

ELEMENTAL_INPUT_STYLE = Style.from_dict(
    {
        "pygments.keyword": "bold ansicyan",
        "pygments.name": "ansiwhite",
        "pygments.name.function": "bold ansiblue",
        "pygments.name.class": "bold ansimagenta",
        "pygments.string": "bold ansigreen",
        "pygments.number": "bold ansiyellow",
        "pygments.operator": "bold ansiwhite",
        "pygments.comment": "italic ansibrightblack",
        "pygments.literal": "bold ansicyan",
        "pygments.error": "bold ansired",
    }
)


def elemental_source_path(filename: str) -> Path:
    path = Path(filename).expanduser()
    if path.suffix and path.suffix.lower() != ".el":
        raise ValueError("Elemental source files must use the .el extension")
    return path if path.suffix else path.with_suffix(".el")


class ElementalReturn(BaseException):
    def __init__(self, value: object):
        self.value = value


class ElementalBreak(BaseException):
    pass


class ElementalContinue(BaseException):
    pass


def is_elemental_control(error: BaseException) -> bool:
    return isinstance(error, (ElementalReturn, ElementalBreak, ElementalContinue))


class ElementalExceptionType:
    def __init__(
        self,
        name: str,
        base: ElementalExceptionType | type[BaseException],
    ):
        self.name = name
        self.base = base

    def instantiate(self, arguments: list[object]) -> "ElementalExceptionValue":
        return ElementalExceptionValue(self, arguments)


class ElementalExceptionValue(Exception):
    def __init__(self, exception_type: ElementalExceptionType, arguments: list[object]):
        super().__init__(*arguments)
        self.exception_type = exception_type


class ElementalModule:
    def __init__(
        self,
        exports: dict[str, object] | None = None,
        loader: Callable[[], dict[str, object]] | None = None,
    ):
        self._exports = exports
        self._loader = loader

    @property
    def exports(self) -> dict[str, object]:
        if self._exports is None:
            if self._loader is None:
                raise RuntimeError("Elemental module has no exports")
            self._exports = self._loader()
        return self._exports


class ElementalQuantity:
    def __init__(self, value: float, unit: str):
        if type(value) not in (int, float):
            raise TypeError("A quantity value must be a number")
        definition = ELEMENTAL_UNITS.get(unit)
        if definition is None:
            raise ValueError(f"Unknown unit '{unit}'")
        self._unit, self._dimensions, self._scale = definition
        self._base_value = value * self._scale

    @classmethod
    def _from_base(
        cls,
        value: float,
        dimensions: tuple[int, ...],
        unit: str,
        scale: float = 1.0,
    ) -> "ElementalQuantity":
        quantity = object.__new__(cls)
        quantity._unit = unit
        quantity._dimensions = dimensions
        quantity._scale = scale
        quantity._base_value = value
        return quantity

    @property
    def value(self) -> int | float:
        return self._base_value / self._scale

    @property
    def unit(self) -> str:
        return self._unit

    def to(self, unit: str) -> "ElementalQuantity":
        definition = ELEMENTAL_UNITS.get(unit)
        if definition is None:
            raise ValueError(f"Unknown unit '{unit}'")
        symbol, dimensions, scale = definition
        if dimensions != self._dimensions:
            raise ValueError(
                f"Cannot convert {self._unit} to incompatible unit '{symbol}'"
            )
        return self._from_base(self._base_value, dimensions, symbol, scale)

    def _require_compatible(self, other: object) -> "ElementalQuantity":
        if not isinstance(other, ElementalQuantity):
            raise TypeError("Quantities can only be compared or added to quantities")
        if self._dimensions != other._dimensions:
            raise TypeError(f"Incompatible units: {self._unit} and {other._unit}")
        return other

    def __add__(self, other: object) -> "ElementalQuantity":
        other_quantity = self._require_compatible(other)
        return self._from_base(
            self._base_value + other_quantity._base_value,
            self._dimensions,
            self._unit,
            self._scale,
        )

    def __radd__(self, other: object) -> "ElementalQuantity":
        if type(other) is int and other == 0:
            return self
        return self.__add__(other)

    def __sub__(self, other: object) -> "ElementalQuantity":
        other_quantity = self._require_compatible(other)
        return self._from_base(
            self._base_value - other_quantity._base_value,
            self._dimensions,
            self._unit,
            self._scale,
        )

    def __mul__(self, other: object) -> "ElementalQuantity":
        if isinstance(other, ElementalQuantity):
            dimensions = tuple(
                left + right
                for left, right in zip(self._dimensions, other._dimensions)
            )
            return self._from_base(
                self._base_value * other._base_value,
                dimensions,
                f"{self._unit}*{other._unit}",
                self._scale * other._scale,
            )
        if type(other) in (int, float):
            return self._from_base(
                self._base_value * other,
                self._dimensions,
                self._unit,
                self._scale,
            )
        return NotImplemented

    __rmul__ = __mul__

    def __truediv__(self, other: object) -> "ElementalQuantity":
        if isinstance(other, ElementalQuantity):
            dimensions = tuple(
                left - right
                for left, right in zip(self._dimensions, other._dimensions)
            )
            return self._from_base(
                self._base_value / other._base_value,
                dimensions,
                f"{self._unit}/{other._unit}",
                self._scale / other._scale,
            )
        if type(other) in (int, float):
            return self._from_base(
                self._base_value / other,
                self._dimensions,
                self._unit,
                self._scale,
            )
        return NotImplemented

    def __rtruediv__(self, other: object) -> "ElementalQuantity":
        if type(other) not in (int, float):
            return NotImplemented
        return self._from_base(
            other / self._base_value,
            tuple(-dimension for dimension in self._dimensions),
            f"1/{self._unit}",
            1.0 / self._scale,
        )

    def __pow__(self, exponent: object) -> "ElementalQuantity":
        if type(exponent) not in (int, float) or not float(exponent).is_integer():
            raise TypeError("A quantity can only be raised to an integer power")
        power = int(exponent)
        return self._from_base(
            self._base_value ** power,
            tuple(dimension * power for dimension in self._dimensions),
            f"{self._unit}^{power}",
            self._scale ** power,
        )

    def __neg__(self) -> "ElementalQuantity":
        return self._from_base(
            -self._base_value,
            self._dimensions,
            self._unit,
            self._scale,
        )

    def __pos__(self) -> "ElementalQuantity":
        return self

    def __abs__(self) -> "ElementalQuantity":
        return self._from_base(
            abs(self._base_value),
            self._dimensions,
            self._unit,
            self._scale,
        )

    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, ElementalQuantity)
            and self._dimensions == other._dimensions
            and self._base_value == other._base_value
        )

    def __lt__(self, other: object) -> bool:
        return self._base_value < self._require_compatible(other)._base_value

    def __le__(self, other: object) -> bool:
        return self._base_value <= self._require_compatible(other)._base_value

    def __gt__(self, other: object) -> bool:
        return self._base_value > self._require_compatible(other)._base_value

    def __ge__(self, other: object) -> bool:
        return self._base_value >= self._require_compatible(other)._base_value

    __hash__ = None

    def __str__(self) -> str:
        return f"{self.value:g} {self._unit}"

    def __repr__(self) -> str:
        return f"quantity({self.value!r}, {self._unit!r})"


def elemental_quantity(value: float, unit: str) -> ElementalQuantity:
    return ElementalQuantity(value, unit)


MODULE_DIRECTORY_KEY = "__elemental_module_directory__"
MODULE_CACHE_KEY = "__elemental_module_cache__"
GLOBAL_NAMES_KEY = "__elemental_global_names__"
NONLOCAL_NAMES_KEY = "__elemental_nonlocal_names__"
PARENT_ENVIRONMENT_KEY = "__elemental_parent_environment__"
ROOT_ENVIRONMENT_KEY = "__elemental_root_environment__"
CURRENT_CLASS_KEY = "__elemental_current_class__"
ACTIVE_EXCEPTION_KEY = "__elemental_active_exception__"


class ElementalFile:
    def __init__(self, file: IOBase):
        self.file = file

    def __enter__(self) -> "ElementalFile":
        self.file.__enter__()
        return self

    def __exit__(self, exception_type, exception, traceback) -> bool:
        return self.file.__exit__(exception_type, exception, traceback)


class ElementalInstance:
    def __init__(self, class_definition: "ElementalClass"):
        self.class_definition = class_definition
        self.attributes: dict[str, object] = {}


class ElementalClass:
    def __init__(
        self,
        name: str,
        attributes: dict[str, object],
        bases: tuple[ElementalClass, ...] = (),
    ):
        self.name = name
        self.attributes = attributes
        self.bases = bases
        self.base = bases[0] if bases else None
        self.mro = calculate_class_mro(self, bases)

    def lookup(self, name: str) -> object:
        for class_definition in self.mro:
            if name in class_definition.attributes:
                return class_definition.attributes[name]
        raise AttributeError(f"{self.name} has no attribute '{name}'")

    def instantiate(self, arguments: list[object], keywords: dict[str, object]) -> ElementalInstance:
        instance = ElementalInstance(self)
        try:
            initializer = self.lookup("__init__")
        except AttributeError:
            if arguments or keywords:
                raise TypeError(f"{self.name}() takes no arguments")
        else:
            if not isinstance(initializer, ElementalFunction):
                raise TypeError("__init__ must be a function")
            if initializer.is_async:
                raise TypeError("__init__ cannot be async")
            initializer.call([instance, *arguments], keywords)
        return instance


class ElementalSuper:
    def __init__(self, class_definition: ElementalClass, instance: ElementalInstance):
        self.class_definition = class_definition
        self.instance = instance

    def lookup(self, name: str) -> object:
        hierarchy = self.instance.class_definition.mro
        try:
            start = hierarchy.index(self.class_definition) + 1
        except ValueError as error:
            raise TypeError("super class is not in the instance method resolution order") from error
        for class_definition in hierarchy[start:]:
            if name in class_definition.attributes:
                member = class_definition.attributes[name]
                if isinstance(member, ElementalFunction):
                    return ElementalCallable(
                        lambda *arguments, **keywords: member.call(
                            [self.instance, *arguments],
                            keywords,
                        )
                    )
                return member
        raise AttributeError(f"No parent class attribute named '{name}'")


def elemental_isinstance(value: object, classinfo: object) -> bool:
    if isinstance(classinfo, ElementalCallable) and isinstance(classinfo.function, type):
        classinfo = classinfo.function
    elif isinstance(classinfo, tuple):
        classinfo = tuple(
            item.function
            if isinstance(item, ElementalCallable) and isinstance(item.function, type)
            else item
            for item in classinfo
        )
    if isinstance(value, ElementalExceptionValue):
        if isinstance(classinfo, tuple):
            return any(elemental_isinstance(value, item) for item in classinfo)
        if isinstance(classinfo, ElementalExceptionType):
            return exception_type_is_subclass(value.exception_type, classinfo)
        if isinstance(classinfo, type) and issubclass(classinfo, BaseException):
            current: ElementalExceptionType | type[BaseException] = value.exception_type
            while isinstance(current, ElementalExceptionType):
                current = current.base
            return issubclass(current, classinfo)
    if isinstance(classinfo, ElementalExceptionType):
        return False
    if isinstance(classinfo, ElementalClass):
        return isinstance(value, ElementalInstance) and any(
            classinfo is current
            for current in class_hierarchy(value.class_definition)
        )
    if isinstance(classinfo, tuple) and any(
        isinstance(item, (ElementalClass, ElementalExceptionType)) for item in classinfo
    ):
        return any(elemental_isinstance(value, item) for item in classinfo)
    return isinstance(value, classinfo)


def elemental_issubclass(class_definition: object, base: object) -> bool:
    if isinstance(base, ElementalCallable) and isinstance(base.function, type):
        base = base.function
    elif isinstance(base, tuple):
        base = tuple(
            item.function
            if isinstance(item, ElementalCallable) and isinstance(item.function, type)
            else item
            for item in base
        )
    if isinstance(class_definition, ElementalExceptionType):
        if isinstance(base, ElementalExceptionType):
            return exception_type_is_subclass(class_definition, base)
        if isinstance(base, type) and issubclass(base, BaseException):
            current: ElementalExceptionType | type[BaseException] = class_definition
            while isinstance(current, ElementalExceptionType):
                current = current.base
            return issubclass(current, base)
        if isinstance(base, tuple):
            return any(elemental_issubclass(class_definition, item) for item in base)
    if isinstance(class_definition, ElementalClass) and isinstance(base, ElementalClass):
        return any(base is parent for parent in class_hierarchy(class_definition))
    if isinstance(class_definition, ElementalClass) and isinstance(base, tuple):
        return any(elemental_issubclass(class_definition, item) for item in base)
    return issubclass(class_definition, base)


def exception_type_is_subclass(
    exception_type: ElementalExceptionType,
    base: ElementalExceptionType,
) -> bool:
    current: ElementalExceptionType | type[BaseException] = exception_type
    while isinstance(current, ElementalExceptionType):
        if current is base:
            return True
        current = current.base
    return False


def exception_matches(error: BaseException, expected: object) -> bool:
    if isinstance(expected, tuple):
        return any(exception_matches(error, item) for item in expected)
    if isinstance(expected, ElementalExceptionType):
        return isinstance(error, ElementalExceptionValue) and exception_type_is_subclass(
            error.exception_type,
            expected,
        )
    if isinstance(error, ElementalExceptionValue) and isinstance(expected, type) and issubclass(
        expected,
        BaseException,
    ):
        current: ElementalExceptionType | type[BaseException] = error.exception_type
        while isinstance(current, ElementalExceptionType):
            current = current.base
        return issubclass(current, expected)
    return isinstance(expected, type) and issubclass(expected, BaseException) and isinstance(
        error,
        expected,
    )


def make_exception_instance(value: object) -> BaseException:
    if isinstance(value, ElementalExceptionType):
        return value.instantiate([])
    if isinstance(value, ElementalCallable) and isinstance(value.function, type):
        if issubclass(value.function, BaseException):
            return value.function()
    if isinstance(value, BaseException):
        return value
    raise TypeError("raise requires an exception or exception type")


def resolve_exception_type(expression: ast.expr | None, environment: dict[str, object]) -> object:
    if expression is None:
        return BaseException
    if isinstance(expression, ast.Tuple):
        return tuple(resolve_exception_type(item, environment) for item in expression.elts)
    if isinstance(expression, ast.Name) and expression.id in ELEMENTAL_EXCEPTIONS:
        return ELEMENTAL_EXCEPTIONS[expression.id]
    value = evaluate_expression(expression, environment)
    if isinstance(value, ElementalExceptionType):
        return value
    if isinstance(value, ElementalCallable) and isinstance(value.function, type):
        if issubclass(value.function, BaseException):
            return value.function
    if isinstance(value, type) and issubclass(value, BaseException):
        return value
    raise TypeError("except requires an exception type or tuple of exception types")


def elemental_type(value: object) -> object:
    if isinstance(value, ElementalInstance):
        return value.class_definition
    if isinstance(value, ElementalExceptionValue):
        return value.exception_type
    return type(value)


def elemental_callable(value: object) -> bool:
    return isinstance(
        value,
        (ElementalFunction, ElementalCallable, ElementalClass, ElementalExceptionType),
    )


def class_hierarchy(class_definition: ElementalClass) -> Iterator[ElementalClass]:
    yield from class_definition.mro


def calculate_class_mro(
    class_definition: ElementalClass,
    bases: tuple[ElementalClass, ...],
) -> tuple[ElementalClass, ...]:
    sequences = [list(base.mro) for base in bases] + [list(bases)]
    result = [class_definition]
    while any(sequences):
        sequences = [sequence for sequence in sequences if sequence]
        candidate = next(
            (
                sequence[0]
                for sequence in sequences
                if all(sequence[0] not in other[1:] for other in sequences)
            ),
            None,
        )
        if candidate is None:
            raise TypeError("Cannot create a consistent method resolution order")
        result.append(candidate)
        for sequence in sequences:
            if sequence and sequence[0] is candidate:
                sequence.pop(0)
    return tuple(result)


class ElementalCallable:
    def __init__(self, function: Callable[..., object]):
        self.function = function

    def call(self, arguments: list[object], keywords: dict[str, object]) -> object:
        return self.function(*arguments, **keywords)


def elemental_open(
    filename: str,
    mode: str = "r",
    encoding: str | None = "utf-8",
) -> ElementalFile:
    return ElementalFile(
        builtins.open(filename, mode, encoding=None if "b" in mode else encoding)
    )


def elemental_map(function: object, *iterables: object) -> Iterator[object]:
    if not iterables:
        raise TypeError("map requires at least one iterable")
    adapted_function = adapt_elemental_function(function)
    for values in zip(*iterables):
        yield adapted_function(*values)


def elemental_sorted(
    iterable: object,
    *,
    key: object = None,
    reverse: bool = False,
) -> list[object]:
    adapted_key = (
        adapt_elemental_function(key)
        if key is not None
        else None
    )
    return sorted(iterable, key=adapted_key, reverse=reverse)


def elemental_min(*values: object, key: object = None, default: object = ...) -> object:
    options = {"key": adapt_elemental_function(key)} if key is not None else {}
    if default is not ...:
        options["default"] = default
    return min(*values, **options)


def elemental_max(*values: object, key: object = None, default: object = ...) -> object:
    options = {"key": adapt_elemental_function(key)} if key is not None else {}
    if default is not ...:
        options["default"] = default
    return max(*values, **options)


def elemental_filter(function: object, iterable: object) -> Iterator[object]:
    adapted_function = adapt_elemental_function(function) if function is not None else bool
    for value in iterable:
        if adapted_function(value):
            yield value


def elemental_reduce(
    function: object,
    iterable: object,
    initial: object = ...,
) -> object:
    adapted_function = adapt_elemental_function(function)
    if initial is ...:
        return functools.reduce(adapted_function, iterable)
    return functools.reduce(adapted_function, iterable, initial)


def elemental_re_sub(
    pattern: str,
    replacement: object,
    value: str,
    count: int = 0,
) -> str:
    if isinstance(replacement, (ElementalFunction, ElementalCallable)):
        replacement = adapt_elemental_function(replacement)
    if not isinstance(replacement, (str, Callable)):
        raise TypeError("Regular-expression replacement must be text or a function")
    return re.sub(pattern, replacement, value, count=count)


def adapt_elemental_function(function: object) -> Callable[..., object]:
    if isinstance(function, (ElementalFunction, ElementalCallable)):
        return lambda *arguments: call_elemental_function(function, list(arguments), {})
    raise TypeError("Expected a function")


def call_elemental_function(
    function: object,
    arguments: list[object],
    keywords: dict[str, object],
) -> object:
    if isinstance(function, ElementalClass):
        return function.instantiate(arguments, keywords)
    if isinstance(function, ElementalFunction):
        return function.call(arguments, keywords)
    if isinstance(function, ElementalCallable):
        return function.call(arguments, keywords)
    raise TypeError("Expected a function")


def apply_decorators(
    value: object,
    decorators: list[ast.expr],
    environment: dict[str, object],
) -> object:
    for decorator in reversed(decorators):
        value = call_elemental_function(
            evaluate_expression(decorator, environment),
            [value],
            {},
        )
    return value


BUILTIN_FUNCTIONS = {
    "abs": abs,
    "all": all,
    "any": any,
    "bin": bin,
    "bool": bool,
    "bytearray": bytearray,
    "bytes": bytes,
    "callable": elemental_callable,
    "chr": chr,
    "dict": dict,
    "divmod": divmod,
    "enumerate": enumerate,
    "filter": elemental_filter,
    "hex": hex,
    "int": int,
    "isinstance": elemental_isinstance,
    "issubclass": elemental_issubclass,
    "iter": iter,
    "len": len,
    "list": list,
    "map": elemental_map,
    "max": elemental_max,
    "min": elemental_min,
    "next": next,
    "oct": oct,
    "ord": ord,
    "pow": pow,
    "range": range,
    "reversed": reversed,
    "repr": repr,
    "round": round,
    "set": set,
    "sorted": elemental_sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "type": elemental_type,
    "zip": zip,
    "open": elemental_open,
    "format": format,
    "quantity": elemental_quantity,
}
BUILTIN_FUNCTIONS["help"] = lambda topic=None: show_help(topic)

SAFE_METHODS = {
    list: {
        "append", "clear", "copy", "count", "extend", "index", "insert",
        "pop", "remove", "reverse", "sort",
    },
    dict: {
        "clear", "copy", "get", "items", "keys", "pop", "popitem",
        "setdefault", "update", "values",
    },
    set: {
        "add", "clear", "copy", "difference", "difference_update", "discard",
        "intersection", "intersection_update", "isdisjoint", "issubset",
        "issuperset", "pop", "remove", "symmetric_difference",
        "symmetric_difference_update", "union", "update",
    },
    str: {
        "capitalize", "casefold", "center", "count", "endswith", "expandtabs",
        "find", "index", "isalnum", "isalpha", "isascii", "isdecimal",
        "isdigit", "isidentifier", "islower", "isnumeric", "isspace",
        "istitle", "isupper", "join", "lower", "lstrip", "replace",
        "rstrip", "split", "splitlines", "startswith", "strip", "swapcase",
        "title", "upper",
    },
    tuple: {"count", "index"},
    ElementalFile: {"close", "flush", "read", "readline", "readlines", "seek", "tell", "write", "writelines"},
    bytes: {"capitalize", "center", "count", "decode", "endswith", "find", "hex", "index", "isalnum", "isalpha", "isdigit", "islower", "isspace", "istitle", "isupper", "join", "lower", "lstrip", "replace", "rstrip", "split", "startswith", "strip", "title", "upper"},
    bytearray: {"append", "clear", "copy", "count", "decode", "extend", "hex", "index", "insert", "pop", "remove", "reverse"},
    ElementalQuantity: {"to"},
    datetime.date: {"ctime", "isoformat", "isoweekday", "replace", "strftime", "timetuple", "weekday"},
    datetime.datetime: {"astimezone", "date", "isoformat", "replace", "strftime", "time", "timestamp", "timetuple", "weekday"},
    datetime.time: {"isoformat", "replace", "strftime"},
    datetime.timedelta: {"total_seconds"},
    re.Pattern: {"findall", "finditer", "fullmatch", "match", "search", "split", "sub", "subn"},
    re.Match: {"end", "expand", "group", "groups", "span", "start"},
}

SAFE_PROPERTIES = {
    ElementalQuantity: {"unit", "value"},
    datetime.date: {"day", "month", "year"},
    datetime.datetime: {"day", "hour", "microsecond", "minute", "month", "second", "year"},
    datetime.time: {"hour", "microsecond", "minute", "second"},
    re.Match: {"lastgroup", "lastindex"},
}


def unavailable_attribute(value: object, name: str) -> ValueError:
    if isinstance(value, ElementalModule):
        names = set(value.exports)
    elif isinstance(value, ElementalInstance):
        names = set(value.attributes)
        for class_definition in class_hierarchy(value.class_definition):
            names.update(class_definition.attributes)
    elif isinstance(value, ElementalClass):
        names = set()
        for class_definition in class_hierarchy(value):
            names.update(class_definition.attributes)
    else:
        names = set(SAFE_METHODS.get(type(value), ())) | set(
            SAFE_PROPERTIES.get(type(value), ())
        )
    names = {candidate for candidate in names if not candidate.startswith("_")}
    matches = difflib.get_close_matches(name, names, n=1, cutoff=0.65)
    message = f"No accessible attribute named '{name}' on this value"
    if matches:
        message += f". Did you mean '{matches[0]}'?"
    return ValueError(message)


def element_attribute(value: object, name: str) -> object:
    if (
        isinstance(value, ElementalModule)
        and not name.startswith("__elemental_")
        and name in value.exports
    ):
        return elemental_module_export(value.exports[name])
    if isinstance(value, ElementalInstance):
        if name.startswith("__"):
            raise unavailable_attribute(value, name)
        if name in value.attributes:
            return value.attributes[name]
        if name in value.class_definition.attributes and not isinstance(
            value.class_definition.attributes[name],
            ElementalFunction,
        ):
            return value.class_definition.attributes[name]
        try:
            member = value.class_definition.lookup(name)
        except AttributeError as error:
            raise unavailable_attribute(value, name) from error
        if isinstance(member, ElementalFunction):
            return ElementalCallable(
                lambda *arguments, **keywords: member.call(
                    [value, *arguments],
                    keywords,
                )
            )
        return member
    if isinstance(value, ElementalSuper):
        if name.startswith("__"):
            raise unavailable_attribute(value, name)
        return value.lookup(name)
    if isinstance(value, BaseException) and name in {
        "args",
        "__cause__",
        "__context__",
        "__suppress_context__",
    }:
        return getattr(value, name)
    if isinstance(value, ElementalClass) and name == "__name__":
        return value.name
    if isinstance(value, ElementalClass) and not name.startswith("__"):
        try:
            member = value.lookup(name)
        except AttributeError as error:
            raise unavailable_attribute(value, name) from error
        if not isinstance(member, ElementalFunction):
            return member
    if name in SAFE_PROPERTIES.get(type(value), set()):
        return getattr(value, name)
    allowed_methods = SAFE_METHODS.get(type(value), set())
    if name in allowed_methods:
        if isinstance(value, ElementalFile):
            return ElementalCallable(getattr(value.file, name))
        return ElementalCallable(getattr(value, name))
    raise unavailable_attribute(value, name)


def elemental_module_export(value: object) -> object:
    if callable(value) and not isinstance(
        value,
        (ElementalFunction, ElementalCallable, ElementalClass, ElementalExceptionType),
    ):
        return ElementalCallable(value)
    return value


def evaluate_index(index: ast.expr, environment: dict[str, object]) -> object:
    if not isinstance(index, ast.Slice):
        return evaluate_expression(index, environment)
    return slice(
        evaluate_expression(index.lower, environment) if index.lower else None,
        evaluate_expression(index.upper, environment) if index.upper else None,
        evaluate_expression(index.step, environment) if index.step else None,
    )


class ElementalFunction:
    def __init__(
        self,
        definition: ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda,
        global_environment: dict[str, object],
    ):
        self.definition = definition
        self.global_environment = global_environment
        self.defining_class: ElementalClass | None = None
        self.is_generator = (
            isinstance(definition, (ast.FunctionDef, ast.AsyncFunctionDef))
            and function_contains_yield(definition.body)
        )
        self.is_async = isinstance(definition, ast.AsyncFunctionDef)
        if self.is_async and self.is_generator:
            raise ValueError("Asynchronous generators are not supported")
        self.positional_only = [argument.arg for argument in definition.args.posonlyargs]
        self.positional_or_keyword = [argument.arg for argument in definition.args.args]
        self.parameters = self.positional_only + self.positional_or_keyword
        self.keyword_only = [argument.arg for argument in definition.args.kwonlyargs]
        self.vararg = definition.args.vararg.arg if definition.args.vararg else None
        self.kwarg = definition.args.kwarg.arg if definition.args.kwarg else None
        first_default = len(self.parameters) - len(definition.args.defaults)
        self.defaults = {
            name: evaluate_expression(value, global_environment)
            for name, value in zip(self.parameters[first_default:], definition.args.defaults)
        }
        self.keyword_defaults = {
            argument.arg: evaluate_expression(value, global_environment)
            for argument, value in zip(
                self.keyword_only,
                definition.args.kw_defaults,
            )
            if value is not None
        }
        if isinstance(definition, (ast.FunctionDef, ast.AsyncFunctionDef)):
            self.global_names, self.nonlocal_names = function_scope_declarations(definition.body)
        else:
            self.global_names, self.nonlocal_names = set(), set()

    def call(self, arguments: list[object], keywords: dict[str, object]) -> object:
        if len(arguments) > len(self.parameters) and self.vararg is None:
            raise TypeError("Too many function arguments")

        local_environment = self.global_environment.copy()
        if set(self.parameters + self.keyword_only) & (
            self.global_names | self.nonlocal_names
        ):
            raise SyntaxError("A parameter cannot also be declared global or nonlocal")
        local_names = self.parameters + self.keyword_only
        if self.vararg:
            local_names.append(self.vararg)
        if self.kwarg:
            local_names.append(self.kwarg)
        for name in local_names:
            local_environment.pop(name, None)
        local_environment[GLOBAL_NAMES_KEY] = self.global_names
        local_environment[NONLOCAL_NAMES_KEY] = self.nonlocal_names
        local_environment[PARENT_ENVIRONMENT_KEY] = self.global_environment
        local_environment[ROOT_ENVIRONMENT_KEY] = self.global_environment.get(
            ROOT_ENVIRONMENT_KEY,
            self.global_environment,
        )
        if self.defining_class is not None:
            local_environment[CURRENT_CLASS_KEY] = self.defining_class
        for name in self.nonlocal_names:
            find_nonlocal_environment(local_environment, name)
        positional_values = arguments[:len(self.parameters)]
        local_environment.update(zip(self.parameters, positional_values))
        if self.vararg:
            local_environment[self.vararg] = tuple(arguments[len(self.parameters):])

        extra_keywords = {}
        for name, value in keywords.items():
            if name in self.positional_only:
                raise TypeError(f"'{name}' is positional-only")
            if name not in local_names or name in (self.vararg, self.kwarg):
                if self.kwarg is None:
                    raise TypeError(f"Unexpected keyword argument '{name}'")
                extra_keywords[name] = value
            elif name in local_environment:
                raise TypeError(f"Multiple values for argument '{name}'")
            else:
                local_environment[name] = value
        if self.kwarg:
            local_environment[self.kwarg] = extra_keywords

        for name in self.parameters:
            if name not in local_environment and name in self.defaults:
                local_environment[name] = self.defaults[name]
        for name in self.keyword_only:
            if name not in local_environment and name in self.keyword_defaults:
                local_environment[name] = self.keyword_defaults[name]
        for name in self.parameters + self.keyword_only:
            if name not in local_environment:
                raise TypeError(f"Missing required argument '{name}'")

        if self.is_generator:
            return run_elemental_generator(self.definition.body, local_environment)
        if self.is_async:
            return run_elemental_async_function(self.definition.body, local_environment)

        try:
            if isinstance(self.definition, ast.Lambda):
                return evaluate_expression(self.definition.body, local_environment)
            execute_statements(self.definition.body, local_environment)
        except ElementalReturn as result:
            return result.value
        return None


class ScopeDeclarationVisitor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.global_names: set[str] = set()
        self.nonlocal_names: set[str] = set()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        return

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        return

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        return

    def visit_Lambda(self, node: ast.Lambda) -> None:
        return

    def visit_Global(self, node: ast.Global) -> None:
        self.global_names.update(node.names)

    def visit_Nonlocal(self, node: ast.Nonlocal) -> None:
        self.nonlocal_names.update(node.names)


class YieldFinder(ast.NodeVisitor):
    def __init__(self) -> None:
        self.found = False

    def visit_Yield(self, node: ast.Yield) -> None:
        self.found = True

    def visit_YieldFrom(self, node: ast.YieldFrom) -> None:
        self.found = True

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        return

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        return

    def visit_Lambda(self, node: ast.Lambda) -> None:
        return

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        return


def function_contains_yield(statements: list[ast.stmt]) -> bool:
    finder = YieldFinder()
    for statement in statements:
        finder.visit(statement)
    return finder.found


def execute_generator_statements(
    statements: list[ast.stmt],
    environment: dict[str, object],
) -> Iterator[object]:
    for statement in statements:
        if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Yield):
            value = (
                evaluate_expression(statement.value.value, environment)
                if statement.value.value
                else None
            )
            yield value
        elif isinstance(statement, ast.Expr) and isinstance(statement.value, ast.YieldFrom):
            yield from evaluate_expression(statement.value.value, environment)
        elif isinstance(statement, ast.If):
            branch = statement.body if evaluate_expression(statement.test, environment) else statement.orelse
            yield from execute_generator_statements(branch, environment)
        elif isinstance(statement, (ast.For, ast.While)):
            completed = True
            iterable = (
                evaluate_expression(statement.iter, environment)
                if isinstance(statement, ast.For)
                else None
            )
            if isinstance(statement, ast.For):
                if statement.type_comment is not None:
                    raise ValueError("Type comments are not supported")
                try:
                    values = iter(iterable)
                except TypeError as error:
                    raise TypeError("A for loop requires an iterable value") from error
                for value in values:
                    assign_target(statement.target, value, environment)
                    try:
                        yield from execute_generator_statements(statement.body, environment)
                    except ElementalBreak:
                        completed = False
                        break
                    except ElementalContinue:
                        continue
            else:
                while evaluate_expression(statement.test, environment):
                    try:
                        yield from execute_generator_statements(statement.body, environment)
                    except ElementalBreak:
                        completed = False
                        break
                    except ElementalContinue:
                        continue
            if completed:
                yield from execute_generator_statements(statement.orelse, environment)
        elif isinstance(statement, ast.Return):
            value = evaluate_expression(statement.value, environment) if statement.value else None
            raise ElementalReturn(value)
        elif isinstance(statement, ast.Try):
            try:
                yield from execute_generator_statements(statement.body, environment)
            except BaseException as error:
                if is_elemental_control(error):
                    raise
                handler_types = [
                    resolve_exception_type(handler.type, environment)
                    for handler in statement.handlers
                ]
                handler = next(
                    (
                        (item, expected)
                        for item, expected in zip(statement.handlers, handler_types)
                        if exception_matches(error, expected)
                    ),
                    None,
                )
                if handler is None:
                    raise
                handler, _ = handler
                previous_exception = environment.get(ACTIVE_EXCEPTION_KEY)
                environment[ACTIVE_EXCEPTION_KEY] = error
                try:
                    if handler.name:
                        if handler.name.startswith("__elemental_"):
                            raise ValueError("Reserved names cannot be assigned")
                        environment[handler.name] = error
                    yield from execute_generator_statements(handler.body, environment)
                finally:
                    if previous_exception is None:
                        environment.pop(ACTIVE_EXCEPTION_KEY, None)
                    else:
                        environment[ACTIVE_EXCEPTION_KEY] = previous_exception
            else:
                yield from execute_generator_statements(statement.orelse, environment)
            finally:
                yield from execute_generator_statements(statement.finalbody, environment)
        elif isinstance(statement, ast.With):
            with contextlib.ExitStack() as stack:
                for item in statement.items:
                    manager = evaluate_expression(item.context_expr, environment)
                    if not isinstance(manager, ElementalFile):
                        raise TypeError("Only files can be used in a with statement")
                    entered = stack.enter_context(manager)
                    if item.optional_vars:
                        assign_target(item.optional_vars, entered, environment)
                yield from execute_generator_statements(statement.body, environment)
        else:
            execute_statement(statement, environment)


def run_elemental_generator(
    statements: list[ast.stmt],
    environment: dict[str, object],
) -> Iterator[object]:
    try:
        yield from execute_generator_statements(statements, environment)
    except ElementalReturn as result:
        return result.value


class AwaitFinder(ast.NodeVisitor):
    def __init__(self) -> None:
        self.found = False

    def visit_Await(self, node: ast.Await) -> None:
        self.found = True

    def visit_Lambda(self, node: ast.Lambda) -> None:
        return

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        return

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        return

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        return


async def evaluate_expression_async(
    expression: ast.expr,
    environment: dict[str, object],
) -> object:
    finder = AwaitFinder()
    finder.visit(expression)
    if not finder.found:
        return evaluate_expression(expression, environment)

    for node in ast.walk(expression):
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            comprehension_await = AwaitFinder()
            comprehension_await.visit(node)
            if comprehension_await.found:
                raise ValueError("Await expressions inside comprehensions are not supported")

    resolved_expression = copy.deepcopy(expression)
    resolved_environment = environment.copy()
    next_value = 0

    async def resolve(node: ast.AST) -> ast.AST:
        nonlocal next_value
        if isinstance(node, ast.Await):
            node.value = await resolve(node.value)
            awaitable = evaluate_expression(node.value, resolved_environment)
            if not inspect.isawaitable(awaitable):
                raise TypeError("await requires an awaitable value")
            value = await awaitable
            name = f"__async_value_{next_value}"
            next_value += 1
            resolved_environment[name] = value
            return ast.copy_location(ast.Name(id=name, ctx=ast.Load()), node)

        if isinstance(node, (ast.Lambda, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return node

        for field_name, field_value in ast.iter_fields(node):
            if isinstance(field_value, ast.AST):
                setattr(node, field_name, await resolve(field_value))
            elif isinstance(field_value, list):
                setattr(
                    node,
                    field_name,
                    [
                        await resolve(item) if isinstance(item, ast.AST) else item
                        for item in field_value
                    ],
                )
        return node

    resolved_expression = await resolve(resolved_expression)
    return evaluate_expression(resolved_expression, resolved_environment)


async def execute_async_statements(
    statements: list[ast.stmt],
    environment: dict[str, object],
) -> None:
    for statement in statements:
        try:
            await execute_async_statement(statement, environment)
        except Exception as error:
            if not getattr(error, "elemental_line", None):
                error.elemental_line = statement.lineno
            raise


async def execute_async_statement(
    statement: ast.stmt,
    environment: dict[str, object],
) -> None:
    if isinstance(statement, ast.Expr):
        result = await evaluate_expression_async(statement.value, environment)
        if result is not None:
            builtins.print(result)
        return

    if isinstance(statement, ast.Assign):
        value = await evaluate_expression_async(statement.value, environment)
        for target in statement.targets:
            assign_target(target, value, environment)
        return

    if isinstance(statement, ast.AugAssign):
        operation = BINARY_OPERATORS.get(type(statement.op))
        if operation is None:
            raise ValueError("Unsupported assignment")
        value = await evaluate_expression_async(statement.value, environment)
        current = evaluate_expression(statement.target, environment)
        assign_target(statement.target, operation(current, value), environment)
        return

    if isinstance(statement, ast.If):
        test = await evaluate_expression_async(statement.test, environment)
        branch = statement.body if test else statement.orelse
        await execute_async_statements(branch, environment)
        return

    if isinstance(statement, ast.Match):
        subject = await evaluate_expression_async(statement.subject, environment)
        for case in statement.cases:
            captures = match_pattern(case.pattern, subject, environment)
            if captures is None:
                continue
            previous = bind_pattern_captures(captures, environment)
            if case.guard is not None and not await evaluate_expression_async(
                case.guard,
                environment,
            ):
                restore_pattern_captures(previous)
                continue
            await execute_async_statements(case.body, environment)
            return
        return

    if isinstance(statement, ast.While):
        completed = True
        while await evaluate_expression_async(statement.test, environment):
            try:
                await execute_async_statements(statement.body, environment)
            except ElementalBreak:
                completed = False
                break
            except ElementalContinue:
                continue
        if completed:
            await execute_async_statements(statement.orelse, environment)
        return

    if isinstance(statement, (ast.For, ast.AsyncFor)):
        if isinstance(statement, ast.AsyncFor):
            raise ValueError("async for loops are not supported")
        if statement.type_comment is not None:
            raise ValueError("Type comments are not supported")
        iterable = await evaluate_expression_async(statement.iter, environment)
        try:
            values = iter(iterable)
        except TypeError as error:
            raise TypeError("A for loop requires an iterable value") from error
        completed = True
        for value in values:
            assign_target(statement.target, value, environment)
            try:
                await execute_async_statements(statement.body, environment)
            except ElementalBreak:
                completed = False
                break
            except ElementalContinue:
                continue
        if completed:
            await execute_async_statements(statement.orelse, environment)
        return

    if isinstance(statement, ast.Return):
        value = (
            await evaluate_expression_async(statement.value, environment)
            if statement.value
            else None
        )
        raise ElementalReturn(value)

    if isinstance(statement, ast.Assert):
        test = await evaluate_expression_async(statement.test, environment)
        if not test:
            message = (
                await evaluate_expression_async(statement.msg, environment)
                if statement.msg
                else "Assertion failed"
            )
            raise AssertionError(message)
        return

    if isinstance(statement, ast.Try):
        try:
            await execute_async_statements(statement.body, environment)
        except BaseException as error:
            if is_elemental_control(error):
                raise
            handler_types = [
                resolve_exception_type(handler.type, environment)
                for handler in statement.handlers
            ]
            handler = next(
                (
                    item
                    for item, expected in zip(statement.handlers, handler_types)
                    if exception_matches(error, expected)
                ),
                None,
            )
            if handler is None:
                raise
            previous_exception = environment.get(ACTIVE_EXCEPTION_KEY)
            environment[ACTIVE_EXCEPTION_KEY] = error
            try:
                if handler.name:
                    if handler.name.startswith("__elemental_"):
                        raise ValueError("Reserved names cannot be assigned")
                    environment[handler.name] = error
                await execute_async_statements(handler.body, environment)
            finally:
                if previous_exception is None:
                    environment.pop(ACTIVE_EXCEPTION_KEY, None)
                else:
                    environment[ACTIVE_EXCEPTION_KEY] = previous_exception
        else:
            await execute_async_statements(statement.orelse, environment)
        finally:
            await execute_async_statements(statement.finalbody, environment)
        return

    if isinstance(statement, ast.Raise):
        if statement.exc is None:
            error = environment.get(ACTIVE_EXCEPTION_KEY)
            if not isinstance(error, BaseException):
                raise RuntimeError("Bare raise is only supported inside an exception handler")
            raise error
        error = make_exception_instance(
            await evaluate_expression_async(statement.exc, environment)
        )
        if statement.cause is not None:
            cause = await evaluate_expression_async(statement.cause, environment)
            if cause is None:
                raise error from None
            if not isinstance(cause, BaseException):
                raise TypeError("Exception causes must be exceptions")
            raise error from cause
        raise error

    if isinstance(statement, ast.With):
        with contextlib.ExitStack() as stack:
            for item in statement.items:
                manager = await evaluate_expression_async(item.context_expr, environment)
                if not isinstance(manager, ElementalFile):
                    raise TypeError("Only files can be used in a with statement")
                entered = stack.enter_context(manager)
                if item.optional_vars:
                    assign_target(item.optional_vars, entered, environment)
            await execute_async_statements(statement.body, environment)
        return

    if isinstance(statement, ast.AsyncWith):
        raise ValueError("async with statements are not supported")

    execute_statement(statement, environment)


async def run_elemental_async_function(
    statements: list[ast.stmt],
    environment: dict[str, object],
) -> object:
    try:
        await execute_async_statements(statements, environment)
    except ElementalReturn as result:
        return result.value
    return None


def function_scope_declarations(statements: list[ast.stmt]) -> tuple[set[str], set[str]]:
    visitor = ScopeDeclarationVisitor()
    for statement in statements:
        visitor.visit(statement)
    return visitor.global_names, visitor.nonlocal_names


def find_nonlocal_environment(
    environment: dict[str, object],
    name: str,
) -> dict[str, object]:
    parent = environment.get(PARENT_ENVIRONMENT_KEY)
    root = environment.get(ROOT_ENVIRONMENT_KEY)
    while isinstance(parent, dict) and parent is not root:
        if name in parent:
            return parent
        parent = parent.get(PARENT_ENVIRONMENT_KEY)
    raise NameError(f"No enclosing function defines '{name}'")


SAFE_MODULE_EXPORTS = {
    "math": {
        **{name: ElementalCallable(function) for name, function in MATH_FUNCTIONS.items()},
        **MATH_CONSTANTS,
    },
    "random": {
        "choice": ElementalCallable(random.choice),
        "randint": ElementalCallable(random.randint),
        "randrange": ElementalCallable(random.randrange),
        "random": ElementalCallable(random.random),
        "seed": ElementalCallable(random.seed),
        "uniform": ElementalCallable(random.uniform),
    },
    "statistics": {
        "mean": ElementalCallable(statistics.mean),
        "median": ElementalCallable(statistics.median),
        "mode": ElementalCallable(statistics.mode),
        "pstdev": ElementalCallable(statistics.pstdev),
        "pvariance": ElementalCallable(statistics.pvariance),
        "stdev": ElementalCallable(statistics.stdev),
        "variance": ElementalCallable(statistics.variance),
    },
    "json": {
        "dumps": ElementalCallable(json.dumps),
        "loads": ElementalCallable(json.loads),
    },
    "re": {
        "compile": ElementalCallable(re.compile),
        "escape": ElementalCallable(re.escape),
        "findall": ElementalCallable(re.findall),
        "fullmatch": ElementalCallable(re.fullmatch),
        "match": ElementalCallable(re.match),
        "search": ElementalCallable(re.search),
        "split": ElementalCallable(re.split),
        "sub": ElementalCallable(elemental_re_sub),
    },
    "datetime": {
        "date": ElementalCallable(datetime.date),
        "datetime": ElementalCallable(datetime.datetime),
        "timedelta": ElementalCallable(datetime.timedelta),
        "time": ElementalCallable(datetime.time),
        "timezone": ElementalCallable(datetime.timezone),
    },
    "itertools": {
        "chain": ElementalCallable(itertools.chain),
        "combinations": ElementalCallable(itertools.combinations),
        "count": ElementalCallable(itertools.count),
        "cycle": ElementalCallable(itertools.cycle),
        "dropwhile": ElementalCallable(
            lambda function, iterable: itertools.dropwhile(
                adapt_elemental_function(function),
                iterable,
            )
        ),
        "filterfalse": ElementalCallable(
            lambda function, iterable: itertools.filterfalse(
                adapt_elemental_function(function),
                iterable,
            )
        ),
        "islice": ElementalCallable(itertools.islice),
        "permutations": ElementalCallable(itertools.permutations),
        "product": ElementalCallable(itertools.product),
        "repeat": ElementalCallable(itertools.repeat),
        "starmap": ElementalCallable(
            lambda function, iterable: itertools.starmap(
                adapt_elemental_function(function),
                iterable,
            )
        ),
        "takewhile": ElementalCallable(
            lambda function, iterable: itertools.takewhile(
                adapt_elemental_function(function),
                iterable,
            )
        ),
        "zip_longest": ElementalCallable(itertools.zip_longest),
    },
    "functools": {
        "reduce": ElementalCallable(elemental_reduce),
    },
    "asyncio": {
        "create_task": ElementalCallable(asyncio.create_task),
        "gather": ElementalCallable(asyncio.gather),
        "run": ElementalCallable(asyncio.run),
        "sleep": ElementalCallable(asyncio.sleep),
        "wait_for": ElementalCallable(asyncio.wait_for),
    },
}


def load_elemental_module(name: str, environment: dict[str, object]) -> ElementalModule:
    if name in ("science", "calculator", "dave"):
        module = environment.get("science")
        if isinstance(module, ElementalModule):
            return module
        return ElementalModule(loader=load_science_exports)
    if name in SAFE_MODULE_EXPORTS:
        return ElementalModule(SAFE_MODULE_EXPORTS[name])
    if not name.isidentifier():
        raise ImportError("Elemental imports must use a module name")

    module_directory = environment.get(MODULE_DIRECTORY_KEY, Path.cwd())
    if not isinstance(module_directory, Path):
        raise TypeError("Invalid Elemental module directory")
    module_path = elemental_source_path(str(module_directory / name)).resolve()
    if not module_path.is_file():
        raise ModuleNotFoundError(f"No Elemental module named '{name}'")

    cache = environment.setdefault(MODULE_CACHE_KEY, {})
    if not isinstance(cache, dict):
        raise TypeError("Invalid Elemental module cache")
    if module_path in cache:
        module = cache[module_path]
        if not isinstance(module, ElementalModule):
            raise TypeError("Invalid cached Elemental module")
        return module

    module_environment: dict[str, object] = {
        MODULE_DIRECTORY_KEY: module_path.parent,
        MODULE_CACHE_KEY: cache,
    }
    module = ElementalModule(module_environment)
    cache[module_path] = module
    try:
        source = module_path.read_text(encoding="utf-8")
        execute_source(
            source,
            module_environment,
            raise_errors=True,
            filename=str(module_path),
        )
    except (Exception, KeyboardInterrupt, ElementalReturn, ElementalBreak, ElementalContinue):
        del cache[module_path]
        raise
    return module


def load_science_adapter() -> object:
    module_name = "_elemental_science_adapter"
    if module_name in sys.modules:
        return sys.modules[module_name]
    adapter_path = Path(__file__).with_name("science.py")
    spec = importlib.util.spec_from_file_location(module_name, adapter_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load Elemental's science adapter at {adapter_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        del sys.modules[module_name]
        raise
    return module


def load_science_exports() -> dict[str, object]:
    adapter = load_science_adapter()
    return adapter.load_scientific_exports()


def run_legacy_calculator() -> None:
    adapter = load_science_adapter()
    adapter.run_legacy_calculator()


def new_elemental_environment(
    module_directory: Path | None = None,
) -> dict[str, object]:
    environment: dict[str, object] = {
        "science": ElementalModule(loader=load_science_exports),
        MODULE_CACHE_KEY: {},
    }
    if module_directory is not None:
        environment[MODULE_DIRECTORY_KEY] = module_directory
    return environment


def evaluate_expression(expression: ast.expr, environment: dict[str, object]) -> object:
    if isinstance(expression, ast.Constant) and (
        type(expression.value) in (int, float, str, bool, bytes) or expression.value is None
    ):
        return expression.value

    if isinstance(expression, (ast.List, ast.Tuple, ast.Set)):
        values = []
        for item in expression.elts:
            if isinstance(item, ast.Starred):
                values.extend(evaluate_expression(item.value, environment))
            else:
                values.append(evaluate_expression(item, environment))
        if isinstance(expression, ast.List):
            return values
        if isinstance(expression, ast.Tuple):
            return tuple(values)
        return set(values)

    if isinstance(expression, ast.Dict):
        result = {}
        for key, value in zip(expression.keys, expression.values):
            if key is None:
                unpacked = evaluate_expression(value, environment)
                if not isinstance(unpacked, dict):
                    raise TypeError("Dictionary unpacking requires a dictionary")
                result.update(unpacked)
            else:
                result[evaluate_expression(key, environment)] = evaluate_expression(value, environment)
        return result

    if isinstance(expression, ast.Subscript):
        value = evaluate_expression(expression.value, environment)
        index = evaluate_index(expression.slice, environment)
        if type(value) not in (list, tuple, str, dict):
            raise TypeError("Only lists, tuples, strings, and dictionaries can be indexed")
        return value[index]

    if isinstance(expression, ast.JoinedStr):
        parts = []
        for value in expression.values:
            if isinstance(value, ast.Constant):
                parts.append(str(value.value))
            elif isinstance(value, ast.FormattedValue):
                formatted = evaluate_expression(value.value, environment)
                if value.conversion == ord("r"):
                    formatted = repr(formatted)
                elif value.conversion == ord("a"):
                    formatted = ascii(formatted)
                elif value.conversion not in (-1, ord("s")):
                    raise ValueError("Unsupported formatted-string conversion")
                elif value.conversion == ord("s"):
                    formatted = str(formatted)
                if value.format_spec:
                    format_spec = evaluate_expression(value.format_spec, environment)
                    formatted = format(formatted, format_spec)
                parts.append(str(formatted))
            else:
                raise ValueError("Unsupported formatted string")
        return "".join(parts)

    if isinstance(expression, ast.ListComp):
        return [
            evaluate_expression(expression.elt, scope)
            for scope in comprehension_scopes(expression.generators, environment)
        ]

    if isinstance(expression, ast.SetComp):
        return {
            evaluate_expression(expression.elt, scope)
            for scope in comprehension_scopes(expression.generators, environment)
        }

    if isinstance(expression, ast.DictComp):
        return {
            evaluate_expression(expression.key, scope): evaluate_expression(expression.value, scope)
            for scope in comprehension_scopes(expression.generators, environment)
        }

    if isinstance(expression, ast.GeneratorExp):
        return (
            evaluate_expression(expression.elt, scope)
            for scope in comprehension_scopes(expression.generators, environment)
        )

    if isinstance(expression, ast.Lambda):
        return ElementalFunction(expression, environment)

    if isinstance(expression, ast.Name):
        if expression.id.startswith("__elemental_"):
            raise NameError("Unknown variable")
        if expression.id in ("true", "True"):
            return True
        if expression.id in ("false", "False"):
            return False
        if expression.id in MATH_CONSTANTS:
            return MATH_CONSTANTS[expression.id]
        if expression.id in environment:
            return environment[expression.id]
        if expression.id in BUILTIN_FUNCTIONS:
            return ElementalCallable(BUILTIN_FUNCTIONS[expression.id])
        if expression.id in MATH_FUNCTIONS:
            return ElementalCallable(MATH_FUNCTIONS[expression.id])
        if expression.id in ELEMENTAL_EXCEPTIONS:
            return ElementalCallable(ELEMENTAL_EXCEPTIONS[expression.id])
        if expression.id == "print":
            return ElementalCallable(builtins.print)
        if expression.id == "input":
            return ElementalCallable(builtins.input)
        known_names = (
            set(environment)
            | set(BUILTIN_FUNCTIONS)
            | set(MATH_FUNCTIONS)
            | set(ELEMENTAL_EXCEPTIONS)
            | {"print", "input", *MATH_CONSTANTS}
        )
        suggestion = difflib.get_close_matches(expression.id, known_names, n=1, cutoff=0.72)
        message = f"Unknown variable '{expression.id}'"
        if suggestion:
            message += f". Did you mean '{suggestion[0]}'?"
        raise NameError(message)

    if isinstance(expression, ast.Attribute):
        value = evaluate_expression(expression.value, environment)
        return element_attribute(value, expression.attr)

    if isinstance(expression, ast.BinOp) and type(expression.op) in BINARY_OPERATORS:
        left = evaluate_expression(expression.left, environment)
        right = evaluate_expression(expression.right, environment)
        if isinstance(expression.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Exponent is too large")
        return BINARY_OPERATORS[type(expression.op)](left, right)

    if isinstance(expression, ast.UnaryOp) and type(expression.op) in UNARY_OPERATORS:
        value = evaluate_expression(expression.operand, environment)
        return UNARY_OPERATORS[type(expression.op)](value)

    if isinstance(expression, ast.BoolOp):
        result = evaluate_expression(expression.values[0], environment)
        for value in expression.values[1:]:
            if isinstance(expression.op, ast.And) and not result:
                return result
            if isinstance(expression.op, ast.Or) and result:
                return result
            result = evaluate_expression(value, environment)
        return result

    if isinstance(expression, ast.Compare):
        left = evaluate_expression(expression.left, environment)
        for operation, comparator in zip(expression.ops, expression.comparators):
            right = evaluate_expression(comparator, environment)
            comparison = COMPARISON_OPERATORS.get(type(operation))
            if comparison is None or not comparison(left, right):
                return False
            left = right
        return True

    if isinstance(expression, ast.IfExp):
        branch = expression.body if evaluate_expression(expression.test, environment) else expression.orelse
        return evaluate_expression(branch, environment)

    if isinstance(expression, ast.Call):
        arguments = []
        for argument in expression.args:
            if isinstance(argument, ast.Starred):
                arguments.extend(evaluate_expression(argument.value, environment))
            else:
                arguments.append(evaluate_expression(argument, environment))
        keywords: dict[str, object] = {}
        for keyword in expression.keywords:
            value = evaluate_expression(keyword.value, environment)
            if keyword.arg is None:
                if not isinstance(value, dict) or not all(
                    isinstance(name, str) for name in value
                ):
                    raise TypeError("Keyword unpacking requires a string-keyed dictionary")
                for name, item in value.items():
                    if name in keywords:
                        raise TypeError(f"Multiple values for keyword argument '{name}'")
                    keywords[name] = item
            else:
                if keyword.arg in keywords:
                    raise TypeError(f"Multiple values for keyword argument '{keyword.arg}'")
                keywords[keyword.arg] = value
        if isinstance(expression.func, ast.Name):
            name = expression.func.id
            if name in environment:
                function = environment[name]
                if isinstance(function, ElementalClass):
                    return function.instantiate(arguments, keywords)
                if isinstance(function, ElementalExceptionType):
                    if keywords:
                        raise TypeError("Exception constructors do not accept keyword arguments")
                    return function.instantiate(arguments)
                if isinstance(function, (ElementalFunction, ElementalCallable)):
                    return call_elemental_function(function, arguments, keywords)
                raise TypeError(f"'{name}' is not callable")
            if name == "print":
                builtins.print(*arguments, **keywords)
                return None
            if name == "help":
                if len(arguments) > 1 or len(keywords) > 1 or (
                    keywords and "topic" not in keywords
                ) or (arguments and keywords):
                    raise TypeError("help accepts one optional topic")
                topic = arguments[0] if arguments else keywords.get("topic")
                show_help(topic, environment)
                return None
            if name == "super" and name not in environment:
                if not arguments and not keywords:
                    class_definition = environment.get(CURRENT_CLASS_KEY)
                    instance = environment.get("self")
                elif len(arguments) == 2 and not keywords:
                    class_definition, instance = arguments
                else:
                    raise TypeError("super accepts either no arguments or a class and instance")
                if not isinstance(class_definition, ElementalClass) or not isinstance(
                    instance,
                    ElementalInstance,
                ):
                    raise TypeError("super must be called from an instance method")
                return ElementalSuper(class_definition, instance)
            if name == "input":
                if keywords or len(arguments) > 1 or (arguments and not isinstance(arguments[0], str)):
                    raise ValueError("input accepts an optional string prompt")
                return builtins.input(arguments[0] if arguments else "")
            if name in ELEMENTAL_EXCEPTIONS:
                if keywords:
                    raise ValueError("Exception constructors do not accept keyword arguments")
                return ELEMENTAL_EXCEPTIONS[name](*arguments)
            if name in BUILTIN_FUNCTIONS:
                return BUILTIN_FUNCTIONS[name](*arguments, **keywords)
            if name in MATH_FUNCTIONS:
                return MATH_FUNCTIONS[name](*arguments, **keywords)
            return evaluate_expression(expression.func, environment)
        else:
            function = evaluate_expression(expression.func, environment)
            if isinstance(function, ElementalClass):
                return function.instantiate(arguments, keywords)
            if isinstance(function, ElementalExceptionType):
                if keywords:
                    raise TypeError("Exception constructors do not accept keyword arguments")
                return function.instantiate(arguments)
            if isinstance(function, (ElementalCallable, ElementalFunction)):
                return call_elemental_function(function, arguments, keywords)

    raise ValueError("Unsupported expression")


def match_pattern(
    pattern: ast.pattern,
    value: object,
    environment: dict[str, object],
) -> dict[str, object] | None:
    if isinstance(pattern, ast.MatchAs):
        captures = (
            match_pattern(pattern.pattern, value, environment)
            if pattern.pattern is not None
            else {}
        )
        if captures is None:
            return None
        if pattern.name and pattern.name != "_":
            captures[pattern.name] = value
        return captures

    if isinstance(pattern, ast.MatchValue):
        return {} if value == evaluate_expression(pattern.value, environment) else None

    if isinstance(pattern, ast.MatchSingleton):
        return {} if value is pattern.value else None

    if isinstance(pattern, ast.MatchOr):
        for alternative in pattern.patterns:
            captures = match_pattern(alternative, value, environment)
            if captures is not None:
                return captures
        return None

    if isinstance(pattern, ast.MatchSequence):
        if not isinstance(value, (list, tuple)):
            return None
        star_positions = [
            index
            for index, item in enumerate(pattern.patterns)
            if isinstance(item, ast.MatchStar)
        ]
        if len(star_positions) > 1:
            raise ValueError("A sequence pattern can contain only one starred pattern")
        if star_positions:
            star = star_positions[0]
            fixed_count = len(pattern.patterns) - 1
            if len(value) < fixed_count:
                return None
            values = (
                list(value[:star])
                + [list(value[star:len(value) - (fixed_count - star)])]
                + list(value[len(value) - (fixed_count - star):])
            )
        elif len(pattern.patterns) == len(value):
            values = list(value)
        else:
            return None
        captures: dict[str, object] = {}
        for item, item_value in zip(pattern.patterns, values):
            if isinstance(item, ast.MatchStar):
                item_captures = (
                    {item.name: item_value}
                    if item.name and item.name != "_"
                    else {}
                )
            else:
                item_captures = match_pattern(item, item_value, environment)
            if item_captures is None:
                return None
            captures.update(item_captures)
        return captures

    if isinstance(pattern, ast.MatchMapping):
        if not isinstance(value, dict):
            return None
        keys = [evaluate_expression(key, environment) for key in pattern.keys]
        if len(keys) != len(set(keys)):
            raise ValueError("A mapping pattern cannot repeat a key")
        captures: dict[str, object] = {}
        for key, item_pattern in zip(keys, pattern.patterns):
            if key not in value:
                return None
            item_captures = match_pattern(item_pattern, value[key], environment)
            if item_captures is None:
                return None
            captures.update(item_captures)
        if pattern.rest and pattern.rest != "_":
            captures[pattern.rest] = {
                key: item for key, item in value.items() if key not in keys
            }
        return captures

    if isinstance(pattern, ast.MatchClass):
        class_value = evaluate_expression(pattern.cls, environment)
        if isinstance(class_value, ElementalClass):
            if not isinstance(value, ElementalInstance) or not any(
                base is class_value for base in value.class_definition.mro
            ):
                return None
            try:
                initializer = class_value.lookup("__init__")
            except AttributeError:
                initializer = None
            positional_names = (
                initializer.parameters[1:]
                if isinstance(initializer, ElementalFunction)
                else []
            )
            get_attribute = lambda name: (
                value.attributes[name]
                if name in value.attributes
                else class_value.lookup(name)
            )
        elif isinstance(class_value, ElementalExceptionType):
            if not isinstance(value, ElementalExceptionValue) or not exception_type_is_subclass(
                value.exception_type,
                class_value,
            ):
                return None
            positional_names = ["args"]
            get_attribute = lambda name: value.args if name == "args" else _raise_attribute(name)
        elif isinstance(class_value, ElementalCallable) and isinstance(
            class_value.function,
            type,
        ):
            if not elemental_isinstance(value, class_value.function):
                return None
            positional_names = ["args"] if issubclass(
                class_value.function,
                BaseException,
            ) else []
            get_attribute = lambda name: getattr(value, name) if name == "args" else _raise_attribute(name)
        else:
            return None

        if len(pattern.patterns) > len(positional_names):
            raise TypeError("Too many positional patterns for this class")
        names = positional_names[:len(pattern.patterns)] + [
            keyword.arg for keyword in pattern.kwd_attrs
        ]
        if len(names) != len(set(names)):
            raise TypeError("A class pattern cannot match the same attribute twice")
        captures = {}
        for name, item_pattern in zip(names, pattern.patterns + pattern.kwd_patterns):
            try:
                attribute = get_attribute(name)
            except (AttributeError, ValueError):
                return None
            item_captures = match_pattern(item_pattern, attribute, environment)
            if item_captures is None:
                return None
            captures.update(item_captures)
        return captures

    if isinstance(pattern, ast.MatchStar):
        raise ValueError("A starred pattern can only appear inside a sequence pattern")

    raise ValueError("Unsupported match pattern")


def _raise_attribute(name: str) -> object:
    raise AttributeError(f"No matchable attribute named '{name}'")


def execute_match(statement: ast.Match, environment: dict[str, object]) -> None:
    subject = evaluate_expression(statement.subject, environment)
    for case in statement.cases:
        captures = match_pattern(case.pattern, subject, environment)
        if captures is None:
            continue
        previous = bind_pattern_captures(captures, environment)
        if case.guard is not None and not evaluate_expression(case.guard, environment):
            restore_pattern_captures(previous)
            continue
        execute_statements(case.body, environment)
        return


def bind_pattern_captures(
    captures: dict[str, object],
    environment: dict[str, object],
) -> dict[str, list[tuple[dict[str, object], object]]]:
    previous: dict[str, list[tuple[dict[str, object], object]]] = {}
    for name, value in captures.items():
        if name.startswith("__elemental_"):
            raise ValueError("Reserved names cannot be assigned")
        targets = [environment]
        if name in environment.get(GLOBAL_NAMES_KEY, set()):
            targets.append(environment[ROOT_ENVIRONMENT_KEY])
        elif name in environment.get(NONLOCAL_NAMES_KEY, set()):
            targets.append(find_nonlocal_environment(environment, name))
        previous[name] = [
            (target, target.get(name, ...))
            for target in targets
        ]
        assign_target(ast.Name(id=name, ctx=ast.Store()), value, environment)
    return previous


def restore_pattern_captures(
    previous: dict[str, list[tuple[dict[str, object], object]]],
) -> None:
    for name, bindings in previous.items():
        for environment, value in bindings:
            if value is ...:
                environment.pop(name, None)
            else:
                environment[name] = value


def execute_statement(statement: ast.stmt, environment: dict[str, object]) -> None:
    if isinstance(statement, ast.Expr):
        result = evaluate_expression(statement.value, environment)
        if result is not None:
            builtins.print(result)
        return

    if isinstance(statement, ast.Import):
        for alias in statement.names:
            if (alias.asname or alias.name).startswith("__elemental_"):
                raise ValueError("Reserved names cannot be imported")
            module = load_elemental_module(alias.name, environment)
            environment[alias.asname or alias.name] = module
        return

    if isinstance(statement, ast.ImportFrom):
        if statement.level or statement.module is None:
            raise ValueError("Relative imports are not supported")
        exports = load_elemental_module(statement.module, environment).exports
        for alias in statement.names:
            bound_name = alias.asname or alias.name
            if alias.name == "*":
                environment.update({
                    name: elemental_module_export(value)
                    for name, value in exports.items()
                    if not name.startswith("__elemental_")
                })
            elif alias.name.startswith("__elemental_") or bound_name.startswith("__elemental_"):
                raise ValueError("Reserved names cannot be imported")
            elif alias.name in exports:
                environment[bound_name] = elemental_module_export(exports[alias.name])
            else:
                raise ValueError("Name is not available from this module")
        return

    if isinstance(statement, ast.Assign):
        value = evaluate_expression(statement.value, environment)
        for target in statement.targets:
            assign_target(target, value, environment)
        return

    if isinstance(statement, ast.AugAssign):
        operation = BINARY_OPERATORS.get(type(statement.op))
        if operation is None:
            raise ValueError("Unsupported assignment")
        value = evaluate_expression(statement.value, environment)
        current = evaluate_expression(statement.target, environment)
        assign_target(statement.target, operation(current, value), environment)
        return

    if isinstance(statement, ast.If):
        branch = statement.body if evaluate_expression(statement.test, environment) else statement.orelse
        execute_statements(branch, environment)
        return

    if isinstance(statement, ast.Match):
        execute_match(statement, environment)
        return

    if isinstance(statement, ast.While):
        completed = True
        while evaluate_expression(statement.test, environment):
            try:
                execute_statements(statement.body, environment)
            except ElementalBreak:
                completed = False
                break
            except ElementalContinue:
                continue
        if completed:
            execute_statements(statement.orelse, environment)
        return

    if isinstance(statement, ast.For):
        if statement.type_comment is not None:
            raise ValueError("Type comments are not supported")
        completed = True
        iterable = evaluate_expression(statement.iter, environment)
        try:
            iterator = iter(iterable)
        except TypeError as error:
            raise TypeError("A for loop requires an iterable value") from error
        for value in iterator:
            assign_target(statement.target, value, environment)
            try:
                execute_statements(statement.body, environment)
            except ElementalBreak:
                completed = False
                break
            except ElementalContinue:
                continue
        if completed:
            execute_statements(statement.orelse, environment)
        return

    if isinstance(statement, ast.FunctionDef):
        if statement.name.startswith("__elemental_"):
            raise ValueError("Reserved names cannot be defined")
        function = apply_decorators(
            ElementalFunction(statement, environment),
            statement.decorator_list,
            environment,
        )
        assign_target(ast.Name(id=statement.name, ctx=ast.Store()), function, environment)
        return

    if isinstance(statement, ast.AsyncFunctionDef):
        if statement.name.startswith("__elemental_"):
            raise ValueError("Reserved names cannot be defined")
        function = apply_decorators(
            ElementalFunction(statement, environment),
            statement.decorator_list,
            environment,
        )
        assign_target(ast.Name(id=statement.name, ctx=ast.Store()), function, environment)
        return

    if isinstance(statement, ast.ClassDef):
        if statement.keywords:
            raise ValueError("Metaclasses are not supported")
        bases = []
        for base_expression in statement.bases:
            evaluated_base = evaluate_expression(base_expression, environment)
            if (
                isinstance(evaluated_base, ElementalCallable)
                and isinstance(evaluated_base.function, type)
                and issubclass(evaluated_base.function, BaseException)
            ):
                evaluated_base = evaluated_base.function
            if not isinstance(
                evaluated_base,
                (ElementalClass, ElementalExceptionType, type),
            ) or isinstance(evaluated_base, type) and not issubclass(
                evaluated_base,
                BaseException,
            ):
                raise TypeError("A class can only inherit from another Elemental class")
            if evaluated_base in bases:
                raise TypeError("A class cannot inherit from the same base more than once")
            bases.append(evaluated_base)

        if bases and all(
            isinstance(base, ElementalExceptionType)
            or isinstance(base, type) and issubclass(base, BaseException)
            for base in bases
        ):
            if len(bases) != 1:
                raise TypeError("Custom exception classes support one base exception")
            if statement.name.startswith("__elemental_"):
                raise ValueError("Reserved names cannot be defined")
            if any(
                not isinstance(item, (ast.Pass,))
                and not (
                    isinstance(item, ast.Expr)
                    and isinstance(item.value, ast.Constant)
                    and isinstance(item.value.value, str)
                )
                for item in statement.body
            ):
                raise ValueError("Custom exception classes may only contain pass and a docstring")
            exception_base = bases[0]
            exception_type = apply_decorators(
                ElementalExceptionType(statement.name, exception_base),
                statement.decorator_list,
                environment,
            )
            assign_target(
                ast.Name(id=statement.name, ctx=ast.Store()),
                exception_type,
                environment,
            )
            return
        if any(
            isinstance(base, (ElementalExceptionType, type))
            and (
                isinstance(base, ElementalExceptionType)
                or issubclass(base, BaseException)
            )
            for base in bases
        ):
            raise TypeError("Exception classes can only inherit from exception classes")

        class_environment = environment.copy()
        attributes: dict[str, object] = {}
        for item in statement.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                attributes[item.name] = apply_decorators(
                    ElementalFunction(item, environment),
                    item.decorator_list,
                    class_environment,
                )
            elif isinstance(item, ast.Assign):
                if not all(isinstance(target, ast.Name) for target in item.targets):
                    raise ValueError("Class attributes need simple names")
                value = evaluate_expression(item.value, class_environment)
                for target in item.targets:
                    if target.id.startswith("__") and target.id != "__init__":
                        raise ValueError("Reserved class attributes cannot be defined")
                    attributes[target.id] = value
                    class_environment[target.id] = value
            elif isinstance(item, ast.Pass) or (
                isinstance(item, ast.Expr)
                and isinstance(item.value, ast.Constant)
                and isinstance(item.value.value, str)
            ):
                continue
            else:
                raise ValueError("Classes may contain methods and simple class attributes")
        if statement.name.startswith("__elemental_"):
            raise ValueError("Reserved names cannot be defined")
        class_definition = ElementalClass(statement.name, attributes, tuple(bases))
        for member in attributes.values():
            if isinstance(member, ElementalFunction):
                member.defining_class = class_definition
        class_definition = apply_decorators(
            class_definition,
            statement.decorator_list,
            environment,
        )
        assign_target(
            ast.Name(id=statement.name, ctx=ast.Store()),
            class_definition,
            environment,
        )
        return

    if isinstance(statement, (ast.Global, ast.Nonlocal)):
        if GLOBAL_NAMES_KEY not in environment:
            raise SyntaxError("global and nonlocal are only valid inside functions")
        return

    if isinstance(statement, ast.Return):
        value = evaluate_expression(statement.value, environment) if statement.value else None
        raise ElementalReturn(value)

    if isinstance(statement, ast.Try):
        try:
            execute_statements(statement.body, environment)
        except BaseException as error:
            if is_elemental_control(error):
                raise
            handler_types = [
                resolve_exception_type(handler.type, environment)
                for handler in statement.handlers
            ]
            handler = next(
                (
                    (item, expected)
                    for item, expected in zip(statement.handlers, handler_types)
                    if exception_matches(error, expected)
                ),
                None,
            )
            if handler is None:
                raise
            handler, _ = handler
            previous_exception = environment.get(ACTIVE_EXCEPTION_KEY)
            environment[ACTIVE_EXCEPTION_KEY] = error
            try:
                if handler.name:
                    if handler.name.startswith("__elemental_"):
                        raise ValueError("Reserved names cannot be assigned")
                    environment[handler.name] = error
                execute_statements(handler.body, environment)
            finally:
                if previous_exception is None:
                    environment.pop(ACTIVE_EXCEPTION_KEY, None)
                else:
                    environment[ACTIVE_EXCEPTION_KEY] = previous_exception
        else:
            execute_statements(statement.orelse, environment)
        finally:
            execute_statements(statement.finalbody, environment)
        return

    if isinstance(statement, ast.Raise):
        if statement.exc is None:
            error = environment.get(ACTIVE_EXCEPTION_KEY)
            if not isinstance(error, BaseException):
                raise RuntimeError("Bare raise is only supported inside an exception handler")
            raise error
        error = make_exception_instance(evaluate_expression(statement.exc, environment))
        if statement.cause is not None:
            cause = evaluate_expression(statement.cause, environment)
            if cause is None:
                raise error from None
            if not isinstance(cause, BaseException):
                raise TypeError("Exception causes must be exceptions")
            raise error from cause
        raise error

    if isinstance(statement, ast.Assert):
        if not evaluate_expression(statement.test, environment):
            message = evaluate_expression(statement.msg, environment) if statement.msg else "Assertion failed"
            raise AssertionError(message)
        return

    if isinstance(statement, ast.With):
        with contextlib.ExitStack() as stack:
            for item in statement.items:
                manager = evaluate_expression(item.context_expr, environment)
                if not isinstance(manager, ElementalFile):
                    raise TypeError("Only files can be used in a with statement")
                entered = stack.enter_context(manager)
                if item.optional_vars:
                    assign_target(item.optional_vars, entered, environment)
            execute_statements(statement.body, environment)
        return

    if isinstance(statement, ast.Break):
        raise ElementalBreak()

    if isinstance(statement, ast.Continue):
        raise ElementalContinue()

    if isinstance(statement, ast.Pass):
        return

    if isinstance(statement, ast.Delete):
        for target in statement.targets:
            if isinstance(target, ast.Name):
                if target.id.startswith("__elemental_"):
                    raise ValueError("Reserved names cannot be deleted")
                target_environment = environment
                if target.id in environment.get(GLOBAL_NAMES_KEY, set()):
                    target_environment = environment[ROOT_ENVIRONMENT_KEY]
                elif target.id in environment.get(NONLOCAL_NAMES_KEY, set()):
                    target_environment = find_nonlocal_environment(environment, target.id)
                if target.id not in target_environment:
                    raise NameError(f"Unknown variable '{target.id}'")
                del target_environment[target.id]
                environment.pop(target.id, None)
            elif isinstance(target, ast.Subscript):
                container = evaluate_expression(target.value, environment)
                index = evaluate_index(target.slice, environment)
                if type(container) not in (list, dict):
                    raise TypeError("Only list and dictionary items can be deleted")
                del container[index]
            elif isinstance(target, ast.Attribute):
                instance = evaluate_expression(target.value, environment)
                if not isinstance(instance, ElementalInstance) or target.attr not in instance.attributes:
                    raise AttributeError(f"No instance attribute named '{target.attr}'")
                del instance.attributes[target.attr]
            else:
                raise ValueError("Unsupported delete target")
        return

    raise ValueError("Unsupported statement")


def comprehension_scopes(
    generators: list[ast.comprehension],
    environment: dict[str, object],
) -> Iterator[dict[str, object]]:
    if not generators:
        yield environment
        return

    generator = generators[0]
    if generator.is_async:
        raise ValueError("Asynchronous comprehensions are not supported")
    iterable = evaluate_expression(generator.iter, environment)
    for value in iterable:
        scope = environment.copy()
        assign_target(generator.target, value, scope)
        if all(evaluate_expression(condition, scope) for condition in generator.ifs):
            yield from comprehension_scopes(generators[1:], scope)


def assign_target(target: ast.expr, value: object, environment: dict[str, object]) -> None:
    if isinstance(target, ast.Name):
        if target.id.startswith("__elemental_"):
            raise ValueError("Reserved names cannot be assigned")
        environment[target.id] = value
        if target.id in environment.get(GLOBAL_NAMES_KEY, set()):
            environment[ROOT_ENVIRONMENT_KEY][target.id] = value
        elif target.id in environment.get(NONLOCAL_NAMES_KEY, set()):
            find_nonlocal_environment(environment, target.id)[target.id] = value
        return
    if isinstance(target, ast.Subscript):
        container = evaluate_expression(target.value, environment)
        index = evaluate_index(target.slice, environment)
        if type(container) not in (list, dict):
            raise TypeError("Only list and dictionary items can be assigned")
        container[index] = value
        return
    if isinstance(target, ast.Attribute):
        instance = evaluate_expression(target.value, environment)
        if not isinstance(instance, ElementalInstance) or target.attr.startswith("__"):
            raise ValueError("Only Elemental object attributes can be assigned")
        instance.attributes[target.attr] = value
        return
    if isinstance(target, (ast.Tuple, ast.List)):
        if not isinstance(value, (tuple, list)):
            raise ValueError("Unpacking requires an iterable value")
        starred_targets = [
            index for index, item in enumerate(target.elts) if isinstance(item, ast.Starred)
        ]
        if len(starred_targets) > 1:
            raise ValueError("Unpacking supports only one starred target")
        if starred_targets:
            starred_index = starred_targets[0]
            remaining = len(target.elts) - 1
            if len(value) < remaining:
                raise ValueError("Not enough values to unpack")
            assigned_values = (
                list(value[:starred_index])
                + [list(value[starred_index:len(value) - remaining + starred_index])]
                + list(value[len(value) - remaining + starred_index:])
            )
        elif len(target.elts) == len(value):
            assigned_values = list(value)
        else:
            raise ValueError("Unpacking requires the same number of values")
        for item, item_value in zip(target.elts, assigned_values):
            if isinstance(item, ast.Starred):
                item = item.value
            assign_target(item, item_value, environment)
        return
    raise ValueError("Unsupported assignment target")


def execute_statements(statements: list[ast.stmt], environment: dict[str, object]) -> None:
    for statement in statements:
        try:
            execute_statement(statement, environment)
        except Exception as error:
            if not getattr(error, "elemental_line", None):
                error.elemental_line = statement.lineno
            if getattr(error, "elemental_column", None) is None:
                error.elemental_column = statement.col_offset
            raise


def display_error(
    error: Exception,
    source: str,
    filename: str | None,
    line_number: int | None,
) -> None:
    hint = None
    if isinstance(error, SyntaxError):
        message = error.msg or "Check the syntax near this line."
        if "expected ':'" in message:
            hint = "Add a colon (:) at the end of the block header."
        elif "expected an indented block" in message:
            hint = "Add a line inside this block and indent it."
        elif "unexpected indent" in message:
            hint = "Remove extra spaces or align this line with its block."
        elif "unindent does not match" in message:
            hint = "Use consistent indentation (four spaces are recommended)."
        elif "was never closed" in message:
            hint = "Check that every opening bracket, parenthesis, and quote is closed."
        elif "unterminated string" in message:
            hint = "Add the missing closing quote to this string."
        elif message == "invalid syntax":
            hint = "Check for a missing colon, unmatched bracket, or misspelled keyword."
    elif isinstance(error, ZeroDivisionError):
        message = "Cannot divide by zero."
    elif isinstance(error, NameError):
        message = str(error) or "That name has not been defined."
    elif isinstance(error, IndexError):
        message = "That index is outside the collection."
    elif isinstance(error, KeyError):
        message = "That key does not exist in the dictionary."
    elif isinstance(error, FileNotFoundError):
        message = f"Could not find the file: {error.filename}"
    elif isinstance(error, AttributeError):
        message = str(error)
    elif isinstance(error, ValueError):
        message = str(error)
        if message == "Unsupported expression":
            message = "This expression is not supported yet."
        elif message == "Unsupported statement":
            message = "This statement is not supported yet."
    elif isinstance(error, TypeError):
        message = str(error)
    else:
        message = str(error) or type(error).__name__

    category = "Syntax error" if isinstance(error, SyntaxError) else "Runtime error"
    location = f" in {filename}" if filename else ""
    if line_number is not None:
        location += f", line {line_number}"
    rich_print(f"[red]{category}{escape(location)}: {escape(message)}[/red]")
    if hint:
        rich_print(f"[yellow]Hint: {escape(hint)}[/yellow]")

    lines = source.splitlines()
    if line_number is not None and 1 <= line_number <= len(lines):
        line = lines[line_number - 1]
        rich_print(f"[dim]{line_number:>4} |[/dim] {escape(line)}")
        if isinstance(error, SyntaxError) and error.offset:
            column = error.offset - 1
        else:
            column = getattr(error, "elemental_column", None)
            if column is not None:
                column = len(line.encode("utf-8")[:column].decode("utf-8", errors="ignore"))
        if column is not None:
            rich_print(f"[dim]     |[/dim] {' ' * column}[red]^[/red]")


def execute_source(
    source: str,
    environment: dict[str, object],
    *,
    raise_errors: bool = False,
    filename: str | None = None,
) -> bool:
    try:
        normalized_lines = []
        for line in source.splitlines():
            indent = line[:len(line) - len(line.lstrip(" \t"))]
            column = 0
            for character in indent:
                column = ((column // 4) + 1) * 4 if character == "\t" else column + 1
            normalized_lines.append(" " * column + line[len(indent):])
        program = ast.parse("\n".join(normalized_lines), mode="exec")
    except SyntaxError as error:
        if raise_errors:
            error.elemental_source = source
            error.elemental_filename = filename
            raise
        display_error(error, source, filename, error.lineno)
        return False

    try:
        execute_statements(program.body, environment)
    except (ElementalReturn, ElementalBreak, ElementalContinue):
        if raise_errors:
            raise
        display_error(
            SyntaxError("Use return, break, or continue only in the correct context."),
            source,
            filename,
            None,
        )
        return False
    except Exception as error:
        if raise_errors:
            if not getattr(error, "elemental_source", None):
                error.elemental_source = source
                error.elemental_filename = filename
            raise
        display_error(
            error,
            getattr(error, "elemental_source", source),
            getattr(error, "elemental_filename", filename),
            getattr(error, "elemental_line", None),
        )
        return False
    except KeyboardInterrupt:
        if raise_errors:
            raise
        rich_print("\n[yellow]Interrupted[/yellow]")
        return False
    return True


def show_help(topic: object = None, environment: dict[str, object] | None = None) -> None:
    if topic is not None:
        if not isinstance(topic, str):
            builtins.print("Choose a topic name, like help(\"range\") or help(\"classes\").")
            return
        normalized_topic = topic.lower()
        topics = {
            "for": "Use for item in iterable: to repeat once for each item. "
                   "range(stop) and range(start, stop, step) create number sequences.",
            "loops": "Use for item in iterable: to visit items, or while condition: "
                     "to repeat until a condition becomes false. break exits; continue skips.",
            "functions": "Define reusable code with def name(required, optional=default, "
                         "*extra, keyword_only, **options):. Use return to send back a value. "
                         "Functions also support lambda expressions, closures, decorators, "
                         "generators with yield, and async def functions with await.",
            "classes": "Define a class with class Name: and initialize objects in "
                       "def __init__(self, ...):. Methods receive self automatically. "
                       "Multiple inheritance uses Python-style method resolution order; "
                       "use super() to call the next method.",
            "files": "Use with open(\"file.txt\", \"r\") as file: to read, or mode \"w\" "
                     "to write. Modes \"rb\" and \"wb\" read and write bytes.",
            "imports": "Import a safe standard module (json, re, datetime, itertools, "
                       "functools, asyncio, math, random, statistics) or a nearby .el file.",
            "errors": "Use try/except to handle expected failures, including custom exception "
                      "classes. Bind the exception with 'as error', re-raise with bare raise, "
                      "chain errors with raise NewError(...) from error, and use assert.",
            "exceptions": "Define custom exceptions with class DataError(ValueError): pass. "
                           "except ... as error binds the exception object; bare raise re-raises "
                           "it, and raise NewError(...) from error preserves the cause. "
                           "Custom exception classes support one base exception.",
            "match": "Use match value: with case patterns for literals, names, sequences, "
                     "mappings, classes, alternatives (|), and guards (if condition). "
                     "case _ matches anything.",
            "patterns": "Use match value: with case patterns for literals, names, sequences, "
                        "mappings, classes, alternatives (|), and guards (if condition). "
                        "case _ matches anything.",
            "async": "Define async def functions and await async calls. Import asyncio and "
                     "start a top-level coroutine with asyncio.run(main()). Elemental provides "
                     "asyncio.sleep, gather, create_task, and wait_for. async for, async with, "
                     "and async comprehensions are not supported yet.",
            "units": "Create a physical quantity with quantity(value, unit), for example "
                     "distance = quantity(1500, \"m\"). Convert explicitly with "
                     "distance.to(\"km\"). Addition and comparison require compatible dimensions.",
            "quantity": "quantity(value, unit) creates an explicit physical measurement. "
                        "Supported units include m, km, cm, mm, s, min, h, kg, g, Hz, N, Pa, "
                        "J, W, L, mL, m/s, km/h, and m/s^2. Use .to(unit) to convert.",
            "help": "Use help() for the language guide, help(\"range\") for a built-in, "
                    "help(\"json\") for module exports, or help(\"units\") for measurements.",
        }
        if normalized_topic in topics:
            builtins.print(topics[normalized_topic])
            return
        if normalized_topic in BUILTIN_FUNCTIONS:
            descriptions = {
                "range": "range(stop) or range(start, stop, step) makes an integer sequence.",
                "enumerate": "enumerate(items) yields (index, item) pairs.",
                "zip": "zip(a, b, ...) yields tuples pairing items from each iterable.",
                "open": "open(path, mode=\"r\", encoding=\"utf-8\") opens a text or binary file.",
                "sorted": "sorted(items, key=None, reverse=False) returns a new sorted list.",
                "map": "map(function, items) lazily applies a function to each item.",
                "filter": "filter(function, items) lazily keeps items for which function is true.",
                "quantity": "quantity(value, unit) creates a unit-aware measurement.",
                "help": topics["help"],
            }
            builtins.print(descriptions.get(
                normalized_topic,
                f"{normalized_topic} is a built-in function. Use help() for language examples.",
            ))
            return
        if normalized_topic in MATH_FUNCTIONS:
            builtins.print(
                f"{normalized_topic} is a math function. "
                "Use help(\"math\") to list the supported math module functions."
            )
            return
        exception_name = next(
            (
                name
                for name in ELEMENTAL_EXCEPTIONS
                if name.lower() == normalized_topic
            ),
            None,
        )
        if exception_name is not None:
            builtins.print(
                f"{exception_name} is a built-in exception type. "
                "Use it with raise or in an except clause."
            )
            return
        if normalized_topic in SAFE_MODULE_EXPORTS:
            exports = ", ".join(sorted(SAFE_MODULE_EXPORTS[normalized_topic]))
            builtins.print(f"{normalized_topic} module exports: {exports}")
            return
        if normalized_topic in ("science", "calculator", "dave"):
            builtins.print(
                "The science module exposes the Dave scientific calculator functions. "
                "Use import science, then call science.function_name(...)."
            )
            return
        value = environment.get(topic) if environment else None
        if isinstance(value, ElementalFunction):
            parameters = ", ".join(value.parameters + value.keyword_only)
            builtins.print(f"Function {topic}({parameters})")
            return
        if isinstance(value, ElementalClass):
            members = ", ".join(sorted(value.attributes))
            builtins.print(f"Class {topic}. Members: {members or 'none'}")
            return
        if isinstance(value, ElementalExceptionType):
            builtins.print(f"Exception class {topic}")
            return
        if isinstance(value, ElementalModule):
            exports = ", ".join(sorted(
                name for name in value.exports if not name.startswith("__elemental_")
            ))
            builtins.print(f"Module {topic} exports: {exports or 'none'}")
            return
        known_topics = (
            set(BUILTIN_FUNCTIONS)
            | set(MATH_FUNCTIONS)
            | set(SAFE_MODULE_EXPORTS)
            | {"science", "calculator", "dave"}
            | set(ELEMENTAL_EXCEPTIONS)
            | set(topics)
            | (set(environment) if environment else set())
        )
        suggestions = difflib.get_close_matches(topic, known_topics, n=3, cutoff=0.55)
        message = f"No help available for '{topic}'."
        if suggestions:
            message += f" Try: {', '.join(suggestions)}."
        builtins.print(message)
        return

    builtins.print(
        """Elemental Help

Run `dave calculator` to open the full Dave scientific calculator.
At the prompt, type `dave` to open it. Use `import science` to call its functions.

Expressions and math
    2 + 2                 Evaluate an expression
    print(sqrt(25))       Print a value; math includes sqrt, sin, cos, log, and more
    distance = quantity(1500, "m")  Create a measurement with an explicit unit
    print(distance.to("km"))         Convert explicitly; incompatible units are rejected
    Triple quotes make multiline strings; \\n adds a newline inside a string
    Operators: + - * / // % **, comparisons: == != < <= > >=
    Logic: true, false, and, or, not

Variables and input
    score = 10            Create or update a variable
    name = input("Name? ")  Read text from the user
    age = int(input("Age? "))  Convert input with int(), float(), or str()

Conditions and loops
    if score >= 10:
            print("Ready")
    else:
            print("Keep going")
    for item in range(3):
            print(item)
    end                   Finish a multi-line block (a blank line also works)
    while true:           Loop until break; Ctrl-C interrupts a running loop
            break
    end
    match value:
            case [first, *rest] if first > 0:
                    print(rest)
            case _:
                    print("no match")
    end

Collections and strings
    names = ["Ada", "Grace"]
    names[0] = "Alan"     Index and update lists; slices also work
    names.append("Lin")   Lists, dictionaries, sets, and strings have common methods
    squares = [n * n for n in range(5) if n > 1]
    doubled = list(map(lambda value: value * 2, [1, 2, 3]))
    person = {"name": "Ada"}
    print(person["name"])
    print(f"Hello, {person['name']}!")

Functions and errors
    def greet(name, *parts, prefix="Hi", **options):
            return prefix + " " + name
    end
    print(greet("Ada", prefix="Hello"))  Positional-only, keyword-only,
    default, *args, **kwargs, lambda functions, closures, global, and
    nonlocal declarations, decorators, and yield-based generators are supported
    def count():
            yield 1
            yield from [2, 3]
    end
    print(list(count()))
    class Dog:
            def __init__(self, name):
                    self.name = name
            def speak(self):
                    return self.name + " says woof"
    end
    Classes support multiple inheritance, consistent method resolution,
    and super() calls.
    File I/O: with open("notes.txt", "w") as file: / file.write("Hello")
    Use "rb" and "wb" for binary files.
    Safe modules: json, re, datetime, itertools, functools, asyncio, math, random,
    statistics; local .el modules can be imported from your program folder.
    try: / except ValueError: / else: / finally:  Handle errors
    raise ValueError("message") and assert condition are supported
    Define custom exception classes with one exception base class.
    Exceptions can be inspected with str(error), re-raised with bare raise,
    and chained using raise NewError("message") from error.
    import asyncio
    async def main():
            result = await asyncio.gather(fetch_one(), fetch_two())
            return result
    end
    asyncio.run(main())
    asyncio exports sleep, gather, create_task, run, and wait_for.
    async for, async with, and async comprehensions are not supported.
    Built-ins include len, range, enumerate, zip, sum, min, max, sorted,
    abs, all, any, list, tuple, dict, set, bool, int, float, and str.
    Bitwise operators: &, |, ^, <<, >>, ~

Editor
    edit                  Open the built-in editor
    import json           Safe standard modules include json, re, datetime,
                          itertools, functools, asyncio, math, random, statistics
    import helpers        Import helpers.el from the current program directory
    python elemental.py program.el  Run a saved Elemental program
    Ctrl-S/Ctrl-R/Ctrl-Q  Save, run, or close the editor
    help or ?             Show this menu
    quit                  Exit Elemental"""
    )


def show_editor_help() -> None:
        builtins.print(
        """Editor controls
Arrow keys move through lines and move the cursor; Enter keeps the current indent.
After a colon, Enter adds one indent level (four spaces, or one tab when using tabs).
        Line numbers are shown beside each editable source line.
Ctrl-S saves, Ctrl-R runs, Ctrl-Q closes. In the prompt, Left/Right recall history.

Line-editor commands
    .run                  Run the current buffer
    .save <file>          Save to a file; .save reuses the current filename
    .load <file>          Load a file into the buffer
    .list                 Show the current page
    .up / .down           Scroll one page in line-editor mode
    .top / .bottom        Jump to the start or end in line-editor mode
    .view N               Jump to the page containing line N
    .insert N TEXT        Insert text at line N
    .replace N TEXT       Replace line N
    .delete N             Delete line N
    .clear                Clear the buffer
    .help                 Show editor commands
    .quit                 Return to the Elemental prompt"""
        )


def show_editor_page(lines: list[str], start: int) -> int:
    last_start = max(0, len(lines) - EDITOR_PAGE_SIZE)
    start = min(max(0, start), last_start)
    if not lines:
        builtins.print("(buffer is empty)")
        return 0

    end = min(len(lines), start + EDITOR_PAGE_SIZE)
    for number in range(start, end):
        builtins.print(f"{number + 1:03d} | {lines[number]}")
    builtins.print(f"Lines {start + 1}-{end} of {len(lines)}")
    return start


def edit_program_commands(environment: dict[str, object], filename: str | None = None) -> None:
    try:
        path = elemental_source_path(filename) if filename else None
    except ValueError as error:
        rich_print(f"[red]{error}[/red]")
        return
    lines: list[str] = []
    view_start = 0

    if path and path.exists():
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
            rich_print(f"[green]Opened {path}[/green]")
        except OSError as error:
            rich_print(f"[red]Could not open file: {error}[/red]")
            return

    show_editor_help()

    while True:
        try:
            command = builtins.input(f"{len(lines) + 1:03d} | ")
        except (EOFError, KeyboardInterrupt):
            builtins.print()
            return

        if command == ".quit":
            return
        if command == ".help":
            show_editor_help()
            continue
        if command == ".run":
            execute_source("\n".join(lines), environment, filename=str(path) if path else None)
            continue
        if command == ".list":
            view_start = show_editor_page(lines, view_start)
            continue
        if command == ".up":
            view_start = show_editor_page(lines, view_start - EDITOR_PAGE_SIZE)
            continue
        if command == ".down":
            view_start = show_editor_page(lines, view_start + EDITOR_PAGE_SIZE)
            continue
        if command == ".top":
            view_start = show_editor_page(lines, 0)
            continue
        if command == ".bottom":
            view_start = show_editor_page(lines, len(lines))
            continue
        if command.startswith(".view "):
            try:
                line_number = int(command[len(".view "):].strip())
                if not 1 <= line_number <= len(lines):
                    raise ValueError
                view_start = show_editor_page(lines, line_number - 1)
            except ValueError:
                rich_print("[red]Usage: .view N (line number must be in the buffer)[/red]")
            continue
        if command == ".clear":
            lines.clear()
            view_start = 0
            continue
        if command.startswith(".save"):
            destination = command[len(".save"):].strip()
            if destination:
                try:
                    path = elemental_source_path(destination)
                except ValueError as error:
                    rich_print(f"[red]{error}[/red]")
                    continue
            if path is None:
                rich_print("[red]Usage: .save filename.el[/red]")
                continue
            try:
                path.write_text("\n".join(lines) + "\n", encoding="utf-8")
                rich_print(f"[green]Saved {path}[/green]")
            except OSError as error:
                rich_print(f"[red]Could not save file: {error}[/red]")
            continue
        if command.startswith(".load "):
            try:
                path = elemental_source_path(command[len(".load "):].strip())
                lines = path.read_text(encoding="utf-8").splitlines()
                view_start = 0
                rich_print(f"[green]Loaded {path}[/green]")
            except OSError as error:
                rich_print(f"[red]Could not load file: {error}[/red]")
            continue
        if command.startswith((".insert ", ".replace ")):
            action, remainder = command.split(" ", maxsplit=1)
            line_number, separator, content = remainder.partition(" ")
            try:
                index = int(line_number)
                if action == ".insert" and 1 <= index <= len(lines) + 1:
                    lines.insert(index - 1, content if separator else "")
                elif action == ".replace" and 1 <= index <= len(lines):
                    lines[index - 1] = content if separator else ""
                else:
                    rich_print("[red]Line number out of range[/red]")
            except ValueError:
                rich_print("[red]Usage: .insert N TEXT or .replace N TEXT[/red]")
            continue
        if command.startswith(".delete "):
            try:
                index = int(command[len(".delete "):].strip())
                if 1 <= index <= len(lines):
                    del lines[index - 1]
                else:
                    rich_print("[red]Line number out of range[/red]")
            except ValueError:
                rich_print("[red]Usage: .delete N[/red]")
            continue

        lines.append(command)


def make_history_bindings() -> KeyBindings:
    bindings = KeyBindings()

    @bindings.add("left")
    def history_previous(event) -> None:
        buffer = event.current_buffer
        if buffer.cursor_position == 0:
            buffer.history_backward()
        else:
            buffer.cursor_left()

    @bindings.add("right")
    def history_next(event) -> None:
        buffer = event.current_buffer
        if buffer.cursor_position == len(buffer.text):
            buffer.history_forward()
        else:
            buffer.cursor_right()

    return bindings


def make_editor_bindings() -> KeyBindings:
    bindings = KeyBindings()

    @bindings.add("enter", eager=True)
    def insert_indented_newline(event) -> None:
        buffer = event.current_buffer
        current_line = buffer.document.current_line_before_cursor
        indent = current_line[:len(current_line) - len(current_line.lstrip(" \t"))]
        next_indent = indent
        if current_line.rstrip().endswith(":"):
            next_indent += "\t" if indent.endswith("\t") else "    "
        buffer.insert_text("\n" + next_indent)

    @bindings.add("c-s")
    def save_buffer(event) -> None:
        event.app.exit(result=("save", event.current_buffer.text))

    @bindings.add("c-r")
    def run_buffer(event) -> None:
        event.app.exit(result=("run", event.current_buffer.text))

    @bindings.add("c-q")
    def close_editor(event) -> None:
        event.app.exit(result=("quit", event.current_buffer.text))

    return bindings


def edit_program_interactive(
    environment: dict[str, object],
    filename: str | None,
    repl_session: PromptSession,
) -> None:
    try:
        path = elemental_source_path(filename) if filename else None
    except ValueError as error:
        rich_print(f"[red]{error}[/red]")
        return
    source = ""
    if path and path.exists():
        try:
            source = path.read_text(encoding="utf-8")
        except OSError as error:
            rich_print(f"[red]Could not open file: {error}[/red]")
            return

    session = PromptSession(
        multiline=True,
        key_bindings=make_editor_bindings(),
        lexer=PygmentsLexer(PygmentsPythonLexer),
        style=ELEMENTAL_INPUT_STYLE,
    )
    show_editor_help()
    while True:
        try:
            action, source = session.prompt(
                "001 | ",
                default=Document(source),
                bottom_toolbar="Up/Down: move by line | Enter: newline/indent | Ctrl-S: save | Ctrl-R: run | Ctrl-Q: exit",
                prompt_continuation=editor_line_prefix,
            )
        except (EOFError, KeyboardInterrupt):
            return

        if action == "quit":
            return
        if action == "run":
            execute_source(source, environment, filename=str(path) if path else None)
            continue

        if path is None:
            destination = repl_session.prompt("Save as: ").strip()
            if not destination:
                continue
            try:
                path = elemental_source_path(destination)
            except ValueError as error:
                rich_print(f"[red]{error}[/red]")
                continue
        try:
            path.write_text(source, encoding="utf-8")
            rich_print(f"[green]Saved {path}[/green]")
        except OSError as error:
            rich_print(f"[red]Could not save file: {error}[/red]")


def edit_program(
    environment: dict[str, object],
    filename: str | None = None,
    repl_session: PromptSession | None = None,
) -> None:
    if sys.stdin.isatty() and sys.stdout.isatty() and repl_session is not None:
        edit_program_interactive(environment, filename, repl_session)
    else:
        edit_program_commands(environment, filename)


def editor_line_prefix(width: int, line_number: int, is_soft_wrap: bool) -> str:
    if is_soft_wrap:
        return " " * max(0, width - 1) + " "
    return f"{line_number + 1:03d} | "


def has_unclosed_multiline_string(source: str) -> bool:
    try:
        list(tokenize.generate_tokens(StringIO(source).readline))
    except tokenize.TokenError as error:
        return "multi-line string" in str(error.args[0]).lower()
    return False


def repl() -> None:
    environment = new_elemental_environment()
    source_lines: list[str] = []
    prompt = ">>> "
    block_input = False
    repl_session = None
    if sys.stdin.isatty() and sys.stdout.isatty():
        history_file = Path.home() / ".elemental_history"
        repl_session = PromptSession(
            history=FileHistory(str(history_file)),
            key_bindings=make_history_bindings(),
            lexer=PygmentsLexer(PygmentsPythonLexer),
            style=ELEMENTAL_INPUT_STYLE,
        )

    while True:
        try:
            line = repl_session.prompt(prompt) if repl_session else input(prompt)
        except EOFError:
            break

        if line.strip() == "quit" and not has_unclosed_multiline_string(
            "\n".join(source_lines)
        ):
            source_lines.clear()
            break

        if source_lines:
            source = "\n".join(source_lines)
            in_multiline_string = has_unclosed_multiline_string(source)
            if (line == "" or line.strip() == "end") and not in_multiline_string:
                execute_source("\n".join(source_lines), environment)
                source_lines.clear()
                prompt = ">>> "
                block_input = False
            else:
                source_lines.append(line)
                source = "\n".join(source_lines)
                if not block_input and not has_unclosed_multiline_string(source):
                    execute_source(source, environment)
                    source_lines.clear()
                    prompt = ">>> "
            continue

        if not line.strip():
            continue

        if line.strip() in ("help", "?"):
            show_help()
            continue

        if line.strip() == "dave":
            run_legacy_calculator()
            continue

        if line == "edit" or line.startswith("edit "):
            filename = line[len("edit"):].strip() or None
            edit_program(environment, filename, repl_session)
            continue

        if line.rstrip().endswith(":"):
            source_lines.append(line)
            prompt = "... "
            block_input = True
            continue

        if has_unclosed_multiline_string(line):
            source_lines.append(line)
            prompt = "... "
            continue

        execute_source(line, environment)

    if source_lines:
        execute_source("\n".join(source_lines), environment)


def run_file(filename: str) -> int:
    try:
        path = elemental_source_path(filename)
    except ValueError as error:
        rich_print(f"[red]{error}[/red]")
        return 2
    try:
        source = path.read_text(encoding="utf-8")
    except OSError as error:
        rich_print(f"[red]Could not read {path}: {error}[/red]")
        return 1

    succeeded = execute_source(
        source,
        new_elemental_environment(path.resolve().parent),
        filename=str(path),
    )
    return 0 if succeeded else 1


def main(arguments: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if arguments is None else arguments
    if not arguments:
        repl()
        return 0
    if arguments == ["calculator"]:
        run_legacy_calculator()
        return 0
    if len(arguments) == 1 and arguments[0] in ("-h", "--help"):
        show_help()
        return 0
    if len(arguments) == 1:
        return run_file(arguments[0])
    builtins.print("Usage: dave [program.el] | dave calculator")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
