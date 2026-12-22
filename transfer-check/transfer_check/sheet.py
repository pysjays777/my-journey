"""A tiny stand-in for a submission spreadsheet tab."""
from dataclasses import dataclass, field


@dataclass
class Row:
    values: dict
    hidden: bool = False


@dataclass
class Tab:
    name: str
    headers: list
    rows: list = field(default_factory=list)

    def display(self, row, column):
        """What a person sees in the cell: numbers rounded to 2 places, text as typed."""
        v = row.values.get(column, "")
        if isinstance(v, float):
            return f"{v:.2f}"
        return str(v)
