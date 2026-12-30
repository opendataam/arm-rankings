"""Step 2: download the catalogued documents.

Files are stored under their content hash. An unchanged file is not stored twice, a file replaced under the same
address becomes a new edition next to the old one, and long Armenian file names never reach the Windows path limit.
"""

import logging
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

from . import config
from .collectors import COLLECTORS
from .http import Client
from .reference import released_as
from .utils import read_json, sha256_bytes, utc_now, write_json

log = logging.getLogger(__name__)
OLE_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
MAGIC = {"xls": OLE_MAGIC, "doc": OLE_MAGIC, "pdf": b"%PDF", "rar": b"Rar!", "7z": b"7z\xbc\xaf"}


def validate_file(path: Path, ext: str) -> None:
    """A site may answer a missing file with HTTP 200 and an HTML page: check the content itself."""
    if ext in ("xlsx", "xlsm", "docx", "zip"):
        if not zipfile.is_zipfile(path):
            raise ValueError(f"{path.name} is not a ZIP/OOXML file")
        with zipfile.ZipFile(path) as archive:
            if ext != "zip" and "[Content_Types].xml" not in archive.namelist():
                raise ValueError(f"{path.name} is not an OOXML document")
            broken = archive.testzip()
            if broken:
                raise ValueError(f"{path.name} has a corrupt member: {broken}")
        return
    with path.open("rb") as stream:
        head = stream.read(512)
    if ext in MAGIC and not head.startswith(MAGIC[ext]):
        raise ValueError(f"{path.name} is not a .{ext} file")
    if ext == "csv" and head.lstrip().lower().startswith((b"<!doctype", b"<html")):
        raise ValueError(f"{path.name} is an HTML page, not a CSV file")


def download(client: Client, document: dict, files: dict) -> int | None:
    """Store the current content of the document; its size, or None when the site says that it has not changed."""
    have = document["file_ids"] and (config.ROOT / files[document["file_ids"][-1]]["local_path"]).exists()
    if document["collector"]:
        raw, validators = COLLECTORS[document["collector"]](client, document), {}
    else:
        response = client.get(document["url"], etag=document["etag"] if have else None,
                              last_modified=document["last_modified"] if have else None)
        if response.status_code == 304:
            return None
        raw, validators = response.content, response.headers
    sha256 = sha256_bytes(raw)
    file_id = sha256[:16]
    folder = config.LOCAL_DIR if document["ranking"] in released_as("local") else config.FILES_DIR
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{file_id}.{document['ext']}"
    if file_id not in files or not (config.ROOT / files[file_id]["local_path"]).exists():
        temporary = path.with_name(path.name + ".part")
        temporary.write_bytes(raw)
        try:
            validate_file(temporary, document["ext"])
        except ValueError:
            temporary.unlink()
            raise
        temporary.replace(path)
        files[file_id] = {"file_id": file_id, "sha256": sha256, "ext": document["ext"], "size_bytes": len(raw),
                          "downloaded_at": utc_now(), "local_path": path.relative_to(config.ROOT).as_posix()}
    # A file that returns to an earlier content is the current edition again.
    document["file_ids"] = [known for known in document["file_ids"] if known != file_id] + [file_id]
    document["etag"], document["last_modified"] = validators.get("ETag"), validators.get("Last-Modified")
    return len(raw)


def download_all(client: Client | None = None) -> list[dict]:
    documents = read_json(config.CATALOG_DIR / "documents.json", [])
    if not documents:
        raise RuntimeError("The catalogue is empty; run `make catalog` first")
    files = {record["file_id"]: record for record in read_json(config.CATALOG_DIR / "files.json", [])}
    listed, failures = [document for document in documents if document["is_listed"]], []
    with ThreadPoolExecutor(config.FETCH_WORKERS) as pool:
        # A session of requests belongs to one thread: every document gets its own client.
        tasks = {pool.submit(download, client or Client(), document, files): document for document in listed}
        for index, task in enumerate(as_completed(tasks), 1):
            document = tasks[task]
            try:
                size = task.result()
            except (requests.RequestException, RuntimeError, ValueError) as error:
                # Many independent sites: one that refuses or is down does not stop the others. The run still fails at the end.
                failures.append(f"{document['original_filename']}: {error}")
                log.error("[%d/%d] %s", index, len(listed), failures[-1])
                continue
            log.info("[%d/%d] %s %s", index, len(listed), document["original_filename"], "unchanged" if size is None else f"downloaded, {size} bytes")
    write_json(config.CATALOG_DIR / "files.json", [files[key] for key in sorted(files)])
    write_json(config.CATALOG_DIR / "documents.json", documents)
    log.info("%d files for %d documents", len(files), len(documents))
    if failures:
        raise RuntimeError(f"{len(failures)} documents were not downloaded: " + "; ".join(failures))
    return list(files.values())
