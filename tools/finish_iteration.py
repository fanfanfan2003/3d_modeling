"""Finish one checked iteration on the modeling branch, or retry the exact same release."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

BRANCH = "modeling/jiangyin"
REF = "refs/heads/" + BRANCH
VERSION = Path("VERSION")


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def next_version(current, bump):
    require(re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", current), "VERSION 格式有误")
    numbers = list(map(int, current.split(".")))
    i = ("major", "minor", "patch").index(bump)
    numbers[i] += 1
    return ".".join(map(str, numbers[:i + 1] + [0] * (2 - i)))


def remote_refs(*names):
    rows = git("ls-remote", "origin", REF, *names).splitlines()
    return {name: oid for oid, name in (row.split() for row in rows)}


def publish(message, bump, retry):
    require(Path(git("rev-parse", "--show-toplevel")) == Path.cwd(), "请在项目根目录运行")
    require(git("branch", "--show-current") == BRANCH, "当前分支需要是 " + BRANCH)
    require(git("remote", "get-url", "origin") == git("remote", "get-url", "--push", "origin"),
            "origin 的读取和发布地址不同，请先核对")
    for state in ("MERGE_HEAD", "rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD", "REVERT_HEAD"):
        require(not Path(git("rev-parse", "--git-path", state)).exists(), "请先完成正在进行的 Git 操作")
    head = git("rev-parse", "HEAD")
    current = git("show", "HEAD:VERSION")
    require(not git("status", "--porcelain", "--", "VERSION"), "VERSION 有手工修改")
    version = current if retry else next_version(current, bump)
    tag = "v" + version
    ref = "refs/tags/" + tag
    old_ref = "refs/tags/v" + current
    before = remote_refs(ref, ref + "^{}", old_ref, old_ref + "^{}")
    remote_head = before.get(REF)
    require(remote_head, "找不到远程建模分支")
    require(subprocess.run(["git", "merge-base", "--is-ancestor", remote_head, head]).returncode == 0,
            "远程分支有更新，请先获取并整合后再发布")
    if retry:
        require(git("rev-parse", ref + "^{}") == head, "当前提交不属于待重试的标签")
        if ref in before:
            require(before[ref] == git("rev-parse", ref) and remote_head == head, "同名远程版本不一致")
            print(tag, head, "已核对，无需重复推送")
            return
    else:
        require(before.get(old_ref + "^{}", before.get(old_ref)) == remote_head,
                "上次版本尚未同步，或分支另有变动，请核对远端并在需要时使用 --retry")
        require(not git("tag", "--list", tag) and ref not in before, "该标签已存在")
        require(message and message.strip(), "请提供本轮的变更说明")
        staged = git("diff", "--cached", "--name-only", "-z")
        require(staged, "没有已暂存的交付内容")
        require(not git("diff", "--name-only", "--", *staged.rstrip("\0").split("\0")),
                "暂存文件还有其他修改，请重新核对")
        # Validate the staged Git objects, independently of any untracked files.
        for entry in git("ls-files", "--stage", "-z", "--", *staged.rstrip("\0").split("\0")).split("\0"):
            if not entry:
                continue
            meta, path = entry.split("\t", 1)
            oid = meta.split()[1]
            require(int(git("cat-file", "-s", oid)) < 100 * 1024 * 1024, "单文件过大，请分包 " + path)
        VERSION.write_text(version + "\n", encoding="ascii")
        git("add", "--", "VERSION")
        git("commit", "-m", f"{tag} {message.strip()}")
        head = git("rev-parse", "HEAD")
        git("tag", "-a", tag, "-m", f"{tag} {message.strip()}", head)
    print("发布", tag, head, flush=True)
    subprocess.run(["git", "push", "--atomic", "--porcelain", "origin",
                    head + ":" + REF, ref + ":" + ref], check=True)
    after = remote_refs(ref, ref + "^{}")
    require(after.get(REF) == head and after.get(ref + "^{}") == head
            and after.get(ref) == git("rev-parse", ref), "远程版本与本地版本不一致")
    print("远端已核对", tag, head, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message", nargs="?")
    parser.add_argument("--bump", choices=("major", "minor", "patch"), default="minor")
    parser.add_argument("--retry", action="store_true", help="仅重试当前已标记版本")
    opts = parser.parse_args()
    try:
        publish(opts.message, opts.bump, opts.retry)
    except (ValueError, subprocess.CalledProcessError) as exc:
        print(f"发布未完成。{exc}", file=sys.stderr)
        sys.exit(1)
