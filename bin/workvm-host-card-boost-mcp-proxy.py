#!/usr/bin/env python3
"""Responde o initialize do Laravel Boost antes do container do card ficar pronto.

O Cursor cancela o handshake MCP em cerca de 30s. O host-card abre a janela
antes do compose terminar, e a espera silenciosa do docker exec estoura esse
prazo. O servidor fica em erro mesmo depois que o Boost já responde.
"""

from __future__ import annotations

import json
import os
import select
import subprocess
import sys
import time
from typing import Any


def docker_bin() -> str:
    if os.path.isfile("/usr/bin/docker") and os.access("/usr/bin/docker", os.X_OK):
        return "/usr/bin/docker"
    return "docker"


def container_running(name: str) -> bool:
    try:
        out = subprocess.check_output(
            [docker_bin(), "inspect", "-f", "{{.State.Status}}", name],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3,
        )
    except (subprocess.SubprocessError, OSError):
        return False
    return out.strip() == "running"


def container_age_seconds(name: str) -> float | None:
    try:
        out = subprocess.check_output(
            [docker_bin(), "inspect", "-f", "{{.State.StartedAt}}", name],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3,
        ).strip()
    except (subprocess.SubprocessError, OSError):
        return None
    if not out or out.startswith("0001-"):
        return None
    # 2026-12-10T14:35:14.177416518Z
    stamp = out.replace("Z", "+00:00")
    if "." in stamp:
        head, rest = stamp.split(".", 1)
        frac = ""
        tz = ""
        for i, ch in enumerate(rest):
            if ch.isdigit():
                frac += ch
            else:
                tz = rest[i:]
                break
        stamp = f"{head}.{frac[:6]}{tz}"
    try:
        from datetime import datetime

        started = datetime.fromisoformat(stamp).timestamp()
    except ValueError:
        return None
    return max(0.0, time.time() - started)


def artisan_ready(name: str) -> bool:
    workdir = os.environ.get("WORKVM_DOCKER_MCP_WORKDIR", "").strip()
    cmd = [docker_bin(), "exec"]
    if workdir:
        cmd.extend(["-w", workdir])
    cmd.extend([name, "php", "artisan", "--version"])
    try:
        subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=4)
    except (subprocess.SubprocessError, OSError):
        return False
    return True


def backend_ready(name: str) -> bool:
    return container_running(name) and artisan_ready(name)


def read_message(buf: bytearray) -> tuple[dict[str, Any] | None, str | None]:
    """Return (message, framing) when one complete message is in buf."""
    if not buf:
        return None, None
    stripped = bytes(buf).lstrip()
    if stripped.startswith(b"{") or stripped.startswith(b"["):
        nl = buf.find(b"\n")
        if nl < 0:
            return None, None
        line = bytes(buf[:nl]).strip()
        del buf[: nl + 1]
        if not line:
            return read_message(buf)
        return json.loads(line.decode()), "ndjson"
    header_end = buf.find(b"\r\n\r\n")
    sep = 4
    if header_end < 0:
        header_end = buf.find(b"\n\n")
        sep = 2
    if header_end < 0:
        return None, None
    header = bytes(buf[:header_end]).decode("utf-8", "replace")
    length = None
    for raw in header.replace("\r\n", "\n").split("\n"):
        if raw.lower().startswith("content-length:"):
            length = int(raw.split(":", 1)[1].strip())
    if length is None:
        del buf[: header_end + sep]
        return read_message(buf)
    start = header_end + sep
    if len(buf) < start + length:
        return None, None
    body = bytes(buf[start : start + length])
    del buf[: start + length]
    return json.loads(body.decode()), "content-length"


def encode(msg: dict[str, Any], framing: str) -> bytes:
    body = json.dumps(msg, separators=(",", ":")).encode()
    if framing == "content-length":
        return f"Content-Length: {len(body)}\r\n\r\n".encode() + body
    return body + b"\n"


def write_msg(msg: dict[str, Any], framing: str) -> None:
    sys.stdout.buffer.write(encode(msg, framing))
    sys.stdout.buffer.flush()


def start_backend(name: str) -> subprocess.Popen[bytes]:
    root = os.environ["WORKVM_BOOST_ROOT"]
    script = os.path.join(root, "bin", "workvm-docker-mcp.sh")
    return subprocess.Popen(
        [script, name, "php", "artisan", "boost:mcp"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=sys.stderr,
        bufsize=0,
    )


def read_backend_message(proc: subprocess.Popen[bytes], buf: bytearray, timeout: float) -> dict[str, Any] | None:
    assert proc.stdout is not None
    deadline = time.time() + timeout
    while time.time() < deadline:
        msg, _framing = read_message(buf)
        if msg is not None:
            return msg
        remain = max(0.05, deadline - time.time())
        ready, _, _ = select.select([proc.stdout], [], [], min(0.2, remain))
        if proc.stdout in ready:
            chunk = os.read(proc.stdout.fileno(), 65536)
            if not chunk:
                return None
            buf.extend(chunk)
    return None


def handshake_backend(proc: subprocess.Popen[bytes], init_params: dict[str, Any], framing: str) -> bool:
    assert proc.stdin is not None
    req = {
        "jsonrpc": "2.0",
        "id": "workvm-boost-init",
        "method": "initialize",
        "params": init_params
        or {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "workvm-boost-proxy", "version": "1"},
        },
    }
    proc.stdin.write(encode(req, "ndjson"))
    proc.stdin.flush()
    buf = bytearray()
    reply = read_backend_message(proc, buf, 20)
    if not reply or "result" not in reply:
        return False
    proc.stdin.write(encode({"jsonrpc": "2.0", "method": "notifications/initialized"}, "ndjson"))
    proc.stdin.flush()
    proc._workvm_buf = buf  # type: ignore[attr-defined]
    proc._workvm_framing = framing  # type: ignore[attr-defined]
    return True


