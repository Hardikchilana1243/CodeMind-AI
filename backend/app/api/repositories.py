from fastapi import APIRouter , HTTPException
import httpx

from app.schemas.repository import RepositoryRequest
from app.services.github_service import (
    parse_github_url,
    get_repository
)

router = APIRouter(prefix="/repositories" , tags=["Repositories"])

@router.post("/connect")
def connect_repository(request: RepositoryRequest):

    try:
        owner , repo = parse_github_url(request.url)

        data = get_repository(owner , repo)
    
    except ValueError as e:
        raise HTTPException(status_code=400 , detail=str(e))
    
    except https.HTTPStatusError as e:
        status = e.response.status_code

        if status == 404:
            raise HTTPException(
                status_code = 404,
                detail = "Repository not found or inaccesible"
            )

        if status == 429 or (
            status == 403 and
            e.response.headers.get("X-Ratelimit-remaining") == "0"
        ):
            raise HTTPException(
                status_code = 429,
                detail = "Github API rate limit exceeded."
            )
            raise HTTPException(
                status_code = 502,
                detail = "Github API request failed."
            )  
    except httpx.TimeoutException:
        raise HTTPException(
            status_code = 504,
            detail = "GitHub  request timed out"
        )    

    except httpx.RequestError:
        raise HTTPException(
            status_code = 502,
            detail = "Unable to connect to GitHub"
        )     

    if(data.get("private")):
        raise HTTPException(
            status_code=403,
            detail="Private repositories are not supported yet"
        )    
    return {
        "name": data["name"],
        "full_name": data["full_name"],
        "description": data["description"],
        "default_branch": data["default_branch"],
        "language": data["language"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"]
    }