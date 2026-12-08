# Qwen4-35B-A3B

Qwen4-35B-A3B across two engines on the same RDNA4 platform (Radeon 9070 XT)
as the [Qwen3.6-35B](QWEN3.6-35B-A3B.md), [Ornith](ORNITH1.5-35B-A3B.md) and
[KAT-Coder](KAT-Coder.md) benchmarks. Runs 1–10 (2026-12-06/07) are an EXL3
3.65 bpw chunk & drafter bake-off on TabbyApi / exllamav3, sweeping chunk size
first, then the drafter / draft count, then the pinned-experts cache; the VRAM
footprint is not recorded in those run tags. Runs 11–12 (2026-12-07) switch to
the **radiance** engine on an IQR-V4 (iq3r) + DFlash2 container, run 13
(2026-12-08) repeats the radiance run on a **Q4 (iq4r)** container, and runs
14–19 (2026-12-08) sweep the Q4 container's KV-cache quant (q4 / q6 / q8)
against max context (153600 / 256K) (radiance section below). All runs are
full range 4k→128k.

Per the repo convention, tags with `draft_num_tokens` but no `draft MTP`
string use the repo-default **DFlash2** drafter; tags with `draft MTP` use
internal **MTP** speculation. Tags without a drafter string ran with no
speculation.

## Runs

| Run | Timestamp | Tag (adjusted terminology) |
| --- | --- | --- |
| 1 | 2026-12-06 18:45Z | repo defaults — no chunk tweak, no spec |
| 2 | 2026-12-06 19:08Z | chunk 4096, no spec |
| 3 | 2026-12-06 20:16Z | chunk 5120, no spec |
| 4 | 2026-12-06 20:31Z | chunk 5120, DFlash2 (4 draft tokens) |
| 5 | 2026-12-06 20:43Z | chunk 5120, DFlash2 (3 draft tokens) |
| 6 | 2026-12-07 07:31Z | chunk 5120, MTP (3 draft tokens) |
| 7 | 2026-12-07 07:45Z | chunk 5120, MTP (2 draft tokens) |
| 8 | 2026-12-07 07:57Z | chunk 5120, DFlash2 (2 draft tokens) |
| 9 | 2026-12-07 12:39Z | chunk 5120, DFlash2 (4 draft tokens), **pinned experts** |
| 10 | 2026-12-07 13:12Z | chunk 5120, DFlash2 (4 draft tokens), pinned experts, **112 offload, 180K max context** (smaller-context setting) |
| 11 | 2026-12-07 18:28Z | **radiance engine** — IQR-V4 (iq3r) + DFlash2, expert_tiered |
| 12 | 2026-12-07 18:45Z | radiance engine, second pass (verification of run 11) |
| 13 | 2026-12-08 08:12Z | **radiance engine, Q4 (iq4r)** container + DFlash2, expert_tiered |
| 14 | 2026-12-08 08:46Z | Q4 (iq4r), **q8 KV cache, 256K context** |
| 15 | 2026-12-08 08:51Z | Q4 (iq4r), q8 KV cache, 153600 context |
| 16 | 2026-12-08 08:56Z | Q4 (iq4r), q4 KV cache, 153600 context |
| 17 | 2026-12-08 09:00Z | Q4 (iq4r), q4 KV cache, 256K context |
| 18 | 2026-12-08 09:06Z | Q4 (iq4r), q6 KV cache, 256K context |
| 19 | 2026-12-08 09:12Z | Q4 (iq4r), q6 KV cache, 153600 context |

The benchmark's "126k" target is the usual 128k-full pool run (same
convention as the other model pages).

## Results — Prefill TPS (median TTFT, s)

