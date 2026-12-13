from __future__ import annotations

from translang.frontend.symbol_table import Symbol, SymbolTable


class Scope:
    def __init__(self, parent: Scope | None = None) -> None:
        self.parent = parent
        self.symbols = SymbolTable()

    def define(self, symbol: Symbol) -> bool:
        return self.symbols.define(symbol)

    def resolve(self, name: str) -> Symbol | None:
        scope: Scope | None = self
        while scope is not None:
            symbol = scope.symbols.lookup(name)
            if symbol is not None:
                return symbol
            scope = scope.parent
        return None
