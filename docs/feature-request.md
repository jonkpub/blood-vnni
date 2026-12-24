# Select VEX VPDPBUSD for 128/256-bit usdot on AVX-VNNI targets

**Problem**

On x86-64 CPUs with AVX-VNNI but no AVX-512, mixed-sign byte products
can use VEX `vpdpbusd`. In [v0.0.22](https://github.com/anomalyco/blood/blob/v0.0.22/compiler/llvm/simd/lane_ops.blood),
the explicit LLVM dot-product branch checks AVX-512 VNNI. The
public API exposes `usdot` in [v0.0.21](https://github.com/anomalyco/blood/blob/v0.0.21/std/simd.blood)
and [v0.0.22](https://github.com/anomalyco/blood/blob/v0.0.22/std/simd.blood),
unlike v0.0.20. This is a target-selection request.

**Proposed behavior**

Honor AVX-VNNI independently of AVX-512 for `u8x16.usdot` and
`u8x32.usdot`. With `-mavxvnni -mno-avx512f`, expect VEX XMM/YMM
`vpdpbusd`, never saturating `vpdpbusds`. Preserve wrapping sums,
feature-disable overrides, existing AVX-512 support and the fallback.
Do not enable 512-bit instructions through AVX-VNNI.

[Reproducer, scalar checks and experimental backport](https://github.com/jonkpub/blood-vnni)
target v0.0.20. The backport is illustrative, not a patch for current dev.

**Alternatives**

Widening products are correct but require more instructions. Relying on
LLVM pattern matching makes selection less predictable. An external kernel
adds a separate build and ABI boundary.
