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

## Decision

No speedup claimed. Full native benchmark comparisons and resource results
are pending. The probe uses only deterministic synthetic input. It has no
session state or cancellation API; application-level interruption and
privacy must be verified separately before adopting the optimization.
