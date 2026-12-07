from app.services.indexing_policy import create_indexing_plan
from app.services.file_filter import filter_source_files
from fastapi import APIRouter, HTTPException
import httpx

from app.schemas.repository import RepositoryRequest
from app.services.github_service import (
    parse_github_url,
    get_repository,
    get_repository_tree
)

router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"]
)


# Reusable GitHub error handling
def github_call(function, *args):

    try:
        return function(*args)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except httpx.HTTPStatusError as e:

        status = e.response.status_code

        if status == 404:
            raise HTTPException(
                status_code=404,
                detail="Repository not found or inaccessible"
            )

        if status == 429 or (
            status == 403 and (
                e.response.headers.get("x-ratelimit-remaining") == "0"
                or e.response.headers.get("retry-after")
            )
        ):
            raise HTTPException(
                status_code=429,
                detail="GitHub API rate limit exceeded"
            )

        if status == 409:
            raise HTTPException(
                status_code=409,
                detail="Repository is empty or has a Git conflict"
            )

        raise HTTPException(
            status_code=502,
            detail="GitHub API request failed"
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="GitHub request timed out"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to GitHub"
        )


# Validate and retrieve public repository
def get_public_repository(url):

    owner, repo = github_call(parse_github_url, url)

    data = github_call(get_repository, owner, repo)

    if data.get("private"):
        raise HTTPException(
            status_code=403,
            detail="Private repositories not supported yet"
        )

    return owner, repo, data


# Repository connection endpoint
@router.post("/connect")
def connect_repository(request: RepositoryRequest):

    owner, repo, data = get_public_repository(request.url)

    return {
        "name": data["name"],
        "full_name": data["full_name"],
        "description": data["description"],
        "default_branch": data["default_branch"],
        "language": data["language"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"]
    }


# Repository files and folders endpoint
@router.post("/files")
def repository_files(request: RepositoryRequest):

    owner, repo, metadata = get_public_repository(request.url)

    branch = metadata["default_branch"]

    tree_data = github_call(
        get_repository_tree,
        owner,
        repo,
        branch
    )

    files = []
    folders = []

    for item in tree_data["tree"]:

        if item["type"] == "blob":

            files.append({
                "path": item["path"],
                "size": item.get("size", 0),
                "sha": item["sha"]
            })

        elif item["type"] == "tree":

            folders.append(item["path"])

    return {
        "repository": metadata["full_name"],
        "branch": branch,
        "total_files": len(files),
        "total_folders": len(folders),
        "truncated": tree_data["truncated"],
        "folders": folders,
        "files": files
    }
    
@router.post("/source-files")
def repository_source_files(request : RepositoryRequest):

    owner, repo , metadata = get_public_repository(request.url)

    branch = metadata["default_branch"]

    tree_data = github_call(
        get_repository_tree,
        owner,
        repo,
        branch
    )

    source_files = filter_source_files(tree_data["tree"])
    total_files = sum(
        1 for item in tree_data["tree"]
        if item["type"] == "blob"
    )

    return  {
        "repository": metadata["full_name"],
        "branch": branch,
        "total_files": total_files,
        "source_files_count": len(source_files),
        "excluded_files_count" : total_files - len(source_files),
        "truncated" : tree_data["truncated"],
        "source_files" : source_files
    }
    

@router.post("/index-plan")
def repository_index_plan(request: RepositoryRequest):

    owner, repo, metadata = get_public_repository(request.url)

    branch = metadata["default_branch"]

    tree_data = github_call(
        get_repository_tree,
        owner,
        repo,
        branch
    )

    source_files = filter_source_files(tree_data["tree"])

    plan = create_indexing_plan(source_files)

    return {
        "repository": metadata["full_name"],
        "branch": branch,
        "truncated": tree_data["truncated"],
        "partial_indexing": (
            tree_data["truncated"]
            or plan["partial_selection"]
        ),
        **plan
    }
