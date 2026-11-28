"""Send commands to the sniffer and log everything it prints.

Usage: python tools/session.py COM10 "p" 25 "x 720 0322F188" 3 ...
Arguments after the port are pairs: <command> <seconds to listen>.
Output goes to the console and to logs/<timestamp>.log.
"""
import sys, time, datetime, pathlib, serial

port = sys.argv[1]
steps = sys.argv[2:]
log = pathlib.Path(__file__).resolve().parent.parent / "logs" / (
    datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")
s = serial.Serial(port, 115200, timeout=0.1)
time.sleep(2.5)  # Uno resets on open

def pump(seconds, f):
    end = time.time() + seconds
    while time.time() < end:
        line = s.readline()
        if line:
            t = line.decode(errors="replace").rstrip()
            print(t, flush=True)
            f.write(t + "\n")

with open(log, "w", encoding="utf-8") as f:
    pump(2, f)
    for i in range(0, len(steps), 2):
        cmd, secs = steps[i], float(steps[i + 1])
        f.write(f">>> {cmd}\n"); print(f">>> {cmd}", flush=True)
        s.write((cmd + "\n").encode())
        pump(secs, f)
print(f"# log: {log}")