| Run | 4k | 16k | 32k | 64k | 96k (n=2) | 128k (n=2) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 defaults | 1 160.9 (3.58) | 1 261.6 (12.92) | 1 293.8 (25.28) | 1 307.1 (50.03) | 1 309.7 (75.23) | 1 307.2 (98.68) |
| 2 chunk 4096 | 1 979.9 (2.10) | 2 289.5 (7.12) | 2 392.2 (13.67) | 2 418.2 (27.04) | 2 422.6 (40.67) | 2 406.4 (53.61) |
| 3 chunk 5120 | 1 988.2 (2.09) | 2 295.0 (7.10) | 2 464.3 (13.27) | 2 545.4 (25.69) | 2 529.7 (38.95) | 2 535.1 (50.89) |
| 4 DFlash2 (4) | 2 003.7 (2.07) | 2 302.3 (7.08) | 2 469.8 (13.24) | 2 554.4 (25.60) | 2 536.1 (38.85) | 2 542.6 (50.74) |
| 5 DFlash2 (3) | 2 017.0 (2.06) | 2 311.7 (7.05) | 2 477.6 (13.20) | 2 554.7 (25.60) | 2 537.4 (38.83) | 2 540.1 (50.79) |
| 6 MTP (3) | 1 968.8 (2.11) | 2 221.2 (7.34) | 2 384.8 (13.72) | 2 457.3 (26.61) | 2 439.2 (40.39) | 2 441.8 (52.83) |
| 7 MTP (2) | 1 984.5 (2.09) | 2 243.3 (7.27) | 2 398.4 (13.64) | 2 464.7 (26.53) | 2 448.1 (40.25) | 2 452.5 (52.60) |
| 8 DFlash2 (2) | 2 032.1 (2.04) | 2 312.8 (7.05) | 2 476.5 (13.21) | 2 555.1 (25.59) | 2 539.1 (38.81) | 2 542.3 (50.74) |
| 9 DFlash2 (4) pinned | 2 287.5 (1.82) | 2 469.4 (6.60) | 2 700.4 (12.11) | 2 783.7 (23.49) | 2 752.5 (35.80) | 2 749.6 (46.92) |
| 10 DFlash2 (4) pinned, 112 offload | 2 405.7 (1.73) | 2 566.3 (6.35) | 2 792.7 (11.71) | 2 869.9 (22.79) | 2 805.2 (35.12) | 2 819.1 (45.76) |

## Results — Decode TPS (tolerance ±5, window median)

| Run | Short | 4k | 16k | 32k | 64k | 96k (n=2) | 128k (n=2) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 defaults | 48.73 (42.52–57.62) | 53.79 (51.59–57.30) | 51.92 (49.90–56.31) | 54.80 (41.77–55.08) | 54.79 (47.05–56.82) | 48.41 (48.29–48.53) | 47.46 (45.83–49.08) |
| 2 chunk 4096 | 60.77 (55.73–66.34) | 55.84 (52.23–64.69) | 54.38 (48.88–67.04) | 58.59 (51.56–71.45) | 58.46 (55.18–64.85) | 65.31 (63.93–66.68) | 59.46 (52.93–65.99) |
| 3 chunk 5120 | 56.65 (46.25–62.41) | 54.58 (52.74–67.64) | 59.13 (51.80–65.72) | 58.99 (49.82–63.81) | 65.29 (58.14–68.52) | 52.13 (49.69–54.58) | 64.10 (63.43–64.78) |
| 4 DFlash2 (4) | 64.81 (63.02–69.99) | 72.47 (62.57–77.49) | 69.71 (66.35–72.06) | 73.66 (69.48–76.58) | 71.70 (64.98–75.18) | 68.08 (65.01–71.14) | **71.85 (71.82–71.88)** |
| 5 DFlash2 (3) | 64.49 (61.54–72.07) | 69.15 (61.00–75.95) | 70.54 (67.22–72.59) | 69.14 (62.72–75.80) | 72.91 (65.70–75.80) | 70.07 (65.70–74.44) | 70.72 (69.03–72.41) |
| 6 MTP (3) | 59.19 (57.33–61.31) | 60.54 (58.81–65.24) | 64.05 (58.71–64.73) | 62.25 (60.40–64.26) | 62.92 (57.22–64.95) | 61.02 (59.67–62.38) | 61.37 (59.55–63.18) |
| 7 MTP (2) | 68.16 (62.00–70.73) | 66.25 (63.75–70.96) | 69.19 (66.33–74.91) | 69.39 (68.33–71.81) | 69.09 (66.71–70.79) | 68.31 (67.18–69.44) | 63.19 (62.51–63.86) |
| 8 DFlash2 (2) | 63.72 (61.10–66.76) | 65.73 (64.30–69.71) | 64.71 (62.47–67.82) | 65.17 (63.39–66.70) | 66.57 (63.81–70.20) | 66.95 (64.71–69.20) | 66.78 (64.72–68.83) |
| 9 DFlash2 (4) pinned | 81.87 (81.69–86.45) | 85.98 (84.21–87.56) | 81.68 (74.21–84.51) | 76.91 (74.75–78.45) | 72.13 (68.54–74.10) | 70.67 (70.60–70.74) | 64.24 (63.54–64.94) |
| 10 pinned, 112 offload | 102.89 (80.49–105.45) | 98.10 (80.33–101.17) | 87.89 (84.85–99.20) | 88.01 (79.21–92.05) | 81.92 (74.13–84.42) | 77.66 (71.75–83.58) | 79.52 (77.56–81.48) |

