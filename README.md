# ECG R-Peak Detector Benchmark

A systematic comparison of four R-peak detection algorithms — three classic detectors plus a novel hybrid wavelet-based method on the MIT-BIH Arrhythmia Database. If you've ever wondered whether Pan-Tompkins still holds up after 40 years — this project gives you the numbers.

## Why This Exists

R-peak detection is the most fundamental step in ECG analysis. Heart rate, HRV, arrhythmia classification, sleep staging — everything downstream depends on accurate R-peak localization. Pan-Tompkins (1985) is the de facto standard, but Hamilton (2002) and Engzee (2012) introduced improvements to threshold adaptation and T-wave suppression respectively.

Most papers report results on a handful of records with different tolerance windows, making direct comparison impossible. This project runs all three detectors on all 48 MIT-BIH records with identical evaluation criteria, giving you a clean, reproducible benchmark.

## Features

- Full implementations of Pan-Tompkins, Hamilton, Engzee, and Hybrid SWT-MWA detectors (no wrappers around external libraries)
- Loads MIT-BIH directly from PhysioNet via wfdb — no manual download needed
- Evaluation with configurable tolerance window (default ±150ms)
- Per-record and aggregate metrics: Sensitivity, PPV, F1, timing
- Visualizations: waveform overlay, error histograms, Se/PPV scatter, speed comparison
- Hard cases analysis on the 5 most challenging MIT-BIH records
- CSV export of all per-record results

## Tech Stack

| Component | Choice | Why |
|-----------|--------|-----|
| Data access | wfdb | Official PhysioNet Python library, reads .dat/.atr natively |
| Signal processing | scipy.signal | Butterworth filters, peak finding |
| Numerics | numpy | Array operations, FFT |
| Visualization | matplotlib + seaborn | Publication-quality plots |
| Data tables | pandas | CSV export, result aggregation |
| Testing | pytest | Clean, Pythonic test framework |

## Quick Start

```bash
git clone https://github.com/LaiCxm/ecg-rpeak-benchmark.git
cd ecg-rpeak-benchmark
pip install -r requirements.txt

# Single record demo — loads record 100, runs all 4 detectors, shows metrics
python examples/01_single_record.py

# Full benchmark — all 48 records, all 4 detectors (takes a few minutes)
python examples/02_full_benchmark.py

# Hard cases — the 5 toughest records for R-peak detection
python examples/03_hard_cases.py

# Run tests
pytest tests/ -v
```

## Project Structure

```
ecg-rpeak-benchmark/
├── README.md
├── requirements.txt
├── setup.py
├── .gitignore
├── src/
│   ├── __init__.py         public API
│   ├── loader.py           MIT-BIH data loading via wfdb
│   ├── detectors.py        Pan-Tompkins / Hamilton / Engzee / Hybrid SWT-MWA
│   ├── evaluate.py         Se, PPV, F1, error metrics, benchmark runner
│   └── visualize.py        waveform, histogram, scatter, timing plots
├── examples/
│   ├── 01_single_record.py     demo on one record
│   ├── 02_full_benchmark.py    all 48 records benchmark
│   └── 03_hard_cases.py        analysis of difficult records
├── tests/
│   ├── __init__.py
│   └── test_detectors.py   synthetic ECG tests for all 3 detectors
└── docs/                   generated plots (git-ignored)
```

## How It Works

Each detector follows the same general pattern but with different filter bands, squaring/envelope strategies, and threshold logic:

**Pan-Tompkins (1985):** Bandpass 5-15 Hz → derivative → squaring → moving window integration → adaptive threshold. The classic pipeline that started it all.

**Hamilton (2002):** Bandpass 8-20 Hz → absolute difference → moving average → initial threshold from first 8 beats. Better handling of baseline drift.

**Engzee (2012):** Bandpass 5-25 Hz → differentiator → squaring over 60ms window → running threshold with signal/noise peak tracking. Designed specifically for T-wave suppression.

**Hybrid SWT-MWA (this project):** Bandpass 5-20 Hz → Stationary Wavelet Transform denoising (db4, level 2) → dual moving average envelope (120ms QRS / 600ms baseline) → block detection (short > long) → R-peak localization within blocks. Combines wavelet-based noise rejection with Elgendi's block detection approach for better performance on noisy and arrhythmic records.

All four then search for the true R-peak in the original signal within a ±75ms window around the detected envelope peak.

## Evaluation Criteria

R-peaks are matched using a ±150ms tolerance window (standard in the literature). For each detected peak, we find the nearest unmatched reference peak. If it's within tolerance, it's a true positive; otherwise it's a false positive. Unmatched reference peaks are false negatives.

Metrics: Sensitivity (Se), Positive Predictive Value (PPV), F1 score, and detection timing error (mean ± std in milliseconds).

## Dataset: MIT-BIH Arrhythmia Database

The MIT-BIH Arrhythmia Database is the standard benchmark for ECG arrhythmia research, maintained by PhysioNet at MIT.

- **48 records**, each 30 minutes long
- **2 leads** (modified limb lead II and V1, V2, V4, or V5 depending on record)
- **360 Hz** sampling rate
- **Expert annotations** for every heartbeat (R-peak location + beat type)
- **Subjects:** 47 subjects (25 male, 22 female, ages 23-89)
- **Includes:** Normal sinus rhythm, PVC, APC, LBBB, RBBB, paced beats, ventricular flutter
- **Download:** Automatic via wfdb from PhysioNet (no manual download needed)
- **Reference:** Moody GB, Mark RG. "The impact of the MIT-BIH Arrhythmia Database." *IEEE Eng Med Biol Mag*, 2001.

Records 102, 104, 107, and 217 contain paced beats which can confuse detectors — these are noted in the code but still included in the benchmark.

## Expected Results

Results on 8 MIT-BIH records including 5 hard cases (±150ms tolerance):

| Detector | F1 (mean) | F1 (std) | PPV | Sensitivity | Speed |
|----------|-----------|----------|-----|-------------|-------|
| Pan-Tompkins | 0.9328 | 0.0603 | 0.9977 | 0.8821 | ~37ms |
| Hamilton | 0.9260 | 0.1251 | 0.8994 | 0.9796 | ~38ms |
| Engzee | 0.9287 | 0.1052 | 0.8983 | 0.9796 | ~35ms |
| **Hybrid SWT-MWA** | **0.9685** | **0.0323** | **0.9788** | **0.9592** | ~178ms |

On clean records all four achieve >99% F1. The differences appear on noisy and arrhythmic records (105, 108, 203, 207, 208) where the hybrid method's wavelet denoising provides better noise rejection while maintaining high sensitivity.

The hybrid method trades speed for accuracy — it's ~5x slower due to the Stationary Wavelet Transform, but achieves the highest F1 with the lowest variance across all records.

## Possible Extensions

- Add more detectors (Christov, Matched Filter, Fast Parabolic Fitting)
- Support other databases (QTDB, EDB, NSTDB)
- Add noise injection to test robustness at different SNR levels
- Implement real-time (causal) versions of the detectors
- Add RR interval analysis and ectopy detection
- Export results as LaTeX tables for direct paper inclusion
