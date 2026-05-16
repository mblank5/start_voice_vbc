"""Router for `wiki.web_search`. Selects real or mock at import time based on env."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.wiki_tools.web_search_mock import WebSearchTool
else:
    from tools.wiki_tools.web_search_real import WebSearchTool

__all__ = ["WebSearchTool"]
