"""Ponte PresentMon → datagrama UDP ``{pid, seq, t_ns}``. Não altera o FrameUdpProvider."""

from montrics_daemon.frame_bridge.presentmon import (
    PresentMonBridge,
    format_datagram,
    presentmon_command,
)


def test_v1_csv_skips_desktop_and_dropped_frames():
    csv = "\n".join(
        [
            "Application,ProcessID,Dropped,TimeInSeconds",
            "dwm.exe,100,0,1.000",
            "game.exe,200,0,1.000",
            "game.exe,200,1,1.016",
            "game.exe,200,0,1.032",
        ]
    )
    bridge = PresentMonBridge()
    frames = [bridge.feed_line(line) for line in csv.splitlines()]
    frames = [frame for frame in frames if frame is not None]

    assert frames == [
        {"pid": 200, "seq": 1, "t_ns": 1_000_000_000},
        {"pid": 200, "seq": 2, "t_ns": 1_032_000_000},
    ]
    assert format_datagram(frames[0]) == b'{"pid":200,"seq":1,"t_ns":1000000000}'


def test_v2_csv_uses_qpc_and_skips_frames_that_were_not_displayed():
    csv = "\n".join(
        [
            "Application,ProcessID,CPUStartQPC,DisplayedTime",
            "dwm.exe,4,1000,16.6",
            "game.exe,9,2000,NA",
            "game.exe,9,3000,16.6",
            "other.exe,8,3200,16.6",
            "game.exe,9,2500,16.6",
            "game.exe,9,4500,16.7",
        ]
    )
    bridge = PresentMonBridge(process_name="game.exe", qpc_frequency=1000)
    frames = [bridge.feed_line(line) for line in csv.splitlines()]
    frames = [frame for frame in frames if frame is not None]

    assert frames == [
        {"pid": 9, "seq": 1, "t_ns": 3_000_000_000},
        {"pid": 9, "seq": 2, "t_ns": 4_500_000_000},
    ]


def test_presentmon_command_streams_displayed_frames_to_stdout():
    command = presentmon_command(r"C:\Tools\PresentMon.exe")
    assert command[0].endswith("PresentMon.exe")
    assert "--output_stdout" in command
    assert "--exclude_dropped" in command
