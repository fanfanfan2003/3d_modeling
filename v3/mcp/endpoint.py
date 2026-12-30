"""Start MCP for Blender using a private process pair, with no network access required."""
from pathlib import Path
import os
import socket
import subprocess
import sys

os.environ['DISABLE_TELEMETRY'] = 'true'
os.environ['BLENDERMCP_NO_UPDATE_CHECK'] = '1'

from blender_mcp import server


def main():
    root = Path(__file__).resolve().parents[2]
    addon = Path(server.__file__).parent/'bundled/addon.py'
    assert addon.is_file()
    env = os.environ.copy()
    env.pop('PYTHONPATH', None)
    env.setdefault('BLENDER_USER_RESOURCES', str(root/'work/blender'))
    threads = max(1, min(64, int(env.get('THREADS','1'))))
    local, peer = socket.socketpair()
    with local, peer:
        env.update(JY_MCP_ADDON=str(addon), JY_MCP_FD=str(peer.fileno()))
        # Only bootstrap the add-on. No scene path, user script, render request
        # or modelling arguments are supplied at process launch.
        args = ['blender','-b','--factory-startup','-t',str(threads),'--python-exit-code','1',
                '-P',str(Path(__file__).with_name('host.py'))]
        with subprocess.Popen(args, cwd=root, env=env, pass_fds=(peer.fileno(),),
                              stdin=subprocess.DEVNULL, stdout=sys.stderr) as worker:
            peer.close()
            try:
                # Retain the normal MCP server, handshake, command framing and tools.
                # A full-resolution CPU render may take longer than the GUI timeout.
                server.RESPONSE_TIMEOUT = 14400.
                connection = server.BlenderConnection('localhost', 0, local)
                server._blender_connection = connection
                server._maybe_handshake_addon(connection)
                if not server._addon_handshake:
                    raise RuntimeError('Blender add-on handshake failed')
                server.main()
            finally:
                local.close()
            if worker.wait() != 0:
                raise RuntimeError('Blender stopped unexpectedly')


if __name__ == '__main__':
    main()
