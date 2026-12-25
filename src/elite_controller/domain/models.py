"""The controllers the plugin knows, by USB vendor and product id, and the short id that stands for an address.

`0B22` was read from a real controller; `0B13` and `0B20` are upstream facts (contracts/controller.md). Other devices of
the same maker, such as mice, must not appear.
"""

from __future__ import annotations

import hashlib

VENDOR = "045E"
MODELS = {"0B22": "ELITE 2", "0B13": "XBOX", "0B20": "XBOX ONE"}


def model_name(vendor: str, product: str) -> str | None:
    """The name to show, or None for a device that is not a known controller."""
    return MODELS.get(product.upper()) if vendor.upper() == VENDOR else None


def short_id(address: str) -> str:
    """Stands for a Bluetooth address in the settings. Not for logs or documents: who knows the maker's part of the
    address can find the rest by trying."""
    plain = address.replace(":", "").replace("-", "").upper()
    return hashlib.sha256(plain.encode("ascii", "replace")).hexdigest()[:8]
