"""Sobe o PresentMon e reenvia cada quadro exibido para 127.0.0.1:9881.

Uso: ``python -m montrics_daemon.frame_bridge --presentmon C:\\Tools\\PresentMon.exe``
``MONTRICS_PRESENTMON`` e ``MONTRICS_FRAME_PROCESS`` substituem os argumentos.
"""

import argparse
import ctypes
import os
import socket
import subprocess
import sys

from .presentmon import PresentMonBridge, format_datagram, presentmon_command


def query_performance_frequency() -> int:
    if os.name != "nt":
        return 10_000_000
    freq = ctypes.c_longlong()
    if not ctypes.windll.kernel32.QueryPerformanceFrequency(ctypes.byref(freq)):
        return 10_000_000
    return int(freq.value) or 10_000_000


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PresentMon para o UDP de quadros do Montrics")
    parser.add_argument(
        "--presentmon",
        default=os.environ.get("MONTRICS_PRESENTMON", "PresentMon.exe"),
    )
    parser.add_argument(
        "--process-name",
        default=os.environ.get("MONTRICS_FRAME_PROCESS"),
        help="Só este executável. Sem isso, o shell do Windows fica de fora.",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9881)
    args = parser.parse_args(argv)

    command = presentmon_command(args.presentmon)
    try:
        proc = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
    except OSError as exc:
        print(f"PresentMon não iniciou ({args.presentmon}): {exc}", file=sys.stderr)
        return 1

    bridge = PresentMonBridge(
        process_name=args.process_name,
        qpc_frequency=query_performance_frequency(),
    )
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            frame = bridge.feed_line(line)
            if frame is None:
                continue
            sock.sendto(format_datagram(frame), (args.host, args.port))
    finally:
        sock.close()
        proc.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
