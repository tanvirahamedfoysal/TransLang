from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True, slots=True)
class SourceFile:
    name: str
    text: str
    _line_starts: tuple[int, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        line_starts = [0]
        line_starts.extend(
            index + 1 for index, char in enumerate(self.text) if char == "\n"
        )
        object.__setattr__(self, "_line_starts", tuple(line_starts))

    @classmethod
    def from_path(cls, path: Path) -> SourceFile:
        return cls(str(path), path.read_text(encoding="utf-8"))

    def location_at(self, offset: int) -> SourceLocation:
        bounded_offset = min(max(offset, 0), len(self.text))
        line_index = bisect_right(self._line_starts, bounded_offset) - 1
        line = line_index + 1
        line_start = self._line_starts[line_index]
        return SourceLocation(
            source=self,
            offset=bounded_offset,
            line=line,
            column=bounded_offset - line_start + 1,
        )

    def span(self, start: int, end: int) -> SourceSpan:
        return SourceSpan(self.location_at(start), self.location_at(end))


@dataclass(frozen=True, slots=True)
class SourceLocation:
    source: SourceFile
    offset: int
    line: int
    column: int


@dataclass(frozen=True, slots=True)
class SourceSpan:
    start: SourceLocation
    end: SourceLocation
