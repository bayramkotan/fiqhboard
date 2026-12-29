"""Open Islamic Repo (openislamicrepo.com): a catalog of Islamic works in which every work has a permanent id,
``oir-NNNNNN``, and a page at ``https://openislamicrepo.com/<id>``. Each work fiqhboard quotes carries both, as
``oir`` and ``oir_url`` in works.json (and the Siyar in scholars.json), matched on the exact OpenITI edition the
positions are quoted from."""

from __future__ import annotations

import re

SITE = "https://openislamicrepo.com"
ID = re.compile(r"oir-\d{6}")


def url(oir_id: str) -> str:
    """The work's permanent page."""
    return f"{SITE}/{oir_id}"


def of(work: dict) -> tuple[str, str] | None:
    """(id, link) of a work, or None when it has no OIR id."""
    oir_id = (work or {}).get("oir")
    if not oir_id:
        return None
    return oir_id, (work.get("oir_url") or url(oir_id))


def label(work: dict) -> str:
    """'OIR oir-000053 · https://openislamicrepo.com/oir-000053', or '' without an id."""
    found = of(work)
    return f"OIR {found[0]} · {found[1]}" if found else ""
