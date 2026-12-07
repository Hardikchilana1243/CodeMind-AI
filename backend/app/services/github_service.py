import base64
import os
import re
import httpx

from urllib.parse import urlparse, quote


# Validate GitHub repository URL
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


# Reusable authenticated GitHub API request
def _github_get(url, params=None):

    token = os.getenv("GITHUB_TOKEN")

    headers = {
        "Accept": "application/vnd.github+json"
    }

    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = httpx.get(
        url,
        headers=headers,
        params=params,
        timeout=20.0
    )

    response.raise_for_status()

    return response.json()


# Retrieve repository metadata
def get_repository(owner, repo):

    url = f"https://api.github.com/repos/{owner}/{repo}"

    return _github_get(url)


# Retrieve repository files and folders
def get_repository_tree(owner, repo, branch):

    safe_branch = quote(branch, safe="")

    url = (
        f"https://api.github.com/repos/"
        f"{owner}/{repo}/git/trees/{safe_branch}"
    )

    return _github_get(
        url,
        params={"recursive": "1"}
    )

#retrive file content
def get_file_content(owner , repo , sha):

    url = (
        f"https://api.github.com/repos/"
        f"{owner}/{repo}/git/blobs/{sha}"
    )

    data = _github_get(url)

    if data.get("encoding") != "base64":
        raise ValueError("Unsupported file encoding")
    
    encoded_content = data["content"]

    decoded_bytes = base64.b64decode(encoded_content)

    if len(decoded_bytes) > 256 * 1024:
        raise ValueError("File exceeds maximum allowed size")
    
    decoded_content = decoded_bytes.decode("utf-8")

    return decoded_content
