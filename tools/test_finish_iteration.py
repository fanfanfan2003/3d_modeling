"""Simulate annotated releases and recovery using an isolated bare Git repository."""
import subprocess as sp
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("finish_iteration.py")


class Release(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name)
        self.git("init", "-q", "-b", "modeling/jiangyin")
        self.git("config", "user.email", "test@example.org")
        self.git("config", "user.name", "release test")
        (self.cwd / "VERSION").write_text("1.0.0\n")
        self.git("add", "VERSION")
        self.git("commit", "-m", "v1")
        self.git("tag", "-a", "v1.0.0", "-m", "test")
        self.git("init", "--bare", "-q", "remote.git")
        self.git("remote", "add", "origin", "./remote.git")
        self.git("push", "origin", "HEAD", "--tags")

    def git(self, *args):
        return sp.check_output(["git", *args], cwd=self.cwd, text=True, stderr=sp.PIPE).strip()

    def release(self, *args, ok=True):
        result = sp.run([sys.executable, str(SCRIPT), *args], cwd=self.cwd, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)

    def stage(self):
        (self.cwd/"实景").write_text("model")
        (self.cwd/"ignore").write_text("unrelated")
        self.git("add", "--", "实景")

    def test_numbering_and_selection(self):
        self.release("空提交", ok=False)
        self.stage()
        self.release("大版本", "--bump", "major")
        self.assertEqual(self.git("show", "HEAD:VERSION"), "2.0.0")
        self.assertNotIn("ignore", self.git("ls-tree", "-r", "--name-only", "HEAD"))
        self.assertEqual(self.git("rev-parse", "v2.0.0^{}"), self.git("rev-parse", "origin/modeling/jiangyin"))
        self.release("--retry")
        self.git("rm", "实景")
        self.release("移除模型")
        self.assertEqual(self.git("show", "HEAD:VERSION"), "2.1.0")

    def test_retry(self):
        self.stage()
        hook = self.cwd/"remote.git/hooks/pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.release("修复", "--bump", "patch", ok=False)
        self.assertNotIn("v1.0.1", self.git("ls-remote", "origin"))
        self.assertEqual(self.git("show", "HEAD:VERSION"), "1.0.1")
        hook.write_text("#!/bin/sh\nexit 0\n")
        self.release("--retry")
        self.assertEqual(self.git("rev-parse", "origin/modeling/jiangyin"), self.git("rev-parse", "v1.0.1^{}"))

    def test_reject_collision(self):
        self.stage()
        self.git("push","origin","HEAD:refs/tags/v1.1.0")
        self.release("重名标签", ok=False)
        self.assertEqual(self.git("show","HEAD:VERSION"), "1.0.0")


if __name__ == "__main__":
    unittest.main()
