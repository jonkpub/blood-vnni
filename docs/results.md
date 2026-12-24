# Verification record

## Stock compiler, patched source std

`bash tools/check fallback` passed on Linux x86-64 with Blood 0.0.20
(`#46d1449e`), two build threads, `-mavx2`, runtime poison and no cache.
The pinned patch applied to five files without offsets or fuzz.

| Program | Result | `vpmaddwd` sites | `vpdpbusd` sites |
|---|---|---:|---:|
| probe | 516 × 12 scalar lane checks passed | 3 | 0 |
| chain | 8 final sums passed | 2 | 0 |

An independent disassembly count used `llvm-objdump -d`. Adding one to
the expected wide sum in a disposable build triggered an assertion (exit
101). Substituting fallback disassembly for native disassembly was rejected
before timing.

## Isolated emitter experiment

In a separate reduced compiler test, the patched Blood LLVM emitter
produced mixed-dot units. Clang 23 compiled those units at `-O3
-march=x86-64-v3 -mavxvnni -mno-avx512f`. An independent caller checked
the resulting objects against scalar wrapping products:

| Width | Observed instruction bytes | Exact lanes |
|---|---|---:|
| XMM | `c4 e2 71 50 01` | 2,064 / 2,064 |
| YMM | `c4 e2 75 50 01` | 4,128 / 4,128 |

Both one-bit mismatch controls failed as intended. This earlier experiment
tested isolated functions, not a complete compiler build. Its external
harness is not included here.

## Full stage-one compiler and dependency chain

The clean and patched compilers built from the pinned source using four
threads. Build plus checks took 535 and 548 seconds respectively, with
7.55 and 8.02 GiB peak cgroup memory. Neither hit the 11 GiB throttle.
The patched compiler passed the 6,192-lane probe for generic, x86-64-v3,
explicitly disabled, explicitly enabled and host targets. Both published
programs passed under `bash tools/check native`. GNU objdump independently
confirmed VEX XMM and YMM in the native probe, VEX YMM in the chain,
and widening multiply-adds in both fallback programs.

Using the same patched compiler, compare `-mavx2` against `-mavxvnni`.
Pin the runner to one logical CPU with `taskset -c`, running nine batches
of `tools/compare.py` in separate directories with identical binaries
and disassemblies. [Raw pairs](chain.csv) include the initial screen.

| 108 alternating pairs | AVX2 | AVX-VNNI |
|---|---:|---:|
| Median process wall ms | 52.932 | 39.831 |
| Median process CPU ms | 52.538 | 39.475 |

Native won 108/108. Median paired saving: 12.965 ms; median per-pair
reduction: **24.72%**. The first batch was markedly faster in both arms
(22.88 / 17.28 ms); the cause is unknown. Compare within pairs. Independent
rescoring checked binary identity, alternating order and all wins.

`wait4` peaks in the CSV include launcher overhead and do not resolve
kernel memory. In six separate runs per arm, sampling post-exec Linux
`VmHWM` about every millisecond gave 1,692–1,704 KiB fallback and
1,684–1,832 KiB native. No memory saving established.

## Decision

Accept the measured improvement for this dependency chain only. No
full-model speedup or stage-two compiler parity established.
The probe uses only deterministic synthetic input. It has no
session state or cancellation API; application-level interruption and
privacy must be verified separately before adopting the optimization.
