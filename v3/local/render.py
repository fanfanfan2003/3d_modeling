"""Laptop-side launcher. Python 3.12, official Blender and MCP for Blender.

Invokes the project's MCP client only. All scene operations run in a temporary
Blender worker and are never saved to the input file.
"""
import argparse
import datetime
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
LEVELS = {'probe':(0,0), 'smoke':(416,2), 'preview':(1440,48),
          'final':(3840,128), 'detail':(4096,256)}


def blender_path(explicit=None):
    if explicit:
        candidate = Path(explicit).expanduser().resolve()
        if candidate.is_file():
            return candidate
        raise FileNotFoundError(f'Blender path unavailable: {candidate}')
    binary = shutil.which('blender')
    if binary:
        return Path(binary).resolve()
    if os.name=='nt':
        folders = [Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'Blender Foundation',
                   Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Programs'/'Blender Foundation']
        installs = [p for folder in folders for p in folder.glob('Blender */blender.exe')]
        if installs:
            def key(path):
                return tuple(int(n) for n in re.findall(r'\d+',path.parent.name))
            return max(installs,key=key).resolve()
    raise FileNotFoundError('Set --blender to the location of your Blender executable.')


def accelerator():
    """NVIDIA's own memory figures are in MiB. Return null when the utility is absent."""
    path = shutil.which('nvidia-smi')
    if path is None and os.name=='nt':
        for prefix in [Path(os.environ.get('WINDIR','C:/Windows'))/'System32',
                       Path(os.environ.get('ProgramFiles','C:/Program Files'))/'NVIDIA Corporation/NVSMI']:
            if (prefix/'nvidia-smi.exe').is_file():
                path=str(prefix/'nvidia-smi.exe')
                break
    if not path:
        return None
    try:
        result=subprocess.check_output([path,'--query-gpu=name,driver_version,memory.total,memory.free',
                                        '--format=csv,noheader,nounits'],text=True,timeout=15)
        boards=[]
        for line in result.splitlines():
            model,driver,mem,free = [q.strip() for q in line.rsplit(',',3)]
            boards.append(dict(name=model,driver=driver,total_MiB=int(mem),free_MiB=int(free)))
        return boards
    except (subprocess.SubprocessError,OSError,ValueError):
        return None


def source(year,edition):
    for v in (['v3','v2'] if edition=='auto' else [edition]):
        path=Path(v)/'model'/f'jiangyin-{year}.blend'
        if (ROOT/path).exists():
            return path
    raise FileNotFoundError(f'No master Blender file for {year} ({edition}).')


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--level',choices=LEVELS,default='probe')
    parser.add_argument('--year',choices=('2017','2025'),default='2025')
    parser.add_argument('--edition',choices=('auto','v3','v2'),default='auto')
    parser.add_argument('--camera',default='street')
    parser.add_argument('--device',type=str.upper,choices=('OPTIX','CUDA','CPU'),default='OPTIX')
    parser.add_argument('--blender',help='Path to blender.exe or Blender executable')
    parser.add_argument('--threads',type=int,default=0)
    parser.add_argument('--width',type=int)
    parser.add_argument('--samples',type=int)
    parser.add_argument('--raw',action='store_true',help='Skip Blender denoising')
    parser.add_argument('--tile',type=int,choices=(256,512,1024,2048),default=512)
    opts=parser.parse_args(argv)
    if not re.fullmatch(r'[a-z0-9_-]{1,72}',opts.camera):
        parser.error('Use the name of a single saved camera.')
    if opts.threads<0 or opts.threads>64:
        parser.error('threads must be between 0 (auto) and 64')
    width,samples=LEVELS[opts.level]
    if opts.level=='probe' and (opts.width is not None or opts.samples is not None):
        parser.error('probe performs no render')
    if opts.width is not None:
        width=opts.width
    if opts.samples is not None:
        samples=opts.samples
    if opts.level!='probe' and not (160<=width<=8192 and 1<=samples<=4096):
        parser.error('width must be 160..8192 and samples 1..4096')
    for package in ('mcp-for-blender','mcp'):
        try:
            version(package)
        except PackageNotFoundError:
            parser.error('Install v3/local/requirements.txt in a virtual environment first.')
    exe=blender_path(opts.blender)
    file=source(opts.year,opts.edition)
    env=dict(os.environ,JY_BLENDER=str(exe),PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1')
    env['THREADS']=str(opts.threads or max(1,min(64,(os.cpu_count() or 4)-2)))
    base=ROOT/'work'/'v3'/'local'
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    path=base/f'{stamp}-{opts.year}-{opts.camera}-{opts.level}'
    path.mkdir(parents=True,exist_ok=False)
    info=dict(accelerator=accelerator(),scene=file.as_posix(),device=opts.device,
              level=opts.level,frame_width=width,samples=samples,tile=opts.tile,
              blender=str(exe),mcp_addon=version('mcp-for-blender'))
    print(json.dumps(info,ensure_ascii=False,indent=2),flush=True)
    (path/'request.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf-8')
    print('Results',path,flush=True)
    args=[sys.executable,'v3/mcp/client.py','v3/local/cycles_job.py',file.as_posix(),
          path.relative_to(ROOT).as_posix(),opts.device,opts.camera,str(width),str(samples),str(opts.tile),
          'raw' if opts.raw else 'denoise']
    result=subprocess.run(args,cwd=ROOT,env=env)
    report=path/'blender.json'
    if report.is_file():
        record=json.loads(report.read_text(encoding='utf-8'))
        print('Device check',record.get('chosen'),record.get('issue',''),flush=True)
        print('Cameras',', '.join(record.get('cameras',[])),flush=True)
        if record.get('issue'):
            raise SystemExit(2)
    if result.returncode:
        raise SystemExit(result.returncode)
    if not report.is_file() or (width and not (path/(opts.camera+'.png')).is_file()):
        raise RuntimeError('The requested Blender output is incomplete. Check the MCP log.')
    print('Verified',path,flush=True)


if __name__=='__main__':
    main()
