import unittest
import tempfile
import subprocess
from pathlib import Path
from unittest.mock import patch
from engine.git_utils import get_diff, get_file_at_commit
from engine.git_utils import GitOperationError, resolve_commit, file_exists_at_commit

class TestGitUtils(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repo_path = Path(self.temp_dir.name)

        run_git(self.repo_path, "init")

        run_git(self.repo_path, "config", "user.name", "HoaxHound Test")
        run_git(self.repo_path, "config", "user.email", "test@hoaxhound.local")

        example_path = self.repo_path / "example.py"
        example_path.write_text('print("original")\n', encoding="utf-8")

        run_git(self.repo_path, "add", "example.py")
        run_git(self.repo_path, "commit", "-m", "Initial commit")

        self.baseline = run_git(self.repo_path, "rev-parse", "HEAD").strip()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_committed_comparison(self):
        example_path = self.repo_path / "example.py"
        example_path.write_text('print("modified")\n')

        run_git(self.repo_path, "add", "example.py")
        run_git(self.repo_path, "commit", "-m", "Update example.py")

        diff = get_diff(self.repo_path, self.baseline, "HEAD")

        self.assertIn('-print("original")', diff)
        self.assertIn('+print("modified")', diff)

    def test_working_tree_comparison(self):
        example_path=self.repo_path/"example.py"
        example_path.write_text('print("working tree change")\n', encoding="utf-8")

        diff=get_diff(self.repo_path, self.baseline, target="working-tree")

        self.assertIn('-print("original")', diff)
        self.assertIn('+print("working tree change")', diff)

    def test_staged_comparison(self):
        example_path=self.repo_path/"example.py"
        example_path.write_text('print("modified")\n', encoding="utf-8")

        run_git(self.repo_path, "add", "example.py")

        diff=get_diff(self.repo_path, self.baseline, target="working-tree")
        
        self.assertIn('-print("original")', diff)
        self.assertIn('+print("modified")', diff)

    def test_commit_mode_ignores_uncommitted_changes(self):
        example_path=self.repo_path/"example.py"
        example_path.write_text('print("modified")\n', encoding="utf-8")

        diff=get_diff(self.repo_path, self.baseline, target="commit")

        self.assertEqual("", diff)

    def test_invalid_comparison_target(self):
        with self.assertRaises(ValueError):
            get_diff(self.repo_path, self.baseline, target="invalid")

    def test_get_file_at_commit(self):
        example_path=self.repo_path/"example.py"
        example_path.write_text('print("modified")\n', encoding="utf-8")

        text=get_file_at_commit(self.repo_path, self.baseline, "example.py")

        self.assertEqual('print("original")\n', text)

    def test_get_missing_file_at_commit(self):
        text=get_file_at_commit(self.repo_path, self.baseline, "nonexistent.py")
        self.assertIsNone(text)

    def test_get_file_at_invalid_commit(self):
        with self.assertRaises(GitOperationError):
            get_file_at_commit(
                self.repo_path,
                "nonexistent-commit",
                "example.py"
            )

    def test_get_empty_file_at_commit(self):
        empty_path=self.repo_path/"empty.py"
        empty_path.write_text("")

        run_git(self.repo_path, "add", "empty.py")
        run_git(self.repo_path, "commit", "-m", "Add empty file")

        contents=get_file_at_commit(self.repo_path, "HEAD", "empty.py")

        self.assertEqual("", contents)

    def test_get_file_at_different_commits(self):
        example_path=self.repo_path/"example.py"
        example_path.write_text('print("modified")\n', encoding="utf-8")

        run_git(self.repo_path, "add", "example.py")
        run_git(self.repo_path, "commit", "-m", "Change example.py")

        original_contents=get_file_at_commit(self.repo_path, self.baseline, "example.py")
        modified_contents=get_file_at_commit(self.repo_path, "HEAD", "example.py")

        self.assertEqual('print("original")\n', original_contents)
        self.assertEqual('print("modified")\n', modified_contents)

    def test_resolve_head(self):
        resolved = resolve_commit(self.repo_path, "HEAD")

        self.assertEqual(self.baseline, resolved)

    def test_resolve_commit_hash(self):
        resolved = resolve_commit(self.repo_path, self.baseline)

        self.assertEqual(self.baseline, resolved)

    def test_resolve_invalid_commit(self):
        with self.assertRaises(GitOperationError):
            resolve_commit(self.repo_path, "nonexistent-commit")

    def test_get_file_at_commit_unexpected_git_failure(self):
        error = subprocess.CalledProcessError(
            returncode=128,
            cmd=["git", "show"],
            stderr="Unexpected Git failure"
        )

        with patch(
            "engine.git_utils.resolve_commit",
            return_value=self.baseline
        ), patch(
            "engine.git_utils.subprocess.run",
            side_effect=error
        ):
            with self.assertRaises(GitOperationError):
                get_file_at_commit(
                    self.repo_path,
                    self.baseline,
                    "example.py"
                )

    def test_get_file_at_commit_timeout(self):
        error = subprocess.TimeoutExpired(
            cmd=["git", "show"],
            timeout=30
        )
        with patch(
            "engine.git_utils.resolve_commit",
            return_value=self.baseline
        ), patch(
            "engine.git_utils.subprocess.run",
            side_effect=error
        ):
            with self.assertRaises(GitOperationError):
                get_file_at_commit(
                    self.repo_path,
                    self.baseline,
                    "example.py"
                )

    def test_get_file_at_commit_missing_git(self):
        error = FileNotFoundError("Git executable not found")
        with patch(
            "engine.git_utils.resolve_commit",
            return_value=self.baseline
        ), patch(
            "engine.git_utils.subprocess.run",
            side_effect=error
        ):
            with self.assertRaises(GitOperationError):
                get_file_at_commit(
                    self.repo_path,
                    self.baseline,
                    "example.py"
                )

    def test_file_exists_at_commit(self):
        self.assertTrue(
            file_exists_at_commit(
                self.repo_path,
                self.baseline,
                "example.py"
            )
        )

    def test_file_exists_at_commit_missing_file(self):
        result=file_exists_at_commit(self.repo_path, self.baseline, "nonexistent.py")
        self.assertFalse(result)

    def test_file_exists_at_commit_empty_file(self):
        empty_path=self.repo_path/"empty.py"
        empty_path.touch()
        
        run_git(self.repo_path, "add", "empty.py")
        run_git(self.repo_path, "commit", "-m", "Created empty.py")

        result=file_exists_at_commit(self.repo_path, "HEAD", "empty.py")

        self.assertTrue(result)

    def test_file_exists_at_commit_directory(self):
        directory = self.repo_path / "sample"
        directory.mkdir()

        (directory / "example.py").write_text("print('hello')")

        run_git(self.repo_path, "add", "sample")
        run_git(self.repo_path, "commit", "-m", "test: add sample directory")

        with self.assertRaises(GitOperationError):
            file_exists_at_commit(
                self.repo_path,
                "HEAD",
                "sample"
            )

    def test_file_exists_at_commit_special_filename(self):
        special_path = self.repo_path / "[sample].py"
        special_path.write_text("print('hello')")

        run_git(self.repo_path, "add", "[sample].py")
        run_git(self.repo_path, "commit", "-m", "test: add special filename")

        result = file_exists_at_commit(
            self.repo_path,
            "HEAD",
            "[sample].py"
        )

        self.assertTrue(result)

    def test_file_exists_at_commit_unexpected_git_failure(self):
        error = subprocess.CalledProcessError(
            returncode=128,
            cmd=["git", "ls-tree"],
            stderr="Unexpected Git failure"
        )

        with patch(
            "engine.git_utils.resolve_commit",
            return_value=self.baseline
        ), patch(
            "engine.git_utils.subprocess.run",
            side_effect=error
        ):
            with self.assertRaises(GitOperationError):
                file_exists_at_commit(
                    self.repo_path,
                    self.baseline,
                    "example.py"
                )

    def test_file_exists_at_commit_invalid_commit(self):
        with self.assertRaises(GitOperationError):
            file_exists_at_commit(
                self.repo_path,
                "nonexistent-commit",
                "example.py"
            )

    def test_file_exists_at_commit_symlink(self):
        target = self.repo_path / "example.py"
        target.write_text("print('hello')")

        link = self.repo_path / "link.py"
        link.symlink_to(target.name)

        run_git(self.repo_path, "add", "example.py", "link.py")
        run_git(self.repo_path, "commit", "-m", "test: add symbolic link")

        with self.assertRaises(GitOperationError):
            file_exists_at_commit(
                self.repo_path,
                "HEAD",
                "link.py"
            )

    def test_file_exists_at_commit_submodule(self):
        with tempfile.TemporaryDirectory() as sub_temp_dir:
            sub_repo=Path(sub_temp_dir)

            run_git(sub_repo, "init")
            run_git(sub_repo, "config", "user.name", "HoaxHound Test")
            run_git(sub_repo, "config", "user.email", "test@hoaxhound.local")

            (sub_repo / "sub.py").write_text("print('sub')\n", encoding="utf-8")
            run_git(sub_repo, "add", "sub.py")
            run_git(sub_repo, "commit", "-m", "Initial submodule commit")

            subprocess.run(
                [
                    "git",
                    "-c",
                    "protocol.file.allow=always",
                    "-C",
                    str(self.repo_path),
                    "submodule",
                    "add",
                    str(sub_repo),
                    "sub_module",
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            run_git(self.repo_path, "add", ".gitmodules", "sub_module")
            run_git(self.repo_path, "commit", "-m", "test: add submodule")

            with self.assertRaises(GitOperationError):
                file_exists_at_commit(self.repo_path, "HEAD", "sub_module")

    def test_file_exists_at_commit_empty_path(self):
        with self.assertRaises(ValueError):
            file_exists_at_commit(self.repo_path, "HEAD", "")

    def test_file_exists_at_commit_path_traversal(self):
        with self.assertRaises(ValueError):
            file_exists_at_commit(self.repo_path, "HEAD", "../")
            file_exists_at_commit(self.assertRaises, "HEAD", "..\\")

    def test_file_exists_at_commit_posix_absolute_path(self):
        with self.assertRaises(ValueError):
            file_exists_at_commit(self.repo_path, "HEAD", "/outside/file.py")

    def test_file_exists_at_commit_windows_absolute_path(self):
        with self.assertRaises(ValueError):
            file_exists_at_commit(self.repo_path, "HEAD", r"C:\outside\file.py")

    def test_file_exists_at_commit_nested_path(self):
        nested_dir = self.repo_path / "pkg" / "subpkg"
        nested_dir.mkdir(parents=True)

        nested_file = nested_dir / "module.py"
        nested_file.write_text('print("nested")\n', encoding="utf-8")

        rel_path = "pkg/subpkg/module.py"
        run_git(self.repo_path, "add", rel_path)
        run_git(self.repo_path, "commit", "-m", "test: add nested file")

        result = file_exists_at_commit(self.repo_path, "HEAD", rel_path)

        self.assertTrue(result)

    def test_file_exists_at_commit_timeout(self):
        error = subprocess.TimeoutExpired(
            cmd=["git", "ls-tree"],
            timeout=30
        )

        with patch("engine.git_utils.resolve_commit", return_value=self.baseline), \
            patch("engine.git_utils.subprocess.run", side_effect=error):

            with self.assertRaises(GitOperationError):
                file_exists_at_commit(
                    self.repo_path,
                    self.baseline,
                    "example.py"
                )

    def test_file_exists_at_commit_missing_git(self):
        error = FileNotFoundError("Git executable not found")

        with patch("engine.git_utils.resolve_commit", return_value=self.baseline), \
            patch("engine.git_utils.subprocess.run", side_effect=error):

            with self.assertRaises(GitOperationError):
                file_exists_at_commit(
                    self.repo_path,
                    self.baseline,
                    "example.py"
                )

def run_git(repo_path, *args):
    result = subprocess.run(
        ["git", "-C", str(repo_path), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout