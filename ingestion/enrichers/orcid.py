"""ORCID public API for author disambiguation."""
import logging
import urllib.request
import urllib.parse
import json

logger = logging.getLogger(__name__)

ORCID_BASE = "https://pub.orcid.org/v3.0"


def lookup_orcid_by_name(name: str) -> str | None:
    """Search ORCID public registry for an author by name. Returns ORCID iD or None."""
    params = urllib.parse.urlencode({"q": f'family-name:{name.split()[-1]} AND given-names:{name.split()[0]}'})
    url = f"{ORCID_BASE}/search/?{params}&rows=1"
    try:
        req = urllib.request.Request(
            url,
            headers={"Accept": "application/json", "User-Agent": "Papertrail/0.1"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            results = data.get("result", [])
            if results:
                orcid_id = results[0].get("orcid-identifier", {}).get("path")
                return orcid_id
    except Exception as exc:
        logger.debug("ORCID lookup failed for %s: %s", name, exc)
    return None


def fetch_orcid_profile(orcid_id: str) -> dict:
    """Fetch a researcher's ORCID profile summary."""
    url = f"{ORCID_BASE}/{orcid_id}/person"
    try:
        req = urllib.request.Request(
            url,
            headers={"Accept": "application/json", "User-Agent": "Papertrail/0.1"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except Exception as exc:
        logger.warning("ORCID profile fetch failed for %s: %s", orcid_id, exc)
        return {}


def get_affiliation(profile: dict) -> str | None:
    """Extract current affiliation from ORCID profile."""
    try:
        affiliations = profile.get("activities-summary", {}).get("employments", {}).get("affiliation-group", [])
        if affiliations:
            org = affiliations[0]["summaries"][0]["employment-summary"]["organization"]
            return org.get("name")
    except (KeyError, IndexError, TypeError):
        pass
    return None
