# M3IRS Optimization Strategy (Plan → Apply)

| Version | Date | Status |
|---|---:|---|
| 1.0 | 2026-02-05 | Active |

This document defines an optimization strategy for M3IRS. It intentionally separates:
- **Phase A (Correctness-first)**: get a modular pipeline working end-to-end
- **Phase B (Optimize-by-evidence)**: profile bottlenecks and optimize without breaking interfaces

## 1. Performance Targets (Target, not measured)

- Interactive report generation should feel responsive for demo inputs.
- Large files (DICOM / ECG) should not cause repeated work across reruns.

## 2. Optimization Principles

1. **Measure before optimizing**
   - Add timing/logging around ingestion, each specialist, and synthesis.
2. **Avoid repeated I/O**
   - Cache parsed/normalized representations keyed by `(path, mtime, size)`.
3. **Lazy imports for heavy deps**
   - Keep optional deps (pydicom/Pillow/pandas/streamlit) imported only where needed.
4. **Parallelize independent work**
   - Run modality specialists concurrently (threads for I/O + Python-bound work; processes for heavy CPU if needed).
5. **Keep interfaces stable**
   - Specialists return `Finding[]`; orchestrator returns `MedicalReport`.

## 3. Concrete Tactics (what we will implement)

### 3.1 Caching

- Ingestion loaders should use an LRU cache or a small on-disk cache.
- Cache key: `(absolute_path, stat().st_mtime_ns, stat().st_size)`.

### 3.2 Concurrency

- Use a bounded `ThreadPoolExecutor` for running imaging + signals specialists in parallel.

### 3.3 Data handling

- Prefer vectorized operations (NumPy/Pandas) where it simplifies logic.
- Avoid converting between formats unnecessarily (keep pixels opaque until a model needs them).

## 4. “Done” Definition for Optimization Pass

- Caches are in place and tested (cache hit behavior).
- Pipeline still produces identical structured outputs for the same input.

