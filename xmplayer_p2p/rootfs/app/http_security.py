"""Small, testable URL allow-list for the local HLS bridge."""
from __future__ import annotations

import re
import secrets
from urllib.parse import unquote, urlsplit


def authorized_resource(request_target: str, api_token: str) -> str | None:
    """Return one allowed resource only when its path carries the exact bearer token."""
    if not api_token:
        return None
    try:
        raw_path = urlsplit(request_target).path
    except ValueError:
        return None
    # Encoded separators can be normalized differently by HTTP stacks/proxies.
    if re.search(r"%(?:2f|5c)", raw_path, re.IGNORECASE):
        return None
    path = unquote(raw_path)
    if "\\" in path or "\x00" in path:
        return None

    parts = path.split("/")
    if len(parts) != 3 or parts[0] != "" or not parts[1] or not parts[2]:
        return None
    if not parts[1].isascii():
        return None
    if not secrets.compare_digest(parts[1], api_token):
        return None

    resource = "/" + parts[2]
    if resource in {"/health", "/index.m3u8"}:
        return resource
    if re.fullmatch(r"segment_[0-9]{5,}\.ts", parts[2]):
        return resource
    return None
