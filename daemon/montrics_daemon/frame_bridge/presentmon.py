"""Traduz o CSV do PresentMon para o datagrama ``{"pid","seq","t_ns"}``.

O daemon já agrega FPS. Este módulo não importa ``frame_udp``.
"""

import csv

_DESKTOP = frozenset(
    {
        "dwm.exe",
        "csrss.exe",
        "explorer.exe",
        "shellexperiencehost.exe",
        "searchhost.exe",
        "startmenuexperiencehost.exe",
        "textinputhost.exe",
        "applicationframehost.exe",
        "systemsettings.exe",
        "sihost.exe",
        "ctfmon.exe",
        "runtimebroker.exe",
        "taskhostw.exe",
        "conhost.exe",
        "dllhost.exe",
        "fontdrvhost.exe",
        "lockapp.exe",
        "widgetservice.exe",
        "widgets.exe",
    }
)


def presentmon_command(executable: str) -> list[str]:
    """PresentMon 2.x: CSV dos quadros exibidos na stdout."""

    return [executable, "--output_stdout", "--exclude_dropped"]


def format_datagram(frame: dict) -> bytes:
    """JSON de uma linha, as três chaves e nada mais, sem espaços."""

    return (
        f'{{"pid":{int(frame["pid"])},"seq":{int(frame["seq"])},"t_ns":{int(frame["t_ns"])}}}'
    ).encode("ascii")


class PresentMonBridge:
    """Uma linha de CSV vira um quadro, ou None quando a linha não entra."""

    def __init__(self, process_name: str | None = None, qpc_frequency: int = 10_000_000):
        self.process_name = process_name.strip().lower() if process_name else None
        self.qpc_frequency = int(qpc_frequency)
        self._header: list[str] | None = None
        self._seq: dict[int, int] = {}
        self._last_t: dict[int, int] = {}

    def feed_line(self, line: str):
        text = line.strip()
        if not text:
            return None
        if self._header is None:
            self._header = [name.strip() for name in next(csv.reader([text]))]
            return None
        values = next(csv.reader([text]))
        record = {
            name: values[index] if index < len(values) else ""
            for index, name in enumerate(self._header)
        }
        return self._frame_from(record)

    def _allowed(self, application: str) -> bool:
        name = application.strip().replace("/", "\\").rsplit("\\", 1)[-1].lower()
        if self.process_name:
            wanted = self.process_name
            if not wanted.endswith(".exe"):
                wanted = f"{wanted}.exe"
            return name == wanted
        return name not in _DESKTOP and name != ""

    def _frame_from(self, record: dict):
        if not self._allowed(record.get("Application", "")):
            return None
        dropped = record.get("Dropped", "0").strip().lower()
        if dropped in {"1", "true"}:
            return None
        displayed = record.get("DisplayedTime", "").strip()
        if displayed.upper() == "NA":
            return None
        try:
            pid = int(float(record["ProcessID"]))
        except (KeyError, ValueError):
            return None
        t_ns = self._timestamp_ns(record)
        if t_ns is None or t_ns < 0:
            return None
        last = self._last_t.get(pid)
        if last is not None and t_ns <= last:
            return None
        seq = self._seq.get(pid, 0) + 1
        self._seq[pid] = seq
        self._last_t[pid] = t_ns
        return {"pid": pid, "seq": seq, "t_ns": t_ns}

    def _timestamp_ns(self, record: dict):
        seconds = record.get("TimeInSeconds", "").strip()
        if seconds and seconds.upper() != "NA":
            try:
                return int(round(float(seconds) * 1_000_000_000))
            except ValueError:
                return None
        qpc = record.get("CPUStartQPC", "").strip()
        if not qpc or qpc.upper() == "NA" or self.qpc_frequency <= 0:
            return None
        try:
            ticks = int(float(qpc))
        except ValueError:
            return None
        return ticks * 1_000_000_000 // self.qpc_frequency
