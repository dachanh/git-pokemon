"""Fetch a sprite and turn it into something an SVG can carry on its own.

GitHub proxies every image in a README and blocks whatever that image tries to
load, so a sprite referenced by URL would render as a blank box. The bytes have
to travel inside the file, as a data URI.

Nothing is vendored here: this repository ships no artwork. See NOTICE.md.
"""
from __future__ import annotations

import base64
import urllib.error
import urllib.request

MIRROR = ("https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/"
          "{shiny}{id}.png")
UA = "git-pokemon (+https://github.com/dachanh/git-pokemon)"


def url_for(sprite_id, shiny: bool = False, template: str = MIRROR) -> str:
    return template.format(id=sprite_id, shiny="shiny/" if shiny else "")


def fetch(sprite_id, shiny: bool = False, template: str = MIRROR) -> bytes:
    url = url_for(sprite_id, shiny, template)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if shiny and e.code == 404:          # not every form has a shiny sprite
            return fetch(sprite_id, False, template)
        raise SystemExit(f"could not fetch sprite {sprite_id}: HTTP {e.code}") from None


def data_uri(png: bytes) -> str:
    return "data:image/png;base64," + base64.b64encode(png).decode()
