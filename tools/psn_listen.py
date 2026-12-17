#!/usr/bin/env python3
"""Print where a PosiStageNet sender says its trackers are. Standard library only.

Run it on a machine that receives the PSN multicast (the sender itself works):

    python3 psn_listen.py [seconds] [--group 236.10.10.10] [--port 56565] [--iface <local IP>]
    python3 psn_listen.py 1.5 --openfollow <path to OpenFollow's config.toml>

Output: one JSON line, per tracker id the mean position in metres over the listening time and the
spread (0 = the marker stood still). This is the same data a grandMA3 receives, before the console's
own axis mapping (Menu > In & Out > PSN) and before the MArker's patch position is added.
"""
import json, re, socket, struct, subprocess, sys, time


def chunks(b):
    i = 0
    while i + 4 <= len(b):
        h = struct.unpack_from("<I", b, i)[0]
        yield h & 0xFFFF, b[i + 4:i + 4 + ((h >> 16) & 0x7FFF)]
        i += 4 + ((h >> 16) & 0x7FFF)


def main():
    a = sys.argv[1:]
    secs = float(a[0]) if a and not a[0].startswith("--") else 1.5
    opt = {a[i][2:]: a[i + 1] for i in range(len(a) - 1) if a[i].startswith("--")}
    group, port, iface = opt.get("group", "236.10.10.10"), int(opt.get("port", 56565)), opt.get("iface", "")
    if "openfollow" in opt:
        cfg = open(opt["openfollow"]).read()
        m = re.search(r'^psn_mcast_ip\s*=\s*"([^"]+)"', cfg, re.M); group = m.group(1) if m else group
        m = re.search(r'^psn_source_iface\s*=\s*"([^"]+)"', cfg, re.M)
        if m and not iface:
            iface = subprocess.run(["ipconfig", "getifaddr", m.group(1)], capture_output=True, text=True).stdout.strip()
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if hasattr(socket, "SO_REUSEPORT"):
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
    s.bind(("", port))
    s.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, socket.inet_aton(group) + socket.inet_aton(iface or "0.0.0.0"))
    s.settimeout(3)
    pos, t0 = {}, time.time()
    while time.time() - t0 < secs:
        try:
            d, _ = s.recvfrom(2000)
        except socket.timeout:
            break
        for cid, body in chunks(d):
            if cid != 0x6755:                       # PSN_DATA
                continue
            for c2, b2 in chunks(body):
                if c2 != 1:                         # tracker list
                    continue
                for tid, b3 in chunks(b2):
                    for c4, b4 in chunks(b3):
                        if c4 == 0 and len(b4) >= 12:   # position: three floats
                            pos.setdefault(tid, []).append(struct.unpack("<3f", b4[:12]))
    out = {}
    for tid, v in sorted(pos.items()):
        out[tid] = {"n": len(v), "pos_m": [round(sum(p[i] for p in v) / len(v), 4) for i in range(3)],
                    "spread_m": round(max(max(p[i] for p in v) - min(p[i] for p in v) for i in range(3)), 4)}
    print(json.dumps({"trackers": out}))


if __name__ == "__main__":
    main()