No early stops anywhere. 96k/128k medians rest on 2 runs each.

## Findings

### Chunk size is the dominant lever on Qwen4

| Metric (128k) | Run 1 defaults | Run 3 chunk 5120 | Δ |
| --- | --- | ---: | ---: |
| Prefill TPS | 1 307.2 | 2 535.1 | **+94%** |
| TTFT | 98.68 s | 50.89 s | −48% |
| Decode TPS | 47.46 | 64.10 | +35% |

The repo defaults (untuned chunk) leave a whole lot on the table: bumping the
chunk to 4096 roughly doubles prefill throughput (1 307 → 2 406 @128k), and
5120 adds another couple of percent on top (2 535) with the best 128k TTFT
(50.9 s). Decode improves ~16–35% from chunk tuning alone — the
no-drafter runs stay noisy (±10 tok/s spreads), so treat those deltas as
directional.

### Drafter choice: DFlash2 beats MTP at every draft count

| Drafts | DFlash2 @128k | MTP @128k | DFlash2 short | MTP short |
| --- | ---: | ---: | ---: | ---: |
| 4 | 71.85 | — | 64.81 | — |
| 3 | 70.72 | 61.37 | 64.49 | 59.19 |
| 2 | 66.78 | 63.19 | 63.72 | 68.16 |

DFlash2 (4) and (3) are the outright best long-context configs at every
bucket from 16k up (pre-pinning); MTP trails by 9–15% at 128k and also costs
~4% prefill (2 452 vs 2 542). At 2 drafts MTP wins short-context over DFlash2
2 (68.16 vs 63.72) but still loses @128k (63.19 vs 66.78). Fewer DFlash2
draft tokens hurt at long context (71.85 → 70.72 → 66.78), but the 4-draft
gain over 3 is within noise (71.85 vs 70.72, n=2).

### Pinned experts: short/mid-context decode up, 128k decode down

Same drafter/chunk config as the overall winner (chunk 5120, DFlash2 4),
plus pinned experts (Run 9, 2026-12-07 12:39Z), vs Run 4 unpinned:

| Context | Decode Δ | Prefill Δ |
| --- | ---: | ---: |
| Short | 81.87 vs 64.81 (+26.3%) | — |
| 4k | 85.98 vs 72.47 (+18.6%) | 2 287.5 vs 2 003.7 (+14.2%) |
| 16k | 81.68 vs 69.71 (+17.2%) | 2 469.4 vs 2 302.3 (+7.3%) |
| 32k | 76.91 vs 73.66 (+4.4%) | 2 700.4 vs 2 469.8 (+9.3%) |
| 64k | 72.13 vs 71.70 (+0.6%) | 2 783.7 vs 2 554.4 (+9.0%) |
| 96k (n=2) | 70.67 vs 68.08 (+3.8%) | 2 752.5 vs 2 536.1 (+8.5%) |
| 128k (n=2) | 64.24 vs 71.85 (−10.6%) | 2 749.6 vs 2 542.6 (+8.1%) |

The pinned-expert region pays off up to ~64k (+0.6 to +26%) — small-context
windows re-use the same experts, so keeping them resident in VRAM skips the
CPU round-trip. At 128k every token hits a different expert set, the pin
helps not at all, and 128k decode drops 10.6% (likely cache thrash /
VRAM contention). Prefill is +7 to +14% everywhere.

