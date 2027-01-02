"""Sources that are not one file: the two APIs of the World Bank, the one of the Open Data Inventory and the charts of Factbase.

A collector returns the bytes of one JSON file with the published values as they are. What changes without a change of the data (the date
of the last update of a database with thousands of other indicators) is left out, so an unchanged source gives an identical file.
"""

import json
import re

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


def collect_data360(client: Client, document: dict) -> bytes:
    """All pages of all requests. One line for each country and period: code, period, values by indicator and unit, as printed."""
    rows = {}
    for request in document["requests"]:
        read, total = 0, None
        while total is None or read < total:
            answer = client.get(f"{request}&skip={read}").json()
            total, page = answer["count"], answer["value"]
            if not page:
                raise ValueError(f"Data360 gives {read} records of {total}: {request}")
            read += len(page)
            for item in page:
                # an index has one value for a country and a year; a breakdown by sex, age or anything else is another table
                if any(item.get(name) not in (None, "_T", "_Z") for name in ("SEX", "AGE", "URBANISATION", "COMP_BREAKDOWN_1", "COMP_BREAKDOWN_2", "COMP_BREAKDOWN_3")):
                    raise ValueError(f"Data360 gives a breakdown: {json.dumps(item)[:300]}")
                values = rows.setdefault((item["REF_AREA"], item["TIME_PERIOD"]), {})
                name = f"{item['INDICATOR']} {item['UNIT_MEASURE']}"
                if values.setdefault(name, item["OBS_VALUE"]) != item["OBS_VALUE"]:
                    raise ValueError(f"Data360 gives two values: {item['REF_AREA']}, {item['TIME_PERIOD']}, {name}")
    if not rows:
        raise ValueError("Data360 has no values for this request")
    lines = [json.dumps([*key, dict(sorted(rows[key].items()))], ensure_ascii=False) for key in sorted(rows)]
    return ('{"rows": [\n' + ",\n".join(lines) + "\n]}\n").encode("utf-8")


def collect_odin(client: Client, document: dict) -> bytes:
    """All editions, one request for each, as the site of the publisher does. One line for each country and edition: code, name, year,
    overall score, place. An empty object stands for the weights: the publisher's own."""
    base, rows = document["requests"][0], []
    for edition in client.get(f"{base}/GetLiveYears").json():
        if edition["isLive"]:
            rows += [[item["countryCode"], item["countryName"], edition["year"], item["rowTotalSubscore"], item["rank"]]
                     for item in client.post(f"{base}/GetRanking/{edition['useId']}", {}).json()]
    if not rows:
        raise ValueError("The Open Data Inventory has no values")
    lines = [json.dumps(row, ensure_ascii=False) for row in sorted(rows, key=lambda row: (row[0], row[2]))]
    return ('{"rows": [\n' + ",\n".join(lines) + "\n]}\n").encode("utf-8")


def collect_factbase(client: Client, document: dict) -> bytes:
    """A chart of Factbase keeps its whole table in the page. One line for each country and year with a value: code, name, year, value."""
    found = re.findall(r'<script type="application/json" id="metricData">(.+?)</script>', client.get(document["requests"][0]).text, re.DOTALL)
    if len(found) != 1:
        raise ValueError(f"The page of Factbase has {len(found)} tables instead of one")
    table = json.loads(found[0])
    rows = [[country["code"], country["name"], year, value] for country in table["countries"]
            for year, value in zip(table["years"], country["values"], strict=True) if value is not None]
    if not rows:
        raise ValueError("The table of Factbase has no values")
    lines = [json.dumps(row, ensure_ascii=False) for row in sorted(rows)]
    head = json.dumps({"metric": table["slug"], "name": table["name"], "source": table["source"]}, ensure_ascii=False)
    return (head[:-1] + ', "rows": [\n' + ",\n".join(lines) + "\n]}\n").encode("utf-8")


COLLECTORS = {"world_bank": collect_world_bank, "data360": collect_data360, "odin": collect_odin, "factbase": collect_factbase}
