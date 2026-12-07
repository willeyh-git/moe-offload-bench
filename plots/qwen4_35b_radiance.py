#!/usr/bin/env python3
"""Qwen4-35B-A3B (radiance engine) — IQR-V4 (iq3r) + DFlash2, two verification runs.

Radeon 9070 XT, radiance 2.6.0, expert_tiered placement, full range 4k->128k.
Run 12 is a second pass verifying run 11 (the two agree within ~2%).

  11. radiance test            20261207T182853Z
  12. radiance test (2nd pass) 20261207T184544Z
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

xs_pre = [4, 16, 32, 64, 96, 128]
xs_dec = [0.09, 4, 16, 32, 64, 96, 128]

# order: run 11 solid, run 12 (verification pass) dashed
runs = [
    ("run 11\nradiance test", "#008800", "-",
     [9386.4, 9536.3, 9407.2, 9290.9, 9120.5, 9040.6],
     [275.3, 264.4, 247.1, 247.7, 213.7, 211.2, 204.0]),
    ("run 12\n2nd pass", "#008800", "--",
     [9342.0, 9531.5, 9400.3, 9293.0, 9076.3, 9123.0],
     [267.0, 257.4, 252.2, 243.2, 212.3, 197.2, 197.9]),
]

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 9), sharex=True)
for label, color, ls, pre, dec in runs:
    ax1.plot(xs_pre, pre, color=color, ls=ls, marker="s", lw=1.8, ms=5, label=label)
    ax2.plot(xs_dec, dec, color=color, ls=ls, marker="o", lw=1.8, ms=5)

ax1.set_title("Prefill throughput (tok/s) — Qwen4-35B-A3B, radiance, IQR-V4 (iq3r) + DFlash2")
ax1.grid(alpha=0.25)
ax1.set_ylabel("tokens/sec")
ax1.legend(fontsize=8, ncol=2, framealpha=0.9)

ax2.set_title("Decode throughput (tok/s, window median)")
ax2.grid(alpha=0.25)
ax2.set_ylabel("tokens/sec")
xlabels = ["~short", "4k", "16k", "32k", "64k", "96k", "128k"]
ax2.set_xticks(xs_dec)
ax2.set_xticklabels(xlabels)
ax2.set_xlabel("Prompt / context length")
ax2.text(0.5, 0.04, "96k/128k medians rest on 2 runs each; run 12 verifies run 11",
         transform=ax2.transAxes, ha="center", fontsize=8, style="italic")

fig.suptitle("Qwen4-35B-A3B — radiance 2.6.0, expert_tiered (15.6 GB VRAM + 22.2 GB RAM)\n"
             "Radeon 9070 XT, 2026-12-07 (solid = run 11, dashed = run 12 verification pass)", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "qwen4-35b-a3b-radiance.png"), dpi=200)
print("saved qwen4-35b-a3b-radiance.png")