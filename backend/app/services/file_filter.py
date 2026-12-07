from pathlib import PurePosixPath

SUPPORTED_EXTENSIONS = {
    ".py" : "python",
    ".js" : "javascript",
    ".jsx" : "Javascript" ,
     ".ts" : "typescript",
     ".tsx" : "Typescript",
     ".java" : "Java"
}


IGNORED_DIRECTORIES = {
    "node_modules" ,
    "__pycache__",
    ".git" , 
    ".venv",
    "dist" , 
    "build" ,
    "vendor",
    "coverage"
}

IGNORED_FILES = {
    ".env" , 
    "package-lock.json" ,
     "credentials.json",
     "secrets.json",
     "secrets.json",
     "credentails.py" ,
     "yarn.lock"
}

MAX_FILE_SIZE = 1024 * 256

def is_supported_file(item):
    if item["type"] != "blob" :
        return False
    
    # Exclude symbolic Links

    if item.get("mode") == "120000":
        return False
    
    path = PurePosixPath(item["path"])

    # Exclude Ignored Files

    if any(
        part.lower() in IGNORED_DIRECTORIES
        for part in path.parts[:-1]
    ):
        return False

    if path.name.lower() in IGNORED_FILES:
        return False
    
    if path.name.lower().startswith(".env."):
        return False

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return False

    if item.get("size" , 0)  > MAX_FILE_SIZE:
        return False
    
    return True 

def filter_source_files(tree):

    files = []

    for item in tree:
        if is_supported_file(item):

            extension = PurePosixPath(item["path"]).suffix.lower()

            files.append( {
                "path" : item["path"],
                "size" : item.get("size" , 0),
                "sha" : item["sha"],
                "language" : SUPPORTED_EXTENSIONS[extension]
            })
    return files