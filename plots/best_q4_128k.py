#!/usr/bin/env python3
"""Winners per model across context length: prefill on top, decode below.

Same style as the per-model plots, but each model contributes only its
winning combo (highest total prefill@128k + decode@128k among runs that
reached 128k). No other engines are plotted.

Outputs: plots/best_q4_128k.png
Run: uv run --with matplotlib python best_q4_128k.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# short-context decode, then 4k..128k
decode_x = [0.02, 4, 16, 32, 64, 96, 128]
prefill_x = [4, 16, 32, 64, 96, 128]
decode_ticks = ["~16/90/243", "4k", "16k", "32k", "64k", "96k", "128k"]

RUNS = [
    {
        # Ornith winner: exllamav3 EXL3 4.0 bpw, tweaked no-specish baseline
        # (FULL RUN 13:55Z; 96k/128k decode on 2 runs each — see
        # ornith-1-5-tweaks.md). Beats old DFlash2 winner 1168 + 57.3 = 1725
        # by 1924.5 + 55.7 = 2480.
        "label": "Ornith 1.5 35B-A3B — EXL3 4.0bpw, no-spec tweaked (13:55Z)",
        "color": "#d62728",
        "prefill": [2293.7, 2405.7, 2473.1, 2310.5, 1998.1, 1924.5],
        "decode": [91.8, 93.8, 99.6, 86.3, 72.7, 59.7, 55.7],
    },
    {
        # Qwen3.6 winner: EXL3 4.0 bpw, MTP (2 draft tokens, no external
        # drafter) on the tweaked baseline, chunk 5120 (12:59Z FULL RUN)
        # 128k total 2 009 + 82.8 = 2 092.
        "label": "Qwen3.6-35B-A3B — EXL3 4.0bpw, MTP 2, chunk 5120 (12:59Z)",
        "color": "#1f77b4",
        "prefill": [2314, 2566, 2606, 2411, 2178, 2009],
        "decode": [109.4, 110.0, 103.9, 101.3, 93.2, 89.5, 82.8],
    },
    {
        # Qwen4 winner: radiance engine, IQR-V4 (iq3r) trunk + bundled DFlash2
        # drafter, expert_tiered placement (18:28Z). 128k total 9 041 + 204.0 =
        # 9 245 — over 3x the EXL3 3.65 bpw winner (2 819 + 79.5 = 2 899). Run
        # 12 (18:45Z) reproduces it within ~2%. See QWEN4-35B-A3B.md.
        # * ran with wrong sampling settings — the 2026-12-08 sweep (runs
        # 14-19) uses proper temp / top-p / top-k / min-p.
        "label": "Qwen4-35B-A3B — radiance, IQR-V4 iq3r + DFlash2 (18:28Z)*",
        "color": "#008800",
        "prefill": [9386.4, 9536.3, 9407.2, 9290.9, 9120.5, 9040.6],
        "decode": [275.3, 264.4, 247.1, 247.7, 213.7, 211.2, 204.0],
    },
    {
        # Qwen4 Q4 sweep entry: radiance engine, Q4 (iq4r) trunk, q8 KV
        # cache, 153600 max context (2026-12-08 08:51Z, run 15), proper
        # temp / top-p / top-k / min-p. 128k total 6 725 + 152.5 = 6 877 —
        # the q8 cache costs ~9% vs the q4-cache Q4 run (run 16). See
        # QWEN4-35B-A3B.md.
        "label": "Qwen4-35B-A3B — radiance, Q4 iq4r, q8 cache, 153600 ctx (08:51Z)",
        "color": "#8c564b",
        "prefill": [7020.4, 7515.9, 7416.5, 7162.1, 6954.3, 6724.7],
        "decode": [244.1, 223.1, 203.8, 204.0, 183.9, 160.3, 152.5],
    },
    {
        # Qwen4 on exllamav3: EXL3 3.65 bpw, DFlash2 (4 drafts), pinned
        # experts + 112 offloaded + 180K max context (2026-12-07 13:12Z).
        # 128k total 2 819 + 79.5 = 2 899 — the best EXL3 combo, but ~3x
        # below the radiance winner. See QWEN4-35B-A3B.md.
        "label": "Qwen4-35B-A3B — EXL3 3.65bpw, DFlash2 (4) pinned, 112 off / 180K",
        "color": "#17becf",
        "prefill": [2405.7, 2566.3, 2792.7, 2869.9, 2805.2, 2819.1],
        "decode": [102.9, 98.1, 87.9, 88.0, 81.9, 77.7, 79.5],
    },
    {
        # QFN Coder (only run): Polystrata nov-7, --spec 2
        "label": "Qwen3.8-Flash-Next Coder — IQ1_M, Polystrata (--spec 2)",
        "color": "#2ca02c",
        "prefill": [1186.1, 1465.5, 1520.0, 1554.3, 1543.6, 1571.6],
        "decode": [68.1, 44.6, 46.2, 46.0, 45.1, 45.0, 44.0],
    },
    {
        # KAT-Coder winner: EXL3 5.0 bpw (hq), tweaked (chunk 5120, MTP 2,
        # cpu_moe_split_experts 190 — the OOM floor), 2026-11-17 11:30Z.
        # 128k total 1 203 + 53.6 = 1 257. See KAT-Coder.md.
        "label": "KAT-Coder V2.5 Dev — EXL3 5.0bpw (hq), MTP 2, chunk 5120",
        "color": "#e6550d",
        "prefill": [1284.0, 1349.0, 1375.0, 1324.0, 1261.0, 1203.0],
        "decode": [66.7, 73.1, 65.4, 64.9, 60.9, 57.0, 53.6],
    },
    {
        # Nemotron 3.5 Lightning winner: EXL3 3.25 bpw, Q8 cache, no-spec,
        # 2026-11-17 15:12Z full run (max_context 153600). 128k total
        # 2 973 + 78.8 = 3 052. See NEMOTRON3.5-LIGHTNING.md.
        "label": "Nemotron 3.5 Lightning 30B-A3B — EXL3 3.25bpw, Q8 cache",
        "color": "#9467bd",
        "prefill": [3380.0, 3758.0, 3627.0, 3400.0, 3163.0, 2973.0],
        "decode": [102.6, 102.3, 101.1, 96.8, 88.9, 82.8, 78.8],
    },
]


def main():
    # Three-row grid: prefill on top, shared legend in its own band in the
    # middle, decode below — so the legend never covers a plot.
    fig = plt.figure(figsize=(10.5, 9.5))
    gs = fig.add_gridspec(3, 1, height_ratios=[1, 0.28, 1])
    ax_pre = fig.add_subplot(gs[0])
    ax_dec = fig.add_subplot(gs[2], sharex=ax_pre)
    ax_leg = fig.add_subplot(gs[1])
    ax_leg.axis("off")

    for r in RUNS:
        ax_pre.plot(prefill_x, r["prefill"], marker="o", color=r["color"],
                    lw=1.8, ms=5, label=r["label"])
        ax_dec.plot(decode_x, r["decode"], marker="o", color=r["color"],
                    lw=1.8, ms=5, label=r["label"] + " (median)")

    ax_pre.set_title("Prefill throughput (tok/s)")
    ax_pre.grid(True, alpha=0.25)

    ax_dec.set_title("Decode throughput (tok/s, median)")
    ax_dec.grid(True, alpha=0.25)
    ax_dec.set_xticks(decode_x, decode_ticks)
    ax_dec.set_xlabel("Prompt / context length")

    # One shared legend between the two graphs (prefill labels; the decode
    # titles already say the values are medians).
    handles, labels = ax_pre.get_legend_handles_labels()
    ax_leg.legend(
        handles, labels, loc="center", ncol=2, fontsize=8,
        framealpha=0.9, borderpad=0.4, handletextpad=0.4, columnspacing=1.0,
    )

    fig.suptitle(
        "Best Q4-class combo per model\n(highest total prefill + decode @128k)\n"
        "* radiance iq3r runs used wrong sampling settings; the Q4 iq4r sweep "
        "runs use proper temp / top-p / top-k / min-p",
        y=0.995,
    )
    out = os.path.join(os.path.dirname(__file__), "best_q4_128k.png")
    fig.tight_layout(rect=(0, 0, 1, 0.90))
    fig.savefig(out, dpi=150)
    print("saved", out)


if __name__ == "__main__":
    main()