import sys
import os
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from loader import load_record
from detectors import detect_r_peaks, DETECTORS
from evaluate import match_peaks
from visualize import plot_waveform_comparison


HARD_RECORDS = {
    "105": "Lots of baseline wander and muscle noise",
    "108": "Severe baseline wander, T-wave alternans",
    "207": "Ventricular flutter, paced beats",
    "203": "Ventricular ectopy, noise bursts",
    "208": "Ventricular tachycardia, ST changes",
}


def main():
    print("=== Hard Cases Analysis ===")
    print("These records are known to challenge R-peak detectors.\n")

    for rid, reason in HARD_RECORDS.items():
        print(f"Record {rid}: {reason}")
        try:
            record = load_record(rid)
        except Exception as e:
            print(f"  Could not load: {e}\n")
            continue

        sig = record["signal"]
        fs = record["fs"]
        ref = record["r_peaks"]

        for method in DETECTORS:
            detected = detect_r_peaks(sig, fs, method=method)
            metrics = match_peaks(detected, ref, fs=fs)
            print(f"  {method:15s}  Se={metrics['se']:.4f}  PPV={metrics['ppv']:.4f}  "
                  f"F1={metrics['f1']:.4f}  FP={metrics['fp']:3d}  FN={metrics['fn']:3d}")

        os.makedirs("docs", exist_ok=True)
        detections = {m: detect_r_peaks(sig, fs, method=m) for m in DETECTORS}
        save_path = os.path.join("docs", f"hard_case_{rid}.png")
        plot_waveform_comparison(record, detections, save_path=save_path, window_sec=5, offset_sec=30)
        print(f"  Plot saved to {save_path}\n")


if __name__ == "__main__":
    main()
