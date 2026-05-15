"""Router for `wiki.geo_search`. Selects real or mock at import time based on env."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.wiki_tools.geo_search_mock import GeoSearchTool
else:
    from tools.wiki_tools.geo_search_real import GeoSearchTool

__all__ = ["GeoSearchTool"]
