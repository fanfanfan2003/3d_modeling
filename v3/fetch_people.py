"""Fetch the pinned CC0 assets needed only to rebuild pedestrians and bronzes.

Existing paths are verified, never reset. No third-party code is executed.
"""
import os
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
    ('mh', 'makehuman', 'a8bc2d54ff0ac92e78ff71431b1023eda42bf482',
     'makehuman/data/eyes/materials/brown_eye.png'),
    ('mpfb2', 'mpfb2', '33c2ef9af463d4e3c245026dfb5e27902584102c',
     'src/mpfb/data/textures/mpfb_lips.jpg'),
]


def git(path, *args):
    return subprocess.check_output(['git','-C',str(path),*args], text=True).strip()


def check(path, commit, sample):
    if not (path/'.git').exists() or git(path,'rev-parse','HEAD') != commit:
        raise RuntimeError(f'{path} is not at {commit}. No changes made to this checkout.')
    for name in ('LICENSE.ASSETS.md',sample):
        if not (path/name).is_file():
            raise FileNotFoundError(path/name)


def main():
    base = Path(os.environ.get('JIANGYIN_PEOPLE',ROOT/'work/v3/people')).resolve()
    base.mkdir(exist_ok=True,parents=True)
    for name,repo,commit,sample in SOURCES:
        target = base/name
        if not target.exists():
            with tempfile.TemporaryDirectory(dir=base) as parent:
                temp = Path(parent)/name
                temp.mkdir()
                git(temp,'init','--quiet')
                git(temp,'remote','add','origin',f'https://github.com/makehumancommunity/{repo}.git')
                git(temp,'fetch','--depth','1','origin',commit)
                git(temp,'checkout','--quiet','--detach','FETCH_HEAD')
                check(temp,commit,sample)
                temp.rename(target)
        check(target,commit,sample)
        print(name,commit,'OK')


if __name__ == '__main__':
    main()
