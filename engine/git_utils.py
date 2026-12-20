import subprocess

def get_diff(repo_path, baseline, candidate="HEAD"):
    try:
        result = subprocess.run(
            ["git", "diff", baseline, candidate],
            timeout=30,
            check=True,
            capture_output=True,
            text=True,
            cwd=repo_path,
        )
        return result.stdout

    except subprocess.CalledProcessError as e:
        print("Invalid Git reference or failed Git command")

    except FileNotFoundError:
        print("Git executable or repository directory not found")

    except subprocess.TimeoutExpired:
        print("Command takes too long")