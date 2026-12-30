"""Sources that are not one file: the World Bank API.

A collector returns the bytes of one JSON file with the published values as they are. What changes without a change of the data (the date
of the last update of a database with thousands of other indicators) is left out, so an unchanged source gives an identical file.
"""

import json

from .http import Client


def collect_world_bank(client: Client, document: dict) -> bytes:
    """All requests of a document. One line for each country and year with a value: code, name, year, values by indicator.

    One request for all indicators takes minutes, a request for three of them takes seconds.
    """
    names, rows = {}, {}
    for request in document["requests"]:
        answer = client.get(request).json()
        if len(answer) != 2 or not answer[1] or answer[0]["pages"] != 1:
            raise ValueError(f"The World Bank API does not answer with one page of data: {json.dumps(answer)[:200]}")
        for item in answer[1]:
            names[item["indicator"]["id"]] = item["indicator"]["value"]
            if item["value"] is None:
                continue
            # Some sources put the ISO code into country.id and leave countryiso3code empty; some territories have no code at all.
            key = (item["countryiso3code"] or item["country"]["id"], item["country"]["value"], item["date"])
            values = rows.setdefault(key, {})
            if values.setdefault(item["indicator"]["id"], item["value"]) != item["value"]:
                raise ValueError(f"The World Bank API gives two values: {key}, {item['indicator']['id']}")
    if not rows:
        raise ValueError("The World Bank API has no values for this request")
    lines = [json.dumps([*key, dict(sorted(rows[key].items()))], ensure_ascii=False) for key in sorted(rows)]
    return ('{"indicators": ' + json.dumps(dict(sorted(names.items())), ensure_ascii=False)
            + ',\n"rows": [\n' + ",\n".join(lines) + "\n]}\n").encode("utf-8")


COLLECTORS = {"world_bank": collect_world_bank}
