"""CrossRef REST API client for metadata enrichment."""
import logging
import time
import urllib.request
import urllib.parse
import json

from api.config import get_settings

logger = logging.getLogger(__name__)

CROSSREF_BASE = "https://api.crossref.org/works"


class CrossRefClient:
    def __init__(self):
        settings = get_settings()
        self.mailto = settings.CROSSREF_MAILTO
        self._last_call = 0.0
        self._min_interval = 0.1  # 10 req/s polite limit

    def fetch(self, doi: str) -> dict | None:
        self._throttle()
        encoded = urllib.parse.quote(doi, safe="")
        url = f"{CROSSREF_BASE}/{encoded}?mailto={self.mailto}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"Papertrail/0.1 (mailto:{self.mailto})"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode())
                    return data.get("message", {})
                return None
        except Exception as exc:
            logger.warning("CrossRef fetch failed for %s: %s", doi, exc)
            return None

    def search(self, query: str, rows: int = 5) -> list[dict]:
        self._throttle()
        params = urllib.parse.urlencode({
            "query": query,
            "rows": rows,
            "mailto": self.mailto,
        })
        url = f"{CROSSREF_BASE}?{params}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"Papertrail/0.1 (mailto:{self.mailto})"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode())
                    return data.get("message", {}).get("items", [])
        except Exception as exc:
            logger.warning("CrossRef search failed: %s", exc)
        return []

    def _throttle(self):
        elapsed = time.monotonic() - self._last_call
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)
        self._last_call = time.monotonic()
