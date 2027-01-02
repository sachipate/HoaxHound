import subprocess
from pathlib import PurePosixPath, PureWindowsPath

def get_diff(repo_path, baseline, candidate="HEAD", target="commit"):
    if target == "commit":
        command=["git", "diff", baseline, candidate, "--"]

    elif target == "working-tree":
        command=["git", "diff", baseline, "--"]

    else:
        raise ValueError("Invalid comparison target")
    
    try:
        result = subprocess.run(
            command,
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True,
            timeout=30
            )
        return result.stdout

    except subprocess.CalledProcessError as e:
        print("Invalid Git reference or failed Git command")

    except FileNotFoundError:
        print("Git executable or repository directory not found")

    except subprocess.TimeoutExpired:
        print("Command takes too long")

def get_file_at_commit(repo_path, commit, file_path):
    commit = resolve_commit(repo_path, commit)
    command = ["git", "show", f"{commit}:{file_path}"]

    try:
        result = subprocess.run(
            command,
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True,
            timeout=30
            )
        return result.stdout

    except subprocess.CalledProcessError as e:
        error_message=e.stderr or ""

        if "does not exist in" in error_message or "exists on disk, but not in" in error_message:
            return None
        
        raise GitOperationError(f"Failed to retrieve {file_path} from commit {commit}") from e

    except FileNotFoundError:
        raise GitOperationError("Git executable or repository directory not found")

    except subprocess.TimeoutExpired:
        raise GitOperationError("Command takes too long")

class GitOperationError(Exception):
    pass

def resolve_commit(repo_path, commit):
    command=["git", "rev-parse", "--verify", "--end-of-options", f"{commit}^{{commit}}"]

    try:
        result = subprocess.run(
            command,
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True,
            timeout=30
            )
        return result.stdout.strip()

    except subprocess.CalledProcessError as e:
        raise GitOperationError("Invalid commit reference or Git command failure") from e

    except FileNotFoundError as e:
        raise GitOperationError("Git executable or repository directory not found") from e

    except subprocess.TimeoutExpired as e:
        raise GitOperationError("Command takes too long") from e

def file_exists_at_commit(repo_path, commit, file_path):
    if not file_path:
        raise ValueError("File path cannot be empty")

    posix_path = PurePosixPath(file_path)
    windows_path = PureWindowsPath(file_path)

    if posix_path.is_absolute() or windows_path.is_absolute():
        raise ValueError("Absolute paths are not allowed")

    if ".." in posix_path.parts or ".." in windows_path.parts:
        raise ValueError("Path traversal is not allowed")
    
    commit=resolve_commit(repo_path, commit)

    command = [
        "git", "--literal-pathspecs", "ls-tree", "-z",
        "--full-tree", commit, "--", file_path
    ]

    try:
        result = subprocess.run(
            command,
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True,
            timeout=30
        )

        output=result.stdout.strip()

        if not output:
            return False

        parts=output.split(maxsplit=3)
        mode=parts[0]
        object_type=parts[1]

        if mode in {"100644", "100755"} and object_type=="blob":
            return True
        else:
            raise GitOperationError(f"Unsupported Git object at {file_path}")

    except subprocess.CalledProcessError as e:
        raise GitOperationError("Invalid commit reference or Git command failure") from e

    except FileNotFoundError as e:
        raise GitOperationError("Git executable or repository directory not found") from e

    except subprocess.TimeoutExpired as e:
        raise GitOperationError("Command takes too long") from e