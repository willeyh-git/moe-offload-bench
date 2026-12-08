#!/usr/bin/env python3
"""Qwen4-35B-A3B — best exllamav3 run vs best radiance run.

Radeon 9070 XT, full range 4k->128k.

  exllamav3: EXL3 3.65 bpw, DFlash2 (4 drafts), pinned experts + 112
             offloaded + 180K max context — 20261207T131200Z (run 10 of
             the bake-off; 128k total 2 819 + 79.5 = 2 899).
  radiance:  IQR-V4 (iq3r) trunk + bundled DFlash2 drafter, expert_tiered
             placement — 20261207T182853Z (run 11; 128k total
             9 041 + 204.0 = 9 245). Run 12 verifies it within ~2%.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(__file__)

xs_pre = [4, 16, 32, 64, 96, 128]
xs_dec = [0.09, 4, 16, 32, 64, 96, 128]

runs = [
    ("exllamav3 — EXL3 3.65bpw, DFlash2 (4) pinned,\n112 off / 180K (13:12Z)", "#17becf",
     [2405.7, 2566.3, 2792.7, 2869.9, 2805.2, 2819.1],
     [102.9, 98.1, 87.9, 88.0, 81.9, 77.7, 79.5]),
    ("radiance — IQR-V4 (iq3r) + DFlash2,\nexpert_tiered (18:28Z)", "#008800",
     [9386.4, 9536.3, 9407.2, 9290.9, 9120.5, 9040.6],
     [275.3, 264.4, 247.1, 247.7, 213.7, 211.2, 204.0]),
]

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 9), sharex=True)
for label, color, pre, dec in runs:
    ax1.plot(xs_pre, pre, color=color, marker="s", lw=1.8, ms=5, label=label)
    ax2.plot(xs_dec, dec, color=color, marker="o", lw=1.8, ms=5, label=label)

ax1.set_title("Prefill throughput (tok/s) — Qwen4-35B-A3B, best exllamav3 vs best radiance")
ax1.grid(alpha=0.25)
ax1.set_ylabel("tokens/sec")
ax1.legend(fontsize=8, framealpha=0.9)

ax2.set_title("Decode throughput (tok/s, window median)")
ax2.grid(alpha=0.25)
ax2.set_ylabel("tokens/sec")
ax2.set_xticks(xs_dec)
ax2.set_xticklabels(["~short", "4k", "16k", "32k", "64k", "96k", "128k"])
ax2.set_xlabel("Prompt / context length")
ax2.text(0.5, 0.04, "96k/128k medians rest on 2 runs each; radiance run 12 verifies run 11 within ~2%",
         transform=ax2.transAxes, ha="center", fontsize=8, style="italic")

fig.suptitle("Qwen4-35B-A3B — best exllamav3 (2 819 / 79.5 @128k) vs best radiance (9 041 / 204.0 @128k)\n"
             "Radeon 9070 XT, 2026-12-07 — radiance wins by ~3.2x prefill / ~2.6x decode", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "qwen4-35b-a3b-exl3-vs-radiance.png"), dpi=200)
print("saved qwen4-35b-a3b-exl3-vs-radiance.png")