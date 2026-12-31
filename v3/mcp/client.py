"""Use real MCP tools to inspect, edit, save and render a private Blender scene."""
import asyncio
import datetime
import hashlib
import json
import os
import sys
import time
from importlib.metadata import version
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'work/v3/mcp'


async def session(actions):
    BASE.mkdir(exist_ok=True, parents=True)
    run = f'{time.time_ns()}-{os.getpid()}'
    log = BASE/(run+'.log')
    env = {key: value for key, value in os.environ.items() if key.upper() in
           ('PATH','HOME','LANG','LC_ALL','LC_CTYPE','BLENDER_USER_RESOURCES','THREADS',
            'SYSTEMROOT','WINDIR','PATHEXT','SYSTEMDRIVE','LOCALAPPDATA','APPDATA','PROGRAMFILES',
            'TEMP','TMP','COMSPEC','PROCESSOR_ARCHITECTURE','USERPROFILE','JY_BLENDER',
            'JY_TILE_DIR','JIANGYIN_YEAR','JIANGYIN_PEOPLE','OMIT_GROUND','JY_FAST','OPENBLAS_NUM_THREADS')}
    env.update(DISABLE_TELEMETRY='true', BLENDERMCP_NO_UPDATE_CHECK='1',
               PYTHONUNBUFFERED='1', PYTHONUTF8='1')
    params = StdioServerParameters(command=sys.executable,
                                   args=[str(Path(__file__).with_name('endpoint.py'))], env=env)
    print('Blender MCP session log', log.relative_to(ROOT), flush=True)
    with log.open('w',encoding='utf-8') as err, (BASE/(run+'.jsonl')).open('w',encoding='utf-8') as journal:
        async with stdio_client(params, errlog=err) as (r,w):
            async with ClientSession(r,w,read_timeout_seconds=datetime.timedelta(hours=5)) as client:
                hello = await client.initialize()
                tools = await client.list_tools()
                names = {t.name for t in tools.tools}
                assert {'execute_blender_code','get_scene_info'} <= names
                meta = dict(server=hello.serverInfo.name, version=version('mcp-for-blender'),
                            protocol=hello.protocolVersion, sdk=version('mcp'), tools=len(names))
                print(json.dumps(meta, ensure_ascii=False), flush=True)
                journal.write(json.dumps(meta)+'\n')
                for name, arguments in actions:
                    assert name in ('get_scene_info','execute_blender_code')
                    tic = time.monotonic()
                    content = await client.call_tool(name,arguments)
                    msg = '\n'.join(x.text for x in content.content if x.type=='text')
                    ok = not content.isError and not msg.startswith(('Error', 'Rejected', 'Failed'))
                    if name == 'execute_blender_code':
                        ok &= 'Code executed successfully' in msg
                    event = dict(tool=name, success=ok, duration=round(time.monotonic()-tic, 3),
                                 argument_sha256=hashlib.sha256(json.dumps(arguments).encode()).hexdigest(),
                                 response=msg[:4096])
                    journal.write(json.dumps(event, ensure_ascii=False)+'\n')
                    journal.flush()
                    print(name, msg, flush=True)
                    if not ok:
                        raise RuntimeError(f'MCP tool failed. See {log}')


def command(code):
    return ('execute_blender_code', dict(code=code))


def scene(query=None, limit=5):
    d = dict(fields=['settings','location','size','details','ground','materials'],limit=limit)
    if query is not None:
        d['query']=query
    return ('get_scene_info', d)


def main(args):
    if args == ['test']:
        actions = [scene(), command(
            "bpy.ops.mesh.primitive_cube_add(size=1,location=(2,-3,0.72))\n"
            "o=bpy.context.active_object\no.name='JY_MCP_measurement'\n"
            "o.dimensions=(0.86,0.55,1.44)\nbpy.context.view_layer.update()\n"
            "print(bpy.app.version_string,o.name,tuple(o.dimensions))"),
            scene('JY_MCP_measurement'), command(
            "o=bpy.data.objects['JY_MCP_measurement']\n"
            "assert (o.location.x,o.location.y)==(2,-3)\n"
            "assert max(abs(x-y) for x,y in zip(o.dimensions,(.86,.55,1.44))) < 1e-6\n"
            "print('metric readback OK')")]
    elif args == ['stdin']:
        actions = [command(sys.stdin.read()),scene()]
    else:
        path = (ROOT/args[0]).resolve()
        assert path.is_relative_to(ROOT/'v3') and path.suffix=='.py' and path.exists()
        code = ("import runpy,sys\n"
                f"sys.path.insert(0,{str(ROOT/'v3/src')!r})\n"
                f"sys.argv={[str(path),'--',*args[1:]]!r}\n"
                f"runpy.run_path({str(path)!r},run_name='__main__')")
        actions = [command(code),scene()]
    asyncio.run(session(actions))


if __name__ == '__main__':
    main(sys.argv[1:])
