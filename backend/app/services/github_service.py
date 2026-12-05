import os
import re
import httpx
from urllib.parse import urlparse , quote


def parse_github_url(url):
    parsed = urlparse(url.strip())

    if parsed.scheme != "https" or parsed.netloc != "github.com":
        raise ValueError("Invalid GitHub URL")

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 2:
        raise ValueError("Invalid repository URL")

    owner = parts[0]
    repo = parts[1].removesuffix(".git")

    if not re.fullmatch(r"[A-Za-z0-9-]+", owner):
        raise ValueError("Invalid repository owner")

    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repo) or repo in (".", ".."):
        raise ValueError("Invalid repository name")

    return owner, repo

def _github_get(url , params=None):
    token = oos.getenv("GITHUB_TOKEN")

    headers = {
        "Accept" : "application/vnd.github+json"
    }
    if token :
        header["Authorization"] = f"Bearer {token}"

        response = httpx.get(
            url,
            headers = headers,
            params=params,
            timeout=20.0
        )
        response.raise_for_status()
        return response.json()


def get_repository(owner, repo):
    url = f"https://api.github.com/repos/{owner}/{repo}"

    # token = os.getenv("GITHUB_TOKEN")

    # headers = {
    #     "Accept": "application/vnd.github+json"
    # }

    # if token:
    #     headers["Authorization"] = f"Bearer {token}"

    # response = httpx.get(url, headers=headers, timeout=10.0)

    # response.raise_for_status()

    return response.json()

def get_repository_tree(owner , repo , branch):
    safe_branch = quote(branch , safe="")

    url = (
        f"https://api/github.com/repos"
        f"{owner}/{repo}/git/trees/{safe_branch}"
    )

    return _github_get(
        url ,
        params= {
            "recursive" : "1"
        }
    )

