"""Deterministic ZIP packaging of explicitly supplied offline site assets."""
from io import BytesIO
from pathlib import PurePosixPath
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import re

def export_site(files: dict[str, bytes]) -> bytes:
    if "index.html" not in files or not files["index.html"]:
        raise ValueError("Nonempty index.html required")
    if len(files) > 2000 or sum(len(v) for v in files.values()) > 100_000_000:
        raise ValueError("Export exceeds prototype limits")
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, data in sorted(files.items()):
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_./-]+", name):
                raise ValueError("Invalid asset path")
            path = PurePosixPath(name)
            if path.is_absolute() or any(p in ("", ".", "..") for p in name.split("/")):
                raise ValueError("Unsafe asset path")
            if type(data) is not bytes:
                raise ValueError("Asset must be bytes")
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, data)
    return buffer.getvalue()
