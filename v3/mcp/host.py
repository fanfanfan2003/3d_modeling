"""Synchronous Blender MCP add-on transport for isolated, non-GUI Blender workers.

The standard GUI add-on drains a command queue from a window timer. There are no
window events in background mode so deliver the same requests directly on
Blender's main thread. Only the private descriptor inherited from the MCP server
is used. No TCP listener, remote code endpoint, preferences or startup changes.
"""
import importlib.util
import base64
import json
import os
import socket
import sys


def inherited_socket():
    if os.name=='nt':
        message = sys.stdin.buffer.readline(16384).strip()
        if not message:
            raise RuntimeError('MCP socket handoff was empty')
        return socket.fromshare(base64.b64decode(message,validate=True))
    return socket.socket(fileno=int(os.environ['JY_MCP_FD']))


def serve():
    path = os.environ['JY_MCP_ADDON']
    spec = importlib.util.spec_from_file_location('jy_blender_mcp_addon', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    addon = module.BlenderMCPServer()
    with inherited_socket() as peer:
        pending = bytearray()
        while True:
            block = peer.recv(65536)
            if not block:
                return
            pending.extend(block)
            if len(pending) > 12*1024*1024:
                raise ValueError('Unexpectedly large command')
            try:
                msg = json.loads(pending)
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
            pending.clear()
            result = addon.execute_command(msg)
            peer.sendall(json.dumps(result).encode('utf-8'))
            sys.stdout.flush()


if __name__ == '__main__':
    serve()