def proxy(name: str) -> int:
    stdin_buf = bytearray()
    queued: list[dict[str, Any]] = []
    framing = "ndjson"
    init_params: dict[str, Any] = {}
    initialized = False
    backend: subprocess.Popen[bytes] | None = None
    backend_buf = bytearray()
    deadline = time.time() + float(os.environ.get("WORKVM_DOCKER_MCP_WAIT_SECONDS", "180"))

    def try_start() -> None:
        nonlocal backend, backend_buf
        if backend is not None or not initialized:
            return
        if time.time() > deadline:
            return
        if not backend_ready(name):
            return
        proc = start_backend(name)
        if not handshake_backend(proc, init_params, framing):
            proc.kill()
            return
        backend = proc
        backend_buf = getattr(proc, "_workvm_buf", bytearray())
        assert backend.stdin is not None
        for item in queued:
            backend.stdin.write(encode(item, "ndjson"))
        queued.clear()
        backend.stdin.flush()

    stdin_fd = sys.stdin.buffer
    while True:
        watch: list[Any] = [stdin_fd]
        if backend is not None and backend.stdout is not None:
            watch.append(backend.stdout)
        ready, _, _ = select.select(watch, [], [], 0.4)
        if stdin_fd in ready:
            chunk = os.read(stdin_fd.fileno(), 65536)
            if not chunk:
                if backend is not None:
                    backend.terminate()
                return 0
            stdin_buf.extend(chunk)
            while True:
                msg, got = read_message(stdin_buf)
                if msg is None:
                    break
                if got:
                    framing = got
                method = msg.get("method")
                if method == "initialize" and backend is None:
                    init_params = msg.get("params") or {}
                    version = init_params.get("protocolVersion") or "2024-11-05"
                    write_msg(
                        {
                            "jsonrpc": "2.0",
                            "id": msg.get("id"),
                            "result": {
                                "protocolVersion": version,
                                "capabilities": {
                                    "tools": {"listChanged": False},
                                    "resources": {"listChanged": False},
                                    "prompts": {"listChanged": False},
                                },
                                "serverInfo": {"name": "Laravel Boost", "version": "0.0.1"},
                            },
                        },
                        framing,
                    )
                    continue
                if method == "notifications/initialized" and backend is None:
                    initialized = True
                    try_start()
                    continue
                if backend is None:
                    queued.append(msg)
                    try_start()
                    continue
                assert backend.stdin is not None
                backend.stdin.write(encode(msg, "ndjson"))
                backend.stdin.flush()
        if backend is None:
            try_start()
            if backend is None and queued and time.time() > deadline:
                for item in queued:
                    if "id" in item:
                        write_msg(
                            {
                                "jsonrpc": "2.0",
                                "id": item.get("id"),
                                "error": {
                                    "code": -32000,
                                    "message": f"Laravel Boost container {name} not ready",
                                },
                            },
                            framing,
                        )
                queued.clear()
        elif backend.stdout is not None and backend.stdout in ready:
            chunk = os.read(backend.stdout.fileno(), 65536)
            if not chunk:
                return 1
            backend_buf.extend(chunk)
            while True:
                msg, _got = read_message(backend_buf)
                if msg is None:
                    break
                # Drop the proxy's own initialize reply if it is still buffered.
                if msg.get("id") == "workvm-boost-init":
                    continue
                write_msg(msg, framing)
        elif backend.poll() is not None:
            return backend.returncode or 1


def main() -> int:
    name = os.environ.get("WORKVM_BOOST_CONTAINER", "").strip()
    if not name:
        print("workvm-host-card-boost-mcp: container ausente", file=sys.stderr)
        return 1
    root = os.environ.get("WORKVM_BOOST_ROOT", "")
    age = container_age_seconds(name) if container_running(name) else None
    # Recém-subido: o setup ainda pode segurar o artisan além do timeout do Cursor.
    fresh = os.environ.get("WORKVM_BOOST_FORCE_PROXY") == "1" or (age is not None and age < 45)
    if not fresh and backend_ready(name):
        script = os.path.join(root, "bin", "workvm-docker-mcp.sh")
        os.execv(script, [script, name, "php", "artisan", "boost:mcp"])
    return proxy(name)


if __name__ == "__main__":
    raise SystemExit(main())
