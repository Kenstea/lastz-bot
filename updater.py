"""Read-only GitHub release metadata. Executable auto-updates are disabled."""

import json
import ssl
import urllib.request
from typing import Optional, Tuple


def _normalize_version(v: str) -> Tuple[int, ...]:
    """Convert a version string like v1.2.3 into a tuple of ints."""
    if v is None:
        return ()
    v = v.strip().lstrip("vV")
    parts = v.split(".")
    out = []
    for p in parts:
        try:
            out.append(int(p))
        except ValueError:
            # ignore parts that are not numeric
            break
    return tuple(out)


def _compare_versions(a: str, b: str) -> int:
    """Compare two version strings.

    Returns:
        -1 if a < b
         0 if a == b
         1 if a > b
    """
    a_t = _normalize_version(a)
    b_t = _normalize_version(b)
    if a_t == b_t:
        return 0
    return -1 if a_t < b_t else 1


def get_latest_release(owner: str, repo: str, timeout: int = 10) -> Optional[dict]:
    """Fetch the latest GitHub release metadata."""
    url = f"https://api.github.com/repos/{owner}/{repo}/releases/latest"
    headers = {"User-Agent": "LastZBot-Updater"}

    # Fail closed if certificate validation or the request fails.
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(
            req, timeout=timeout, context=ssl.create_default_context()
        ) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (OSError, ValueError):
        return None


def find_asset_url(release: dict, name_contains: str) -> Optional[str]:
    """Find an asset URL whose name contains a given string."""
    if not release or "assets" not in release:
        return None
    for asset in release.get("assets", []):
        if name_contains.lower() in asset.get("name", "").lower():
            return asset.get("browser_download_url")
    return None


def check_for_update(
    current_version: str,
    owner: str,
    repo: str,
    asset_name_contains: str,
) -> Optional[dict]:
    """Check whether a newer version is available.

    Returns dict: {"remote_version", "asset_url"} if update found, else None.
    """
    release = get_latest_release(owner, repo)
    if not release:
        return None
    remote_version = release.get("tag_name")
    if remote_version is None:
        return None
    if _compare_versions(current_version, remote_version) >= 0:
        return None
    asset_url = find_asset_url(release, asset_name_contains)
    if not asset_url:
        return None
    return {"remote_version": remote_version, "asset_url": asset_url}


def download_file(url: str, dest_path: str, timeout: int = 30,
                  progress_callback=None) -> bool:
    """Deprecated: automatic installer downloads are intentionally disabled."""
    return False


def launch_installer(path: str, args: list = None) -> None:
    """Deprecated: do not execute a downloaded installer."""
    raise RuntimeError("Automatic installer execution is disabled; update manually.")


def download_and_launch(url: str, file_name: str, args: list = None) -> bool:
    """Deprecated: never download or execute an installer automatically."""
    return False
