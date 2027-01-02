"""One module for each layout. A parser gets the bytes of a file and returns every value it holds; names of countries are matched later."""

from . import cpi, data360, epi, gii, hcip, hdi, obs, odin, rsf, sdg, vdem, whr, world_bank
from .common import LayoutError, Parsed

PARSERS = {"hdi": hdi.parse, "cpi": cpi.parse, "gii": gii.parse, "whr": whr.parse, "vdem": vdem.parse,
           "rsf": rsf.parse, "sdg": sdg.parse, "epi": epi.parser(2026), "odin": odin.parse, "hcip": hcip.parse,
           **{ranking: world_bank.parser(ranking) for ranking in world_bank.FIELDS},
           **{ranking: data360.parser(ranking) for ranking in data360.FIELDS}, "obs": obs.parse}

__all__ = ["PARSERS", "LayoutError", "Parsed"]
