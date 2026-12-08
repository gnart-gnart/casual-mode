#!/usr/bin/env python3
"""Minimal RCON client for the Casual Mode test server (standard library only).

Usage:
    python3 tests/rcon.py "gamerule random_tick_speed" "list"

Connection settings come from the environment (defaults match tests/server.sh):
    RCON_HOST=127.0.0.1  RCON_PORT=25575  RCON_PASSWORD=casualtest
"""

from __future__ import annotations

import os
import socket
import struct
import sys

HOST = os.environ.get("RCON_HOST", "127.0.0.1")
PORT = int(os.environ.get("RCON_PORT", "25575"))
PASSWORD = os.environ.get("RCON_PASSWORD", "casualtest")

LOGIN, COMMAND = 3, 2


class Rcon:
    def __init__(self, host: str = HOST, port: int = PORT, password: str = PASSWORD, timeout: float = 120.0):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self._next_id = 1
        reply_id, _ = self._request(LOGIN, password)
        if reply_id == -1:
            raise PermissionError("RCON login failed")

    def _send(self, kind: int, body: str) -> int:
        request_id = self._next_id
        self._next_id += 1
        payload = struct.pack("<ii", request_id, kind) + body.encode("utf-8") + b"\x00\x00"
        self.sock.sendall(struct.pack("<i", len(payload)) + payload)
        return request_id

    def _recv_exact(self, count: int) -> bytes:
        data = b""
        while len(data) < count:
            chunk = self.sock.recv(count - len(data))
            if not chunk:
                raise ConnectionError("RCON connection closed")
            data += chunk
        return data

    def _recv(self) -> tuple[int, str]:
        (length,) = struct.unpack("<i", self._recv_exact(4))
        payload = self._recv_exact(length)
        reply_id, _kind = struct.unpack("<ii", payload[:8])
        return reply_id, payload[8:-2].decode("utf-8", errors="replace")

    def _request(self, kind: int, body: str) -> tuple[int, str]:
        self._send(kind, body)
        return self._recv()

    def command(self, text: str) -> str:
        return self._request(COMMAND, text)[1]

    def close(self) -> None:
        self.sock.close()

    def __enter__(self) -> "Rcon":
        return self

    def __exit__(self, *exc) -> None:
        self.close()


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    with Rcon() as rcon:
        for text in sys.argv[1:]:
            print(f"> {text}")
            print(rcon.command(text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
