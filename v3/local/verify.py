"""Offline validation of a released scene set. Needs only Python 3.10+."""
from pathlib import Path
import hashlib
import sys

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT/'v3/model/SHA256SUMS'


def digest(path):
    sha = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024*1024), b''):
            sha.update(block)
    return sha.hexdigest()


def main():
    if sys.argv[1:] == ['--record']:
        files = sorted((ROOT/'v3/model').rglob('*.blend'))
        for year in ('2017','2025'):
            if ROOT/f'v3/model/jiangyin-{year}.blend' not in files:
                raise SystemExit('Missing master for '+year)
        MANIFEST.write_text(''.join(f'{digest(p)}  {p.relative_to(ROOT).as_posix()}\n' for p in files),
                            encoding='utf-8',newline='\n')
        print('Recorded',len(files),'files')
        return
    if sys.argv[1:]:
        raise SystemExit('Usage: python v3/local/verify.py [--record]')
    items = MANIFEST.read_text(encoding='utf-8').splitlines()
    bad = []
    for row in items:
        expected,name = row.split('  ',1)
        file = (ROOT/name).resolve()
        if not file.is_relative_to((ROOT/'v3/model').resolve()) or file.suffix!='.blend':
            raise ValueError('Unexpected path in manifest')
        if not file.is_file() or digest(file)!=expected:
            bad.append(name)
    if bad or not items:
        raise SystemExit('Missing or changed model files: '+', '.join(bad))
    print(f'OK: {len(items)} model files match SHA-256')


if __name__=='__main__':
    main()
