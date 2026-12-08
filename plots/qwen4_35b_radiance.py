#!/usr/bin/env python3
"""Qwen4-35B-A3B (radiance engine) — IQR-V4 (iq3r) + DFlash2, plus a Q4 (iq4r)
KV-cache / context-length sweep (runs 13-19).

Radeon 9070 XT, radiance 2.6.0, expert_tiered placement, full range 4k->128k.
Run 12 is a second pass verifying run 11 (the two agree within ~2%).
Run 13 swaps the trunk to a Q4 (iq4r) container; runs 14-19 sweep the Q4
KV cache quant (q4/q6/q8) against max context (153600 / 256K).

  11. radiance test            20261207T182853Z
  12. radiance test (2nd pass) 20261207T184544Z
  13. radiance test q4 (iq4r)  20261208T081256Z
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

# order: run 11 solid, run 12 (verification pass) dashed; iq4r sweep after.
# Cache sweep colors: q4 = orange, q6 = gold, q8 = red; dashed = 153600 ctx,
# dotted = 256K ctx. Run 13 solid orange is the iq4r default (i4r cache,
# 153600 ctx) for reference.
runs = [
    ("run 11\nradiance test", "#008800", "-",
     [9386.4, 9536.3, 9407.2, 9290.9, 9120.5, 9040.6],
     [275.3, 264.4, 247.1, 247.7, 213.7, 211.2, 204.0]),
    ("run 12\n2nd pass", "#008800", "--",
     [9342.0, 9531.5, 9400.3, 9293.0, 9076.3, 9123.0],
     [267.0, 257.4, 252.2, 243.2, 212.3, 197.2, 197.9]),
    ("run 13\nQ4 iq4r\ndefault", "#cc6600", "-",
     [7170.2, 7736.3, 7685.4, 7599.5, 7442.1, 7418.9],
     [242.8, 235.1, 213.3, 192.1, 181.8, 175.8, 162.8]),
    ("run 14\nq8 / 256K", "#cc0000", ":",
     [5275.0, 5460.1, 5389.3, 5299.8, 6547.5, 6366.2],
     [193.4, 174.3, 169.0, 158.7, 150.2, 161.7, 145.0]),
    ("run 15\nq8 / 153600", "#cc0000", "--",
     [7020.4, 7515.9, 7416.5, 7162.1, 6954.3, 6724.7],
     [244.1, 223.1, 203.8, 204.0, 183.9, 160.3, 152.5]),
    ("run 16\nq4 / 153600", "#cc6600", ":",
     [7169.7, 7675.7, 7695.3, 7614.0, 7439.9, 7412.2],
     [250.6, 217.5, 212.6, 197.1, 189.6, 175.3, 165.2]),
    ("run 17\nq4 / 256K", "#cc6600", "-.",
     [6657.6, 7170.6, 7204.0, 7121.7, 6967.6, 6966.4],
     [242.3, 224.4, 210.0, 197.4, 179.0, 163.4, 162.7]),
    ("run 18\nq6 / 256K", "#aa8800", ":",
     [5196.9, 5374.5, 5326.9, 5251.5, 5125.6, 5940.3],
     [205.8, 180.1, 162.6, 161.9, 154.1, 146.9, 155.5]),
    ("run 19\nq6 / 153600", "#aa8800", "--",
     [7005.6, 7564.7, 7532.3, 7377.3, 7069.0, 7107.8],
     [244.2, 243.7, 213.4, 196.2, 185.7, 173.0, 157.1]),
]

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 9), sharex=True)
for label, color, ls, pre, dec in runs:
    ax1.plot(xs_pre, pre, color=color, ls=ls, marker="s", lw=1.8, ms=5, label=label)
    ax2.plot(xs_dec, dec, color=color, ls=ls, marker="o", lw=1.8, ms=5)

ax1.set_title("Prefill throughput (tok/s) — Qwen4-35B-A3B, radiance, IQR-V4 (iq3r / iq4r) + DFlash2")
ax1.grid(alpha=0.25)
ax1.set_ylabel("tokens/sec")
ax1.legend(fontsize=6.5, ncol=3, framealpha=0.9)

ax2.set_title("Decode throughput (tok/s, window median)")
ax2.grid(alpha=0.25)
ax2.set_ylabel("tokens/sec")
xlabels = ["~short", "4k", "16k", "32k", "64k", "96k", "128k"]
ax2.set_xticks(xs_dec)
ax2.set_xticklabels(xlabels)
ax2.set_xlabel("Prompt / context length")
ax2.text(0.5, 0.04, "96k/128k medians rest on 2 runs each; run 12 verifies run 11;\n"
         "runs 14–19: Q4 KV-cache sweep (q4/q6/q8 × 153600/256K ctx)",
         transform=ax2.transAxes, ha="center", fontsize=8, style="italic")

fig.suptitle("Qwen4-35B-A3B — radiance 2.6.0, expert_tiered (15.6 GB VRAM + 22.2 GB RAM)\n"
             "Radeon 9070 XT, 2026-12-07/08 (green = iq3r 11–12, orange = Q4 iq4r, red = q8 cache, gold = q6 cache)",
             fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "qwen4-35b-a3b-radiance.png"), dpi=200)
print("saved qwen4-35b-a3b-radiance.png")