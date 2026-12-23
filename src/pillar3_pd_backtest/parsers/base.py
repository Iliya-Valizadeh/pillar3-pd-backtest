"""Shared pieces for the per-bank CR9 parsers: the row type, number reading, checks."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, replace
from decimal import Decimal

PAGE_HEADER_RE = re.compile(r"^=== PDF page (\d+) ===\s*$")
# "0.00 to <0.15" and "0.00 to < 0.15" (RBC, NBC). CIBC's "Over 11%" is read in pd_bounds.
PD_RANGE_RE = re.compile(r"(\d+\.\d\d) to <\s*(\d+\.\d\d)")
# "Q4 2025", and "Q4 2023 R evised Basel III" as Scotiabank's text comes out.
YEAR_LINE_RE = re.compile(r"^Q4 (\d{4})(?: R ?evised Basel III)?$")
DASHES = {"-", "–", "−", "—"}
_NUM_RE = re.compile(r"^\d[\d,]*(?:\.\d+)?%?$")
_STRAY_RE = re.compile(r"^(\d[\d,]*)-$")


class ParseError(ValueError):
    """A line could not be read as a band row."""


class ValidationError(ValueError):
    """A parsed row broke a rule from the evaluation plan."""


@dataclass(frozen=True)
class Band:
    bank: str
    source_file: str
    pdf_page: int
    table_title: str
    year: int
    portfolio: str
    segment: str  # "retail" or "wholesale"
    pd_range: str
    pd_low: float
    pd_high: float
    c_weighted_pd: float | None
    d_arith_pd: float | None
    e_obligors_start: int
    f_obligors_end: int
    g_defaulted: int
    h_new_defaulted: int
    i_hist_default_rate: float | None
    # RBC prints "Retail residential mortgages" as the sum of three sub-portfolios.
    is_aggregate: bool = False
    note: str = ""


def split_pages(text: str) -> Iterator[tuple[int, list[str]]]:
    """Yield (pdf page, lines) for each `=== PDF page N ===` block."""
    page: int | None = None
    lines: list[str] = []
    for raw in text.splitlines():
        match = PAGE_HEADER_RE.match(raw.strip())
        if match:
            if page is not None:
                yield page, lines
            page, lines = int(match.group(1)), []
        elif page is not None:
            lines.append(raw.rstrip())
    if page is not None:
        yield page, lines


def squash(text: str) -> str:
    """Collapse runs of whitespace to single spaces."""
    return " ".join(text.split())


def is_dash(token: str) -> bool:
    return token in DASHES


def is_number_token(token: str) -> bool:
    return bool(_NUM_RE.match(token)) or is_dash(token) or bool(_STRAY_RE.match(token))


def to_int(token: str) -> int:
    """'1,234' -> 1234. A lone dash means zero."""
    if is_dash(token):
        return 0
    if not re.fullmatch(r"\d[\d,]*", token):
        raise ParseError(f"not a count: {token!r}")
    return int(token.replace(",", ""))


def _pct(text: str) -> float:
    """Percent text to a fraction without float noise ('0.07' -> 0.0007)."""
    return float(Decimal(text) / 100)


def to_fraction(token: str) -> float | None:
    """'0.07%' or '0.07' -> 0.0007. A lone dash means 'not given' and gives None."""
    if is_dash(token):
        return None
    if not re.fullmatch(r"\d+(?:\.\d+)?%?", token):
        raise ParseError(f"not a percentage: {token!r}")
    return _pct(token.rstrip("%"))


def join_split_numbers(tokens: list[str]) -> list[str]:
    """Repair '7 .73' and '886 ,608' (a token that starts with '.' or ',')."""
    out: list[str] = []
    for token in tokens:
        if out and token[:1] in {".", ","} and out[-1][-1:].isdigit():
            out[-1] += token
        else:
            out.append(token)
    return out


def number_tokens(text: str) -> list[str]:
    """Keep only number-like tokens. Drops lone '%' signs and rating words."""
    out: list[str] = []
    for token in join_split_numbers(text.split()):
        stray = _STRAY_RE.match(token)
        if stray:  # RBC prints "81,610- 65,048": the dash is an artefact
            out.append(stray.group(1))
        elif is_number_token(token):
            out.append(token)
    return out


def split_counts(tokens: list[str]) -> tuple[list[str], str]:
    """From the tokens after c and d, return (4 count tokens e..h, token for i).

    RBC prints a row of only dashes with one dash missing; that row is all zeros.
    """
    if not tokens:
        raise ParseError("no count tokens")
    counts, last = tokens[:-1], tokens[-1]
    if len(counts) < 4 and all(is_dash(t) for t in counts):
        counts = ["-"] * 4
    if len(counts) != 4:
        raise ParseError(f"expected 4 count columns, got {len(counts)}: {tokens}")
    return counts, last


def pd_bounds(pd_range: str) -> tuple[float, float]:
    match = PD_RANGE_RE.search(pd_range)
    if match:
        low, high = _pct(match.group(1)), _pct(match.group(2))
        return low, (1.0 if high >= 1.0 else high)
    over = re.fullmatch(r"Over (\d+(?:\.\d+)?)%", pd_range)
    if over:
        return _pct(over.group(1)), 1.0
    raise ParseError(f"cannot read PD range: {pd_range!r}")


def make_band(
    *,
    bank: str,
    source_file: str,
    pdf_page: int,
    table_title: str,
    year: int,
    portfolio: str,
    segment: str,
    pd_range: str,
    c_token: str,
    d_token: str,
    count_tokens: list[str],
    i_token: str,
    is_aggregate: bool = False,
) -> Band:
    low, high = pd_bounds(pd_range)
    return Band(
        bank=bank,
        source_file=source_file,
        pdf_page=pdf_page,
        table_title=table_title,
        year=year,
        portfolio=portfolio,
        segment=segment,
        pd_range=pd_range,
        pd_low=low,
        pd_high=high,
        c_weighted_pd=to_fraction(c_token),
        d_arith_pd=to_fraction(d_token),
        e_obligors_start=to_int(count_tokens[0]),
        f_obligors_end=to_int(count_tokens[1]),
        g_defaulted=to_int(count_tokens[2]),
        h_new_defaulted=to_int(count_tokens[3]),
        i_hist_default_rate=to_fraction(i_token),
        is_aggregate=is_aggregate,
    )


_PCT_PAIR_RE = re.compile(r"(\d+(?:\.\d+)?%)\s+(\d+(?:\.\d+)?%)\s*(.*)$")


@dataclass(frozen=True)
class RawRow:
    """One band row as tokens, before it becomes a Band."""

    prefix: str
    pd_range: str
    c_token: str
    d_token: str
    count_tokens: list[str]
    i_token: str


def _read_plain_row(line: str, match: re.Match[str]) -> RawRow:
    """A row read by its seven numbers c to i, with or without percent signs."""
    numbers = number_tokens(line[match.end() :])
    if len(numbers) != 7:
        raise ParseError(f"expected 7 numbers in {line!r}")
    return RawRow(
        prefix=squash(line[: match.start()]),
        pd_range=squash(match.group(0)),
        c_token=numbers[0],
        d_token=numbers[1],
        count_tokens=numbers[2:6],
        i_token=numbers[6],
    )


def read_pct_row(line: str) -> RawRow | None:
    """Read a row of RBC, Scotiabank or National Bank. c and d mostly carry a percent sign.

    Text between the PD range and c is rating text and is ignored. Text before the PD
    range is a portfolio label (or part of one).

    Some reports leave the percent sign out of c or d, or print a dash for both. Such a row
    must have exactly seven numbers. A line with a PD range is never skipped in silence.
    """
    match = PD_RANGE_RE.search(line)
    if not match:
        return None
    pair = _PCT_PAIR_RE.search(line, match.end())
    if not pair:
        return _read_plain_row(line, match)
    counts, i_token = split_counts(number_tokens(pair.group(3)))
    return RawRow(
        prefix=squash(line[: match.start()]),
        pd_range=squash(match.group(0)),
        c_token=pair.group(1),
        d_token=pair.group(2),
        count_tokens=counts,
        i_token=i_token,
    )


def join_name(parts: list[str]) -> str:
    """Join label fragments. A fragment that ends in a glued hyphen takes the next one
    without a space ('Corporate-' + 'Specialized'). Footnote marks like '(9)' go."""
    name = ""
    for part in parts:
        part = squash(part)
        if not part:
            continue
        if name.endswith("-") and not name.endswith(" -"):
            name += part
        else:
            name = f"{name} {part}".strip()
    return squash(re.sub(r"\(\d+\)", "", name))


def read_blocks(
    lines: list[str], *, collect_label_lines: bool, label_starts: tuple[str, ...] = ()
) -> list[tuple[str, list[RawRow]]]:
    """Group the rows of one page into portfolios and name them.

    A new portfolio starts when a row's PD band is not above the last one. The name is
    the label lines seen since the last row (only if `collect_label_lines`) plus the text
    printed before the PD range on each row of the block. Header lines (up to the last
    line ending in a footnote mark like 'rate(9)' or equal to 'Q4 2025') and footnotes
    (from the first line that starts with '(1)') are not label lines. If `label_starts` is
    given, everything above the last line that starts with one of them is a header too.
    """
    first = next((i for i, ln in enumerate(lines) if PD_RANGE_RE.search(ln)), None)
    if first is None:
        return []
    body_start = 0
    for i, ln in enumerate(lines[:first]):
        if re.search(r"rate\(\d+\)\s*$", ln) or YEAR_LINE_RE.match(ln.strip()):
            body_start = i + 1
        if label_starts and ln.strip().startswith(label_starts):
            body_start = max(body_start, i)
    blocks: list[tuple[list[str], list[RawRow]]] = []
    pending: list[str] = []
    last_low = None
    for ln in lines[body_start:]:
        if re.match(r"^\(\d+\)", ln.strip()):
            break
        row = read_pct_row(ln)
        if row is None:
            if collect_label_lines and ln.strip():
                pending.append(ln.strip())
            continue
        low = pd_bounds(row.pd_range)[0]
        if last_low is None or low <= last_low:
            blocks.append((pending + [row.prefix], [row]))
            pending = []
        else:
            blocks[-1][0].append(row.prefix)
            blocks[-1][1].append(row)
        last_low = low
    return [(join_name(parts), rows) for parts, rows in blocks]


# Rows where the bank's own printed numbers break a rule. Each entry is checked, kept,
# and labelled in the `note` column. Nothing else is allowed through.
# Key: (bank, year, pdf_page, portfolio, pd_range, rule).
KNOWN_ANOMALIES: dict[tuple[str, int, int, str, str, str], str] = {
    ("cibc", 2025, 59, "SME retail", "0.14 to <0.35", "g-h<=e"): (
        "Printed start count is a dash (zero) but 2 defaults and 1 new default are printed, "
        "so 1 default came from a start count of 0."
    ),
    ("cibc", 2024, 58, "SME retail", "0.14 to <0.35", "g-h<=e"): (
        "Printed start count is a dash (zero) but 1 default is printed."
    ),
    ("cibc", 2024, 58, "Real estate secured personal lending", "0.01 to <0.04", "g-h<=e"): (
        "Printed start count is a dash (zero) but 34 defaults are printed."
    ),
    (
        "rbc",
        2023,
        68,
        "Retail - Insured exposure secured by real estate",
        "0.15 to < 0.25",
        "g-h<=e",
    ): "Printed start count is a dash (zero) but 77 defaults are printed.",
    ("rbc", 2023, 69, "HELOCs", "0.75 to < 2.50", "g-h<=e"): (
        "Printed start count is a dash (zero) but 246 defaults and 2 new defaults are printed."
    ),
}


def _where(row: Band) -> str:
    return f"{row.bank} page {row.pdf_page} {row.portfolio!r} band {row.pd_range!r}"


def validate_bands(rows: list[Band]) -> list[Band]:
    """Check every row and every portfolio. Raise ValidationError on the first break."""
    checked: list[Band] = []
    for row in rows:
        notes: list[str] = []
        if not 0 <= row.h_new_defaulted <= row.g_defaulted:
            raise ValidationError(
                f"{_where(row)}: need 0 <= h <= g, got h={row.h_new_defaulted} g={row.g_defaulted}"
            )
        if row.g_defaulted - row.h_new_defaulted > row.e_obligors_start:
            key = (row.bank, row.year, row.pdf_page, row.portfolio, row.pd_range, "g-h<=e")
            if key not in KNOWN_ANOMALIES:
                raise ValidationError(
                    f"{_where(row)}: need g - h <= e, got g={row.g_defaulted} "
                    f"h={row.h_new_defaulted} e={row.e_obligors_start}"
                )
            notes.append(KNOWN_ANOMALIES[key])
        for name, value in (("c", row.c_weighted_pd), ("d", row.d_arith_pd)):
            if value is not None and not 0.0 <= value <= 1.0:
                raise ValidationError(f"{_where(row)}: need 0 <= {name} <= 1, got {value}")
        if row.i_hist_default_rate is not None and not 0.0 <= row.i_hist_default_rate <= 1.0:
            raise ValidationError(f"{_where(row)}: column i outside 0 to 1")
        if not row.pd_low < row.pd_high:
            raise ValidationError(f"{_where(row)}: PD range is empty")
        checked.append(replace(row, note=" ".join(notes)) if notes else row)
    previous: Band | None = None
    for row in checked:
        if (
            previous is not None
            and (previous.bank, previous.year, previous.pdf_page, previous.portfolio)
            == (row.bank, row.year, row.pdf_page, row.portfolio)
            and row.pd_low < previous.pd_high - 1e-12
        ):
            raise ValidationError(
                f"{_where(row)}: bands must increase and not overlap "
                f"(previous band {previous.pd_range!r})"
            )
        previous = row
    return checked
