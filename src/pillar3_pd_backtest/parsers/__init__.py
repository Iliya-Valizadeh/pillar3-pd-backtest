"""One parser per bank. Each `parse(text)` returns validated `Band` rows."""

from __future__ import annotations

from collections.abc import Callable

from pillar3_pd_backtest.parsers import bns, cibc, nbc, rbc, td
from pillar3_pd_backtest.parsers.base import Band

PARSERS: dict[str, Callable[..., list[Band]]] = {
    "rbc": rbc.parse,
    "td": td.parse,
    "bns": bns.parse,
    "cibc": cibc.parse,
    "nbc": nbc.parse,
}

__all__ = ["PARSERS", "Band"]
