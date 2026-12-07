#!/usr/bin/env python3
"""Qwen4-35B-A3B (EXL3 3.65 bpw) — 8-run bake-off, chunk & speculation.

Radeon 9070 XT, TabbyApi / exllamav3, full range 4k→128k.

Runs (2026-12-06 → 2026-12-07), all chunk settings are chunk_size;
tags without "draft MTP" run the repo-default DFlash2 drafter:
  1. defaults (no chunk tweak, no spec)        20261206T184542Z
  2. chunk 4096, no spec                       20261206T190850Z
  3. chunk 5120, no spec                       20261206T201657Z
  4. chunk 5120, DFlash2 (4 drafts)            20261206T203139Z
  5. chunk 5120, DFlash2 (3 drafts)            20261206T204316Z
  6. chunk 5120, MTP (3 drafts)                20261207T073100Z
  7. chunk 5120, MTP (2 drafts)                20261207T074516Z
  8. chunk 5120, DFlash2 (2 drafts)            20261207T075738Z
  9. chunk 5120, DFlash2 (4), pinned experts   20261207T123922Z
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

xs_pre = [4, 16, 32, 64, 96, 128]
xs_dec = [0.09, 4, 16, 32, 64, 96, 128]

# order: lightest first, keep the chunk-tweak ladder readable
runs = [
    ("defaults\n(no spec)", "#2ca02c", "-",
     [1160.9, 1261.6, 1293.8, 1307.1, 1309.7, 1307.2],
     [48.7, 53.8, 51.9, 54.8, 54.8, 48.4, 47.5]),
    ("chunk 4096\n(no spec)", "#1f77b4", "-",
     [1979.9, 2289.5, 2392.2, 2418.2, 2422.6, 2406.4],
     [60.8, 55.8, 54.4, 58.6, 58.5, 65.3, 59.5]),
    ("chunk 5120\n(no spec)", "#000000", "-",
     [1988.2, 2295.0, 2464.3, 2545.4, 2529.7, 2535.1],
     [56.7, 54.6, 59.1, 59.0, 65.3, 52.1, 64.1]),
    ("DFlash2 (3)", "#9467bd", "-",
     [2017.0, 2311.7, 2477.6, 2554.7, 2537.4, 2540.1],
     [64.5, 69.2, 70.5, 69.1, 72.9, 70.1, 70.7]),
    ("DFlash2 (2)", "#bcbd22", "-",
     [2032.1, 2312.8, 2476.5, 2555.1, 2539.1, 2542.3],
     [63.7, 65.7, 64.7, 65.2, 66.6, 67.0, 66.8]),
    ("MTP (2)", "#00bcd4", "-",
     [1984.5, 2243.3, 2398.4, 2464.7, 2448.1, 2452.5],
     [68.2, 66.3, 69.2, 69.4, 69.1, 68.3, 63.2]),
    ("MTP (3)", "#e00080", "-",
     [1968.8, 2221.2, 2384.8, 2457.3, 2439.2, 2441.8],
     [59.2, 60.5, 64.1, 62.3, 62.9, 61.0, 61.4]),
    ("DFlash2 (4)", "#d62728", "-",
     [2003.7, 2302.3, 2469.8, 2554.4, 2536.1, 2542.6],
     [64.8, 72.5, 69.7, 73.7, 71.7, 68.1, 71.9]),
    ("DFlash2 (4)\npinned", "#aa4465", "--",
     [2287.5, 2469.4, 2700.4, 2783.7, 2752.5, 2749.6],
     [81.9, 86.0, 81.7, 76.9, 72.1, 70.7, 64.2]),
    ("DFlash2 (4) pinned\n112 off / 180K", "#008800", "--",
     [2405.7, 2566.3, 2792.7, 2869.9, 2805.2, 2819.1],
     [102.9, 98.1, 87.9, 88.0, 81.9, 77.7, 79.5]),
]

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 9), sharex=True)
for label, color, ls, pre, dec in runs:
    ax1.plot(xs_pre, pre, color=color, ls=ls, marker="s", lw=1.8, ms=5, label=label)
    ax2.plot(xs_dec, dec, color=color, ls=ls, marker="o", lw=1.8, ms=5)

ax1.set_title("Prefill throughput (tok/s) — Qwen4-35B-A3B, EXL3 3.65 bpw")
ax1.grid(alpha=0.25)
ax1.set_ylabel("tokens/sec")
ax1.legend(fontsize=8, ncol=2, framealpha=0.9)

ax2.set_title("Decode throughput (tok/s, window median)")
ax2.grid(alpha=0.25)
ax2.set_ylabel("tokens/sec")
xlabels = ["~90", "4k", "16k", "32k", "64k", "96k", "128k"]
ax2.set_xticks(xs_dec)
ax2.set_xticklabels(xlabels)
ax2.set_xlabel("Prompt / context length")
ax2.text(0.5, 0.04, "96k/128k medians rest on 2 runs each", transform=ax2.transAxes,
         ha="center", fontsize=8, style="italic")

fig.suptitle("Qwen4-35B-A3B — EXL3 3.65 bpw, exllamav3 chunk & speculation bake-off\n"
             "Radeon 9070 XT, 2026-12-06/07 (DFlash2 = repo default drafter; solid green = winner)", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "qwen4-35b-a3b-3.65bpw.png"), dpi=200)
print("saved qwen4-35b-a3b-3.65bpw.png")