from pathlib import PurePosixPath

MAX_SOURCE_FILES = 500
MAX_TOTAL_SIZE = 10 * 1024 * 1024

IMPORTANT_FILES = {
    "main.py",
    "app.py",
    "server.py",
    "index.js",
    "app.js",
    "server.js",
    "app.tsx",
    "index.tsx",
    "main.tsx",
    "main.java",
    "app.java",
    "application.java",

}

SOURCE_DIRECTORIES = {
    "src",
    "app",
    "backend",
    "frontend",
    "services",
    "controllers",
    "models",
    "routes",
    "api",
    "core"
}

EXCLUDE_DIRECTORIES = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    ".vscode",
    ".idea",
    ".claude",
    "dist",
    "build",
    ".agent",
}

PRIORITY_DIRECTORIES = {    "docs",
    "src/api",
    "src/services",
    "api/routes",
    "services/",
}
EXCLUDE_PATTERNS = {
    ".DS_Store",
    "Thumbs.db",
    "*.pyc",
    "*.pyo",
    "*.pyd",
    "*.log",
    "*.tmp",
    "*.swp",
    "*.swo",
    "*.bak",
    "*.old",
    "*.zip",
    "*.tar",
    "*.gz",
    "*.rar",
    "*.7z",
    "*.lock",
}
TEST_DIRECTORIES = {
    "tests",
    "test",
    "__tests__",
    "spec",
    "examples",
    "demo"
}

def get_file_priority(file):
    path = PurePosixPath(file["path"])

    name = path.name.lower()

    directories = {
        part.lower() for part in path.parts[:-1]
    }

    # priority 4: tests and examples
    if (
        directories & TEST_DIRECTORIES
        or name.startswith("test_")
        or name.endswith("_test.py")
        or ".test." in name
        or ".spec." in name
        or name.endswith("_test.java")
    ):
        return 4
    # priority 1: Applications entry point

    if name in IMPORTANT_FILES:
        return 1
    
    # priority 2: source directories
    if directories & SOURCE_DIRECTORIES:
        return 2
    # priority 3: other source files
    if name.endswith((".py", ".js", ".ts", ".tsx", ".java", ".go", ".rb", ".php", ".html", ".css", ".scss", ".less")):
        return 3

def create_indexing_plan(source_files):

    sorted_files = sorted(
        source_files,
        key = lambda file: (
            get_file_priority(file),
            file["path"]
        )
    )    

    selected_files = []
    total_size = 0

    skipped_by_size = 0
    skipped_by_count = 0

    for file in sorted_files:
        
        if len(selected_files) >= MAX_SOURCE_FILES:
            skipped_by_count += 1
            continue
        
        file_size = file["size"]

        if total_size + file_size > MAX_TOTAL_SIZE:
            skipped_by_size += 1
            continue

        selected_files.append(file)

        total_size += file_size
    
    return {
        "eligible_files" : len(source_files),
        "selected_files_count" : len(selected_files),
        "skipped_files_count" : len(source_files) - len(selected_files),
        "skipped_by_size" : skipped_by_size,
        "skipped_by_count" : skipped_by_count,
        "total_size_bytes" : total_size,
        "total_size_mb" : round(total_size / (1024 *1024) , 2),
        "partial_selection" : (len(selected_files) < len(source_files)),
        "selected_files" : selected_files,
    }
