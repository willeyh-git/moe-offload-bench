#!/usr/bin/env python3
"""Qwen4-35B-A3B (radiance engine) — Q4 (iq4r) KV-cache / context sweep (runs 14-19).

Radeon 9070 XT, radiance 2.6.0, expert_tiered placement, full range 4k->128k.
Sweeps the Q4 container's KV cache quant (q4/q6/q8) against max context
(153600 / 256K). Color = context group (blue = 153600, red-orange = 256K),
line style = cache quant (q4 solid, q6 dashed, q8 dotted).

  14. q4 q8 cache 256K ctx     20261208T084625Z
  15. q4 q8 cache 153600 ctx   20261208T085154Z
  16. q4 q4 cache 153600 ctx   20261208T085636Z
  17. q4 q4 cache 256K ctx     20261208T090059Z
  18. q4 q6 cache 256K ctx     20261208T090650Z
  19. q4 q6 cache 153600 ctx   20261208T091236Z
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

xs_pre = [4, 16, 32, 64, 96, 128]
xs_dec = [0.09, 4, 16, 32, 64, 96, 128]

CTX_COLOR = {"153600": "#0055cc", "256K": "#dd4400"}   # blue vs red-orange
CACHE_LS = {"q4": "-", "q6": "--", "q8": ":"}

# order: 153600 group first (blue), then 256K (red-orange)
runs = [
    ("q4 / 153600", "153600", "q4",
     [7169.7, 7675.7, 7695.3, 7614.0, 7439.9, 7412.2],
     [250.6, 217.5, 212.6, 197.1, 189.6, 175.3, 165.2]),
    ("q6 / 153600", "153600", "q6",
     [7005.6, 7564.7, 7532.3, 7377.3, 7069.0, 7107.8],
     [244.2, 243.7, 213.4, 196.2, 185.7, 173.0, 157.1]),
    ("q8 / 153600", "153600", "q8",
     [7020.4, 7515.9, 7416.5, 7162.1, 6954.3, 6724.7],
     [244.1, 223.1, 203.8, 204.0, 183.9, 160.3, 152.5]),
    ("q4 / 256K", "256K", "q4",
     [6657.6, 7170.6, 7204.0, 7121.7, 6967.6, 6966.4],
     [242.3, 224.4, 210.0, 197.4, 179.0, 163.4, 162.7]),
    ("q6 / 256K", "256K", "q6",
     [5196.9, 5374.5, 5326.9, 5251.5, 5125.6, 5940.3],
     [205.8, 180.1, 162.6, 161.9, 154.1, 146.9, 155.5]),
    ("q8 / 256K", "256K", "q8",
     [5275.0, 5460.1, 5389.3, 5299.8, 6547.5, 6366.2],
     [193.4, 174.3, 169.0, 158.7, 150.2, 161.7, 145.0]),
]

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 9), sharex=True)
for label, ctx, cache, pre, dec in runs:
    color = CTX_COLOR[ctx]
    ls = CACHE_LS[cache]
    ax1.plot(xs_pre, pre, color=color, ls=ls, marker="s", lw=1.8, ms=5, label=label)
    ax2.plot(xs_dec, dec, color=color, ls=ls, marker="o", lw=1.8, ms=5)

ax1.set_title("Prefill throughput (tok/s)")
ax1.grid(alpha=0.25)
ax1.set_ylabel("tokens/sec")
ax1.legend(fontsize=8, ncol=3, framealpha=0.9)

ax2.set_title("Decode throughput (tok/s, window median)")
ax2.grid(alpha=0.25)
ax2.set_ylabel("tokens/sec")
xlabels = ["~short", "4k", "16k", "32k", "64k", "96k", "128k"]
ax2.set_xticks(xs_dec)
ax2.set_xticklabels(xlabels)
ax2.set_xlabel("Prompt / context length")
ax2.text(0.5, 0.04, "96k/128k medians rest on 2 runs each;\n"
         "line style = cache quant (q4 solid, q6 dashed, q8 dotted)",
         transform=ax2.transAxes, ha="center", fontsize=8, style="italic")

fig.suptitle("Qwen4-35B-A3B Q4 (iq4r) — radiance 2.6.0, expert_tiered (15.6 GB VRAM + 22.2 GB RAM)\n"
             "KV cache q4 / q6 / q8 × max context 153600 / 256K (blue = 153600, red-orange = 256K)\n"
             "Radeon 9070 XT, 2026-12-08", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "qwen4-35b-a3b-radiance.png"), dpi=200)
print("saved qwen4-35b-a3b-radiance.png")