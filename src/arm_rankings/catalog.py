"""Step 1: list the documents of config.DOCUMENTS and keep what is known about the earlier ones."""

import logging
from urllib.parse import unquote, urlsplit

from . import config
from .utils import read_json, stable_id, utc_now, write_json

log = logging.getLogger(__name__)


def crawl() -> list[dict]:
    now = utc_now()
    previous = {record["document_id"]: record for record in read_json(config.CATALOG_DIR / "documents.json", [])}
    documents = {}
    for document in config.DOCUMENTS:
        document_id = stable_id("doc", document["url"])
        if document_id in documents:
            raise ValueError(f"Two documents with one address: {document['url']}")
        old = previous.get(document_id, {})
        name = unquote(urlsplit(document["url"]).path).rsplit("/", 1)[-1]
        documents[document_id] = {
            "document_id": document_id, **document, "collector": document.get("collector"), "lang": "en",
            "original_filename": f"{document['ranking']}.json" if document.get("collector") else name,
            "is_listed": True, "first_seen_at": old.get("first_seen_at", now), "last_seen_at": now,
            "file_ids": old.get("file_ids", []), "etag": old.get("etag"), "last_modified": old.get("last_modified")}
    # A document removed from the list stays in the catalogue: its archived files are still part of the data.
    for document_id, old in previous.items():
        if document_id not in documents and old["file_ids"]:
            documents[document_id] = {**old, "is_listed": False}
            log.warning("No longer in config.DOCUMENTS: %s", old["url"])
    records = [documents[key] for key in sorted(documents)]
    write_json(config.CATALOG_DIR / "documents.json", records)
    log.info("Catalogued %d documents", len(records))
    return records
