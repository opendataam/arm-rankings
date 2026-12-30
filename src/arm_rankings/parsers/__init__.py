"""One module for each layout. A parser gets the bytes of a file and returns every value it holds; names of countries are matched later."""

from . import cpi, gii, hdi, vdem, whr, world_bank
from .common import LayoutError, Parsed

PARSERS = {"hdi": hdi.parse, "cpi": cpi.parse, "gii": gii.parse, "whr": whr.parse, "vdem": vdem.parse,
           **{ranking: world_bank.parser(ranking) for ranking in world_bank.FIELDS}}

__all__ = ["PARSERS", "LayoutError", "Parsed"]
