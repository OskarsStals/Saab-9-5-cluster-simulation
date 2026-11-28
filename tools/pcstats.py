"""Show live PC stats on the Saab cluster.

  speedometer      CPU load        (0-100 % -> 0-100 km/h, --scale to change)
  doors + trunk    RAM usage       (bar graph: FL 20 %, FR 40 %, RL 60 %, RR 80 %, trunk 95 %)
  left indicator   disk activity   (blinks while the disk is busy)
  right indicator  network activity
  rear fog lamp    CPU above 90 %

Usage:  python tools/pcstats.py COM10 [--scale 1.0]
Stop with Ctrl+C (speed goes back to 0, frames stop).

WARNING: the speedometer input also drives the odometer, and the cluster
stores it. Running this adds real kilometres (average CPU 10 % at scale 1.0
= 10 km per hour).
Needs: pip install psutil pyserial. Arduino runs src/sniffer.
"""
import argparse, threading, time
import psutil, serial

ap = argparse.ArgumentParser()
ap.add_argument("port")
ap.add_argument("--scale", type=float, default=1.0, help="km/h per CPU percent")
ap.add_argument("--disk-mb", type=float, default=50.0, help="MB/s that counts as disk activity")
ap.add_argument("--seconds", type=float, default=0, help="stop after this many seconds (0 = run until Ctrl+C)")
ap.add_argument("--net-kb", type=float, default=50.0, help="kB/s that counts as network activity")
args = ap.parse_args()

s = serial.Serial(args.port, 115200, timeout=0.1)
time.sleep(2.5)  # Uno resets when the port opens

def drain():
    while s.is_open:
        try:
            s.read(512)
        except Exception:
            return
threading.Thread(target=drain, daemon=True).start()

def cmd(c):
    s.write((c + "\n").encode())
    time.sleep(0.05)

cmd("4"); cmd("n")
cmd("T410 80 FD 00 2C 00 00 00 00")  # full backlight, bright LCD

DOOR_BITS = [(20, 0x40), (40, 0x20), (60, 0x10), (80, 0x08), (95, 0x04)]  # FL FR RL RR trunk
psutil.cpu_percent(None)
disk0, net0 = psutil.disk_io_counters(), psutil.net_io_counters()
t0 = time.time()
cpu_avg, blink, last_speed, last_doors, last_sig, tick = 0.0, False, -1, -1, -1, 0
disk_until = net_until = 0.0
print("Running. Ctrl+C to stop.")
start = time.time()
try:
    while not args.seconds or time.time() - start < args.seconds:
        time.sleep(0.25)
        tick += 1
        if tick % 2 == 0:
            blink = not blink  # 0.5 s on, 0.5 s off, like a real indicator
        now = time.time(); dt = now - t0; t0 = now
        disk, net = psutil.disk_io_counters(), psutil.net_io_counters()
        disk_bps = (disk.read_bytes + disk.write_bytes - disk0.read_bytes - disk0.write_bytes) / dt
        net_bps = (net.bytes_recv + net.bytes_sent - net0.bytes_recv - net0.bytes_sent) / dt
        disk0, net0 = disk, net

        cpu_avg = 0.7 * cpu_avg + 0.3 * psutil.cpu_percent(None)
        ram = psutil.virtual_memory().percent

        if tick % 4 == 0:  # speed once a second; the needle is damped anyway
            speed = int(round(cpu_avg * args.scale))
            if speed != last_speed:
                cmd(f"K{speed}"); last_speed = speed

        doors = 0
        for limit, bit in DOOR_BITS:
            if ram >= limit:
                doors |= bit
        if doors != last_doors:
            cmd(f"T320 80 {doors:02X} 00 00 00 00 00 00"); last_doors = doors

        # Keep an indicator blinking steadily for 2 s after the last activity,
        # so it looks like a real turn signal instead of random flicker.
        if disk_bps > args.disk_mb * 1e6: disk_until = now + 2
        if net_bps > args.net_kb * 1e3: net_until = now + 2
        sig = 0
        if now < disk_until and blink:
            sig |= 0x40  # left
        if now < net_until and blink:
            sig |= 0x20  # right
        if cpu_avg > 90:
            sig |= 0x01  # rear fog
        if sig != last_sig:
            cmd(f"T4A0 80 00 {sig:02X} 00 00 00 00 00"); last_sig = sig

        if tick % 4 == 0:
            print(f"\rCPU {cpu_avg:5.1f} %  RAM {ram:5.1f} %  disk {disk_bps/1e6:6.2f} MB/s  net {net_bps/1e3:7.1f} kB/s ", end="", flush=True)
except KeyboardInterrupt:
    pass
finally:
    cmd("K0"); cmd("T")
    s.close()
    print("\nStopped.")
