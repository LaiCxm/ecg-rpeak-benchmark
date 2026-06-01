import sys
import os
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from loader import load_record
from detectors import detect_r_peaks, DETECTORS
from evaluate import match_peaks
from visualize import plot_waveform_comparison


def main():
    record_id = "100"
    print(f"Loading record {record_id} from PhysioNet MIT-BIH...")

    record = load_record(record_id)
    sig = record["signal"]
    fs = record["fs"]
    ref = record["r_peaks"]

    print(f"  Duration: {record['duration_sec']:.1f}s, {record['n_samples']} samples, {fs}Hz")
    print(f"  Reference R-peaks: {len(ref)}")

    detections = {}
    for method in DETECTORS:
        detected = detect_r_peaks(sig, fs, method=method)
        metrics = match_peaks(detected, ref, fs=fs)
        detections[method] = detected

        print(f"\n  {method}:")
        print(f"    Detected:  {metrics['n_detected']}")
        print(f"    Se={metrics['se']:.4f}  PPV={metrics['ppv']:.4f}  F1={metrics['f1']:.4f}")
        print(f"    FP={metrics['fp']}  FN={metrics['fn']}")
        print(f"    Error: {metrics['error_mean_ms']:.2f} +/- {metrics['error_std_ms']:.2f} ms")

    os.makedirs("docs", exist_ok=True)
    save_path = os.path.join("docs", "single_record_comparison.png")
    plot_waveform_comparison(record, detections, save_path=save_path, window_sec=5, offset_sec=10)
    print(f"\nWaveform comparison saved to {save_path}")


if __name__ == "__main__":
    main()
