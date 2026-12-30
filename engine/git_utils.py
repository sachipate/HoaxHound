import subprocess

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