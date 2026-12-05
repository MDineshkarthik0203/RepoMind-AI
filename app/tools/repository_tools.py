import os
from pathlib import Path
from datetime import datetime
import fnmatch
from packaging.requirements import Requirement
import tomllib
import json

def get_repository_structure(repo_path: str):

    if not os.path.isdir(repo_path):
        raise ValueError(f"Invalid repository path: {repo_path}")

    structure = {}

    ignored_dirs = {
        ".git",
        ".venv",
        "__pycache__",
        "node_modules",
        ".idea",
        ".vscode"
    }

    for root, dirs, files in os.walk(repo_path):

        dirs[:] = [d for d in dirs if d not in ignored_dirs]

        relative_root = os.path.relpath(root, repo_path)

        structure[relative_root] = [
    {
        "name": f,
        "extension": os.path.splitext(f)[1]
    }
    for f in files
]

    return structure

def read_file(repo_path:str,file_path:str):
    repo=Path(repo_path).resolve()
    if not repo.is_dir():
        raise ValueError(f"Invalid repository path: {repo_path}")
    target_file=(repo/file_path).resolve()
    if not target_file.is_relative_to(repo):
        raise ValueError(f"Access outside the repository is not allowed")
    if not target_file.is_file():
        raise ValueError(f"File not found: {file_path}")
    
    with open(target_file, "r", encoding="utf-8") as f:
        return f.read()


def search_code(repo_path:str,keyword:str):
    if not os.path.isdir(repo_path):
        raise ValueError(f"Invalid repository path: {repo_path}")
    matches = []
    ignored_dirs = {
        ".git",
        ".venv",
        "__pycache__",
        "node_modules",
        ".idea",
        ".vscode"
    }
    supported_extensions = (
        ".py", ".js", ".ts", ".java",
        ".cpp", ".c", ".cs", ".html",
        ".css", ".json"
    )
    for root,dirs,files in os.walk(repo_path):
        dirs[:] = [
            d for d in dirs if d not in ignored_dirs
        ]
        for filename in files:
            if not filename.endswith(supported_extensions):
                continue
            file_path=os.path.join(root,filename)
            try:
                with open(file_path,"r",encoding="utf-8") as f:
                    for line_number,line in enumerate(f,start=1):
                        if keyword.lower() in line.lower():
                            matches.append({
                                "file_path":os.path.relpath(file_path,repo_path),
                                "line_number":line_number,
                                "code":line.strip()
                            })
            except (UnicodeDecodeError,OSError):
                continue
            return matches

        


def get_file_info(repo_path: str, file_path: str):

    if not os.path.isdir(repo_path):
        raise ValueError(f"Invalid repository path: {repo_path}")

    repo_path = os.path.realpath(repo_path)
    full_path = os.path.realpath(
        os.path.join(repo_path, file_path)
    )

    if os.path.commonpath([repo_path, full_path]) != repo_path:
        raise ValueError("Access outside repository is not allowed")

    if not os.path.isfile(full_path):
        raise ValueError(f"File not found: {file_path}")

    stats = os.stat(full_path)
    return {
        "file_name": os.path.basename(full_path),
        "file_path": os.path.relpath(full_path, repo_path),
        "extension": os.path.splitext(full_path)[1],
        "size_bytes": stats.st_size,
        "size_kb": round(stats.st_size / 1024, 2),
        "last_modified": datetime.fromtimestamp(
            stats.st_mtime
        ).strftime("%Y-%m-%d %H:%M:%S"),
        "is_file": os.path.isfile(full_path)
    }

def find_files(repo_path:str,pattern:str):
    if not os.path.isdir(repo_path):
        raise ValueError(f"Invalid repository path : {repo_path}")
    if not pattern:
        raise ValueError("pattern cannot be empty")
    ignored_dirs = {
            ".git",
            ".venv",
            "__pycache__",
            "node_modules",
            ".idea",
            ".vscode"
        }
    supported_extensions = (
            ".py", ".js", ".ts", ".java",
            ".cpp", ".c", ".cs", ".html",
            ".css", ".json"
        )
    for root,dirs,files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in ignored_dirs]
        for filename in files:
            if not filename.endswith(supported_extensions):
                continue
            if fnmatch.fnmatch(filename,pattern):
                yield os.path.relpath(
                    os.path.join(root,filename),repo_path

                )

def get_requirements(repo_path:str):
    requirements_file=os.path.join(repo_path,"requirements.txt")
    if not os.path.isfile(requirements_file):
        raise ValueError("requirements.txt not found in the repository root")
    dependencies=[]
    with open(requirements_file,"r",encoding="utf-8") as f:
        for line in f:
            line=line.strip()
            if line is not None and line and not line.startswith("#"):
                requirement = Requirement(line)
                dependencies.append({
                    "name": requirement.name,
                    "version": str(requirement.specifier) or None
                })
    return dependencies


def get_project_dependencies(repo_path:str):
        pyproject_file=os.path.join(repo_path,"pyproject.toml")
        if not os.path.isfile(pyproject_file):
            raise ValueError("pyproject.toml not found in the repository root")
        
        try:
            with open(pyproject_file,"rb") as f:
                pyproject_data=tomllib.load(f)
                raw_dependencies=(pyproject_data.get("project",{})).get("dependencies",{})
                dependencies=[]
                for line in raw_dependencies:
                    requirement=Requirement(line)
                    dependencies.append({
                        "name":requirement.name,
                        "version":str(requirement.specifier) or None
                    })
                return dependencies
        except tomllib.TOMLDecodeError as e:
            raise ValueError(f"Error parsing pyproject.toml: {e}")


def get_package_json_dependencies(repo_path:str):
    package_json_file=os.path.join(repo_path,"package.json")
    if not os.path.isfile(package_json_file):
        raise ValueError("package.json not found in the repository root")
    with open(package_json_file,"r",encoding="utf-8") as f:
        try:
            package=json.load(f)
            production_dependencies=package.get("dependencies",{})
            development_dependencies=package.get("devDependencies",{})

            dependencies=[]
            for name, version in production_dependencies.items():
                dependencies.append({
                    "name":name,
                    "version":version,
                    "type":"production"
                })
            for name, version in development_dependencies.items():
                dependencies.append({
                    "name":name,
                    "version":version,
                    "type":"development"
                })
            return dependencies
        except json.JSONDecodeError as e:
            raise ValueError(f"Error parsing package.json: {e}")
        
def get_all_dependencies(repo_path:str):
    requirement_file=os.path.join(repo_path,"requirements.txt")
    pyproject_file=os.path.join(repo_path,"pyproject.toml")
    package_json_file=os.path.join(repo_path,"package.json")
    if not os.path.isfile(requirement_file) and not os.path.isfile(pyproject_file) and not os.path.isfile(package_json_file):
        raise ValueError("No recognized dependency files found in the repository root")
    dependencies = []
    try:
        if os.path.isfile(requirement_file):
            
            for dep in get_requirements(repo_path):
                dependencies.append({
                    "name":dep["name"],
                    "version":dep["version"],
                    "source":"requirements.txt"
                })
        if os.path.isfile(pyproject_file):
            for dep in get_project_dependencies(repo_path):
                dependencies.append({
                    "name":dep["name"],
                    "version":dep["version"],
                    "source":"pyproject.toml"
                })
        if os.path.isfile(package_json_file):
            for dep in get_package_json_dependencies(repo_path):
                dependencies.append({
                    "name":dep["name"],
                    "version":dep["version"],
                    "type":dep["type"],
                    "source":"package.json"
            })
        return dependencies
    except ValueError as e:
        raise ValueError(f"Error retrieving dependencies: {e}")
    