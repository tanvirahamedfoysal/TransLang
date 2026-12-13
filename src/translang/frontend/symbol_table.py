from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from translang.common.source import SourceSpan
from translang.frontend.ast import ValueType


class SymbolKind(Enum):
    VARIABLE = auto()
    CONSTANT = auto()
    PARAMETER = auto()


@dataclass(frozen=True, slots=True)
class Symbol:
    name: str
    value_type: ValueType
    mutable: bool
    kind: SymbolKind
    declaration: SourceSpan


@dataclass(frozen=True, slots=True)
class FunctionSignature:
    name: str
    parameter_types: tuple[ValueType, ...]
    return_type: ValueType | None
    declaration: SourceSpan


class SymbolTable:
    def __init__(self) -> None:
        self._symbols: dict[str, Symbol] = {}

    def define(self, symbol: Symbol) -> bool:
        if symbol.name in self._symbols:
            return False
        self._symbols[symbol.name] = symbol
        return True

    def lookup(self, name: str) -> Symbol | None:
        return self._symbols.get(name)