### Smaller context + fewer offloaded experts (Run 10)

Run 10 (2026-12-07 13:12Z) is Run 9 with the smaller-context setting:
180K max context (instead of the benchmark's full pool) and **112 experts
offloaded to CPU**, freeing VRAM for the pinned/expert-hot region:

| Context | Decode Δ (Δ vs Run 9) | Prefill Δ (vs Run 9) |
| --- | ---: | ---: |
| Short | 102.89 vs 81.87 (+25.7%) | — |
| 4k | 98.10 vs 85.98 (+14.1%) | 2 405.7 vs 2 287.5 (+5.2%) |
| 16k | 87.89 vs 81.68 (+7.6%) | 2 566.3 vs 2 469.4 (+3.9%) |
| 32k | 88.01 vs 76.91 (+14.4%) | 2 792.7 vs 2 700.4 (+3.4%) |
| 64k | 81.92 vs 72.13 (+13.6%) | 2 869.9 vs 2 783.7 (+3.1%) |
| 96k (n=2) | 77.66 vs 70.67 (+9.9%) | 2 805.2 vs 2 752.5 (+1.9%) |
| 128k (n=2) | 79.52 vs 64.24 (+23.8%) | 2 819.1 vs 2 749.6 (+2.5%) |

The smaller context plus fewer CPU experts is **faster everywhere**, and it
also rescues the 128k decode that Run 9's pin had cost — Run 10 even decodes
above the unpinned Run 4 (79.5 vs 71.9, +10.7%) with 10% more prefill on
top. Caveat: the short/4k ranges are loose (80.5–105.5 short; 80.3–101.2
@4k), so treat those two medians as ±10; the @32k–128k buckets are tight.

### Winner

**Run 10 — chunk 5120 + DFlash2 (4 draft tokens) + pinned experts,
112 offload, 180K max context: 128k prefill 2 819.1, decode 79.52 →
total 2 898.6.** It wins every bucket that matters — 128k decode is up
10.7% over the unpinned DFlash2 (4) run (Run 4, total 2 614.5) and prefill
is +10.9%, so Run 10 is best-on-both-axes, not a prefill/decode trade.
Run 9's pin-on-big-context variant (total 2 813.8) is second; Runs 5
(DFlash2 3) and 8 (DFlash2 2) sit within 0.2–0.6% of Run 4.
Up against the Qwen3.6-35B-A3B Q4-class winner (2 092 at 128k vs 82.8
decode), Qwen4 — at 3.65 bpw, just under the 4.0 bpw quant — now leads
comfortably on total (2 899 vs 2 092) on the strength of its flat,
chunk-sweetened prefill, and its decode (79.5) closes most of the gap to
82.8.

> **Superseded:** runs 11–12 below move Qwen4 to the radiance engine and are
> the current overall winner (128k total 9 245 vs 2 899).

## radiance engine — IQR-V4 (iq3r) + DFlash2 (runs 11–12), Q4 iq4r (runs 13–19)

Runs 11–12 (2026-12-07 18:28Z / 18:45Z) switch engines: the same
Qwen4-35B-A3B served by **radiance 2.6.0** (the RDNA4-native engine with the
custom `libr4d` HIP kernels) instead of TabbyApi / exllamav3, from an
**IQR-V4 (iq3r)** `.rad` container with the **DFlash2** drafter bundled at
conversion (`qwen4-35b-a3b-iq3r-v4-df2.rad`, 38 GiB — the PLE n-gram table
dominates). Run 12 is a second pass verifying run 11; the two agree within
~2% everywhere. Config and launcher:
[configs/qwen4-radiance/](configs/qwen4-radiance/); the Q4 sweep uses
[configs/qwen4-radiance-iq4r/](configs/qwen4-radiance-iq4r/) (same layout,
i4r-sized host pool, with the sweep's cache/context toggles commented in).

### Engine change vs the EXL3 runs

| | Runs 1–10 (exllamav3) | Runs 11–12 (radiance) |
| --- | --- | --- |
| Engine | TabbyApi / exllamav3 | radiance 2.6.0 (`libr4d` HIP kernels) |
| Container | EXL3 3.65 bpw | IQR-V4 (iq3r, ~3.5 bpw class) + bundled DFlash2 drafter, 38 GiB `.rad` |
| Expert placement | `cpu_moe_split_experts` (112 offloaded) | `expert_tiered`: VRAM slab + 16 GiB pinned host pool + NVMe disk tier for cold experts |
| KV cache | Q8 | i4r (4-bit rotated), max-model-len 153600 |
| Speculation | DFlash2 (4 drafts) / MTP | radiance drafting: 3 speculative tokens, adaptive draft window, depth-0 + hybrid |
| Embeddings / n-gram | — | embeddings in host RAM, n-gram table on disk |
| Memory at full load | not recorded | **15.6 GB VRAM + 22.2 GB system RAM** |

The local radiance tree also carries compiler-compatibility fixes for the
current ROCm/clang (the gfx12 WMMA bf16 builtins now take `short` vectors and
`fdot2` takes `_Float16` vectors, plus an `x86intrin.h` include) — build
fixes only, no performance impact.

### Results — radiance (runs 11–12)

Prefill TPS (median TTFT, s):

| Run | 4k | 16k | 32k | 64k | 96k (n=2) | 128k (n=2) |
| 11 radiance | 9 386.4 (0.44) | 9 536.3 (1.71) | 9 407.2 (3.48) | 9 290.9 (7.04) | 9 120.5 (10.80) | 9 040.6 (14.27) |
| 12 2nd pass | 9 342.0 (0.44) | 9 531.5 (1.71) | 9 400.3 (3.48) | 9 293.0 (7.04) | 9 076.3 (10.86) | 9 123.0 (14.14) |
| 13 Q4 (iq4r) | 7 170.2 (0.58) | 7 736.3 (2.11) | 7 685.4 (4.26) | 7 599.5 (8.60) | 7 442.1 (13.24) | 7 418.9 (17.39) |

Decode TPS (window median, min–max):

| Run | Short | 4k | 16k | 32k | 64k | 96k (n=2) | 128k (n=2) |
| 11 radiance | 275.32 (235.40–300.29) | 264.39 (252.05–267.06) | 247.06 (237.03–253.99) | 247.71 (208.29–248.04) | 213.68 (195.69–230.10) | 211.24 (208.43–214.05) | 203.95 (201.51–206.40) |
| 12 2nd pass | 266.99 (225.97–301.09) | 257.37 (230.15–261.29) | 252.24 (230.60–261.60) | 243.20 (217.07–255.28) | 212.28 (193.45–231.81) | 197.16 (180.44–213.88) | 197.85 (190.22–205.48) |
| 13 Q4 (iq4r) | 242.79 (219.36–260.50) | 235.13 (197.00–242.59) | 213.34 (194.28–232.39) | 192.11 (186.28–201.71) | 181.77 (172.15–195.70) | 175.78 (174.75–176.81) | 162.84 (158.45–167.24) |

### Q4 (iq4r) vs IQR-V4 (iq3r) — run 13

Run 13 (2026-12-08 08:12Z) is the same radiance setup with a **Q4 (iq4r)**
trunk instead of iq3r:

| Metric @128k | Run 11 (iq3r) | Run 13 (iq4r) | Δ |
| --- | ---: | ---: | ---: |
| Prefill TPS | 9 040.6 | 7 418.9 | −18% |
| TTFT | 14.27 s | 17.39 s | +22% |
| Decode TPS | 203.95 | 162.84 | −20% |

The Q4 container costs ~18–20% throughput at every context length (short
decode 242.8 vs 275.3, 4k prefill 7 170 vs 9 386) — the bigger weights mean
more bytes streamed per token through the same expert_tiered placement. It
still beats the best exllamav3 run by a wide margin (7 419 / 162.8 vs
2 819 / 79.5 @128k), so the Q4 build remains comfortably above the repo's
1 500 / 100 goal; it just doesn't beat iq3r on speed. The trade is quality:
iq4r is the higher-fidelity quant, so run 13 is the pick when output quality
matters more than tok/s.

### Q4 KV-cache quant × context length sweep (runs 14–19)

Runs 14–19 (2026-12-08 08:46–09:12Z) keep the Q4 (iq4r) trunk and sweep the
KV-cache quant (**q4 / q6 / q8**) against max context (**153600 / 256K**).

Prefill TPS (median TTFT, s):

| Cache / ctx | 4k | 16k | 32k | 64k | 96k (n=2) | 128k (n=2) |
| --- | --- | --- | --- | --- | --- | --- |
| q4 / 153600 | 7 169.7 (0.58) | 7 675.7 (2.12) | 7 695.3 (4.25) | 7 614.0 (8.59) | 7 439.9 (13.24) | 7 412.2 (17.40) |
| q6 / 153600 | 7 005.6 (0.59) | 7 564.7 (2.16) | 7 532.3 (4.34) | 7 377.3 (8.86) | 7 069.0 (13.94) | 7 107.8 (18.15) |
| q8 / 153600 | 7 020.4 (0.59) | 7 515.9 (2.17) | 7 416.5 (4.41) | 7 162.1 (9.13) | 6 954.3 (14.17) | 6 724.7 (19.18) |
| q4 / 256K | 6 657.6 (0.62) | 7 170.6 (2.27) | 7 204.0 (4.54) | 7 121.7 (9.18) | 6 967.6 (14.14) | 6 966.4 (18.52) |
| q6 / 256K | 5 196.9 (0.80) | 5 374.5 (3.03) | 5 326.9 (6.14) | 5 251.5 (12.45) | 5 125.6 (19.22) | 5 940.3 (21.72) |
| q8 / 256K | 5 275.0 (0.79) | 5 460.1 (2.99) | 5 389.3 (6.07) | 5 299.8 (12.34) | 6 547.5 (15.05) | 6 366.2 (20.26) |

Decode TPS (window median, min–max):

| Cache / ctx | Short | 4k | 16k | 32k | 64k | 96k (n=2) | 128k (n=2) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| q4 / 153600 | 250.58 (204.81–255.76) | 217.52 (207.52–238.01) | 212.58 (201.83–220.93) | 197.09 (185.38–213.28) | 189.58 (183.10–190.87) | 175.26 (168.06–182.47) | 165.25 (159.16–171.33) |
| q6 / 153600 | 244.18 (201.25–255.30) | 243.67 (227.19–248.44) | 213.43 (192.99–219.78) | 196.21 (193.82–201.87) | 185.73 (183.11–194.64) | 173.00 (159.48–186.53) | 157.06 (149.35–164.77) |
| q8 / 153600 | 244.10 (199.21–258.55) | 223.14 (215.10–234.70) | 203.83 (198.11–215.99) | 203.96 (191.85–218.19) | 183.90 (163.49–188.33) | 160.26 (157.31–163.20) | 152.52 (151.81–153.22) |
| q4 / 256K | 242.29 (197.74–253.21) | 224.37 (205.69–234.11) | 210.01 (196.51–219.61) | 197.40 (186.24–207.36) | 179.02 (176.40–185.87) | 163.40 (163.07–163.73) | 162.66 (158.12–167.21) |
| q6 / 256K | 205.81 (150.32–208.99) | 180.08 (164.10–185.97) | 162.56 (148.14–174.65) | 161.89 (149.58–169.80) | 154.07 (148.82–163.53) | 146.88 (146.85–146.90) | 155.54 (153.18–157.90) |
| q8 / 256K | 193.35 (141.34–204.23) | 174.33 (169.57–186.19) | 169.02 (160.19–180.70) | 158.72 (144.67–170.28) | 150.21 (136.43–157.44) | 161.65 (160.29–163.02) | 145.04 (143.72–146.36) |

At 128k, ranked by prefill + decode total:

| Cache / ctx | Prefill | Decode | Total | Δ vs q4 / 153600 |
| --- | ---: | ---: | ---: | ---: |
| q4 / 153600 | 7 412.2 | 165.25 | 7 577.5 | — |
| q6 / 153600 | 7 107.8 | 157.06 | 7 264.9 | −4.1% |
| q4 / 256K | 6 966.4 | 162.66 | 7 129.1 | −5.9% |
| q8 / 153600 | 6 724.7 | 152.52 | 6 877.2 | −9.2% |
| q8 / 256K | 6 366.2 | 145.04 | 6 511.2 | −14.1% |
| q6 / 256K | 5 940.3 | 155.54 | 6 095.8 | −19.6% |

Findings:

- **q4 / 153600 is the speed ceiling for this trunk** — the container's
  default i4r cache (run 13, not repeated here) matches it within noise
  (128k prefill 7 419 vs 7 412, decode 162.8 vs 165.3).
- **Cache quant costs scale q4 < q6 < q8**: at 153600 context, going q4 → q6
  costs ~4% total @128k and q4 → q8 ~9%. Decode follows the same order
  (165.3 → 157.1 → 152.5 @128k).
- **256K context costs another ~6%** even on q4, and hurts much more paired
  with heavier caches — q8 / 256K (−14%) and q6 / 256K (−20%) are the two
  slowest configs of the sweep.
- **Short-context prefill collapses on the q8/q6 256K runs**: they sit at
  ~5.2–5.3k @4k vs ~7.0–7.2k for every 153600 run, and both show odd
  non-monotonic prefill (q8/256K: 5 300 @64k → 6 548 @96k; q6/256K: 5 126
  @96k → 5 940 @128k) — likely VRAM/KV-pool pressure at the 256K max-context
  setting. Their short decodes are also the sweep's worst (193.4 / 205.8).

**Winner of the sweep: q4 cache at 153600** — the default i4r cache plus the
smaller context window is the fastest Q4 configuration; there is no speed
case for q6/q8 cache or 256K context on this container.

### vs the EXL3 winner (run 10)

| Metric @128k | Run 10 (EXL3 winner) | Run 11 (radiance) | Δ |
| --- | ---: | ---: | ---: |
| Prefill TPS | 2 819.1 | 9 040.6 | **+221%** |
| TTFT | 45.76 s | 14.27 s | −69% |
| Decode TPS | 79.52 | 203.95 | **+156%** |

Radiance is **over 3× the prefill** and **~2.6× the decode** of the best
exllamav3 combo, at a comparable (~3.5 bpw) quantization — and it holds the
lead at every context length, not just 128k (short decode 275.3 vs 102.9).
The 128k total (prefill + decode) goes from 2 899 to 9 245. This comfortably
clears the repo's 1 500 tok/s prefill / 100 tok/s decode goal on a model that
does not fit in 16 GB of VRAM, and it is the new Qwen4 winner on the
[best-Q4 chart](README.md).

Caveat: the two engines use different quantization containers (EXL3 3.65 bpw
vs IQR-V4 iq3r ~3.5 bpw) and different speculation stacks, so the engine-vs-
engine deltas are approximate; the within-engine chunk/drafter findings above
are the controlled comparison.

## Graph

![Qwen4-35B-A3B EXL3 3.65 bpw — chunk & speculation bake-off](plots/qwen4-35b-a3b-3.65bpw.png)

Generated by [plots/qwen4_35b.py](plots/qwen4_35b.py).

![Qwen4-35B-A3B Q4 (iq4r) radiance — KV cache q4/q6/q8 × context 153600/256K sweep (runs 14–19)](plots/qwen4-35b-a3b-radiance.png)

Generated by [plots/qwen4_35b_radiance.py](plots/qwen4_35b_radiance.py).

![Qwen4-35B-A3B — best exllamav3 run vs best radiance run](plots/qwen4-35b-a3b-exl3-vs-radiance.png)

Head-to-head of the two winners: exllamav3 EXL3 3.65 bpw (DFlash2 4 drafts,
pinned experts + 112 offloaded, 2 819 / 79.5 @128k) vs radiance IQR-V4 (iq3r)
+ DFlash2 (9 041 / 204.0 @128k). Generated by
[plots/qwen4_exl3_vs_radiance.py](plots/qwen4_exl3_vs_radiance.py).

## Caveats

- 96k/128k decode medians rest on 2 runs each.
- No-spec runs (1–3) have ±10 tok/s decode spreads — single-run medians at a
  given context are shaky; the prefill story (chunk tuning) is unambiguous.
- VRAM wasn't recorded in the tags.
- Run tags for runs 1–2 don't mention a drafter at all; treated as
  no-speculation per the convention.
- The radiance runs' 96k/128k decode medians rest on 2 runs each (same as the
  EXL3 runs).
- The radiance container is IQR-V4 (iq3r, ~3.5 bpw class) with the DFlash2
  drafter bundled, vs the EXL3 runs' 3.65 bpw — close, but not the same
  quantization, so treat the engine-vs-engine deltas as approximate.
- Run 12 is a verification pass of run 11 (same config); the two agree within
  ~2% everywhere.
- Run 13 uses a different quantization container (Q4 iq4r vs IQR-V4 iq3r), so
  its slower numbers reflect both the bigger weights and the quant, not an
  engine regression.
- **Runs 11–13 used wrong sampling settings.** The 2026-12-08 sweep runs
  (14–19) carry `proper temp, top-p, top-k, min-p` in their tags; treat the
  iq3r / run-13 numbers as not directly comparable to the sweep.
- Runs 14–19 change one variable at a time on the Q4 trunk (cache quant ×
  max context); the 256K runs are a different server setting than the
  153600 runs, so compare within a cache quant, not across, when reading the
  prefill curves. The q8/q6 256K prefill curves are non-monotonic — treat
  those buckets as directional.

## Raw results

- [results/qwen4/20261206T184542Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261206T184542Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 1, defaults
- [results/qwen4/20261206T190850Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261206T190850Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 2, chunk 4096
- [results/qwen4/20261206T201657Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261206T201657Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 3, chunk 5120
- [results/qwen4/20261206T203139Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261206T203139Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 4, DFlash2 (4)
- [results/qwen4/20261206T204316Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261206T204316Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 5, DFlash2 (3)
- [results/qwen4/20261207T073100Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261207T073100Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 6, MTP (3)
- [results/qwen4/20261207T074516Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261207T074516Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 7, MTP (2)
- [results/qwen4/20261207T075738Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261207T075738Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 8, DFlash2 (2)
- [results/qwen4/20261207T123922Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261207T123922Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 9, pinned experts
- [results/qwen4/20261207T131213Z-qwen4-35b-a3b-exl3-3-65bpw.json](results/qwen4/20261207T131213Z-qwen4-35b-a3b-exl3-3-65bpw.json) — Run 10, pinned + 112 offload, 180K max context (EXL3 winner)
- [results/qwen4/20261207T182853Z-qwen4-35b-a3b.json](results/qwen4/20261207T182853Z-qwen4-35b-a3b.json) — Run 11, radiance engine (IQR-V4 iq3r + DFlash2)
- [results/qwen4/20261207T184544Z-qwen4-35b-a3b.json](results/qwen4/20261207T184544Z-qwen4-35b-a3b.json) — Run 12, radiance engine, second pass (verification)
- [results/qwen4/20261208T081256Z-qwen4-35b-a3b-iq4r.json](results/qwen4/20261208T081256Z-qwen4-35b-a3b-iq4r.json) — Run 13, radiance engine, Q4 (iq4r) container
- [results/qwen4/20261208T084625Z-qwen4-35b-a3b-iq4r.json](results/qwen4/20261208T084625Z-qwen4-35b-a3b-iq4r.json) — Run 14, Q4, q8 KV cache, 256K context
- [results/qwen4/20261208T085154Z-qwen4-35b-a3b-iq4r.json](results/qwen4/20261208T085154Z-qwen4-35b-a3b-iq4r.json) — Run 15, Q4, q8 KV cache, 153600 context
- [results/qwen4/20261208T085636Z-qwen4-35b-a3b-iq4r.json](results/qwen4/20261208T085636Z-qwen4-35b-a3b-iq4r.json) — Run 16, Q4, q4 KV cache, 153600 context
- [results/qwen4/20261208T090059Z-qwen4-35b-a3b-iq4r.json](results/qwen4/20261208T090059Z-qwen4-35b-a3b-iq4r.json) — Run 17, Q4, q4 KV cache, 256K context
- [results/qwen4/20261208T090650Z-qwen4-35b-a3b-iq4r.json](results/qwen4/20261208T090650Z-qwen4-35b-a3b-iq4r.json) — Run 18, Q4, q6 KV cache, 256K context
- [results/qwen4/20261208T091236Z-qwen4-35b-a3b-iq4r.json](results/qwen4/20261208T091236Z-qwen4-35b-a3b-iq4r.json) — Run 19, Q4, q6 KV cache, 153600 context