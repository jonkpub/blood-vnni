# blood-vnni

An independent experiment in selecting **AVX-VNNI without AVX-512** for
Blood's unsigned-byte × signed-byte dot product. Target: Linux x86-64.

For lane `k`, add the four products starting at byte `4*k` to the incoming
`i32`, wrapping modulo 2³². Saturating intermediate sums change the answer.
The [patch](patches/blood-0.0.20.patch) selects VEX `vpdpbusd` for 16 and
32 bytes at compile time. It preserves the widening fallback and leaves
64-byte vectors to the existing paths. No runtime dispatch.

**Experimental.** [Evidence and limits](docs/results.md) ·
[Upstream feature request draft](docs/feature-request.md) · [MIT](LICENSE)

The patched compiler passed the native and fallback probes. On one
dependency-chain microbenchmark, AVX-VNNI reduced wall time by a median
24.72% across [108 matched pairs](docs/chain.csv).

## Reproduce

Use a trusted Blood 0.0.20 executable, Bash, GNU patch, Clang/LLVM 23
(including `llvm-objdump`) and an AVX2 Linux host. Run from the repo root.
The script checks the archive digest and works in a fresh `out/` directory.

```sh
export BLOOD=/absolute/path/to/blood
export SOURCE="$PWD/out/blood.tar.gz"
mkdir -p out
curl -fL https://codeload.github.com/anomalyco/blood/tar.gz/aca318dd3399d2e5fd63f1c4ac201eb34419c615 -o "$SOURCE"
bash tools/check fallback
```

This uses the stock compiler with the patched source standard library.
On an **AVX-VNNI** host, build the patched compiler and run both paths:

```sh
BLOOD_THREADS=4 BLOOD_JOBS=4 bash tools/check bootstrap
# Or reuse a compiler built with this exact patch:
PATCHED=/absolute/path/to/stage1 bash tools/check native
```

`tools/check` checks disassembly before executing the native binaries.
The [probe](examples/probe/src/main.blood) checks both widths against a
scalar oracle. The [benchmark](benchmarks/src/main.blood) checks eight
final sums after 2²⁴ dependent updates. Pass the printed artifact directory
to `python3 tools/compare.py out/native.XXXXXXXX` once per build. It writes
`pairs.csv` for 12 alternating process pairs after one warmup per arm.
Wall time includes launch and vector preparation. CPU and peak RSS come
from Linux `wait4`. This measures a dependency chain, not model throughput.

## Which releases need the patch?

The patch targets **v0.0.20 only**. The public API and the machine
instructions selected by the compiler are separate questions.

| Upstream release | Public mixed-sign `usdot` |
|---|---|
| [v0.0.20](https://github.com/anomalyco/blood/blob/v0.0.20/std/simd.blood) | Absent. Only same-sign `sdot` and `udot`; this patch adds 16 and 32 bytes. |
| [v0.0.21](https://github.com/anomalyco/blood/blob/v0.0.21/std/simd.blood) | 16, 32 and 64 bytes |
| [v0.0.22](https://github.com/anomalyco/blood/blob/v0.0.22/std/simd.blood) | 16, 32 and 64 bytes |

The [v0.0.22 LLVM emitter](https://github.com/anomalyco/blood/blob/v0.0.22/compiler/llvm/simd/lane_ops.blood)
still gates its explicit `vpdpbusd` path on AVX-512 VNNI. That is a source
observation, not a benchmark of v0.0.22. Don't apply the v0.0.20 backport
to either newer release.
