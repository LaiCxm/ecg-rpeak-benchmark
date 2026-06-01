import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from loader import load_records
from detectors import detect_r_peaks, DETECTORS
from evaluate import benchmark_record, summarize_results, format_result_table
from visualize import plot_error_histograms, plot_scatter_se_ppv, plot_timing_comparison


def main():
    print("=== Full MIT-BIH Benchmark ===\n")

    records = load_records()
    print(f"Loaded {len(records)} records\n")

    all_results = {}
    for i, rec in enumerate(records):
        rid = rec["record_id"]
        print(f"[{i+1}/{len(records)}] {rid} ({rec['duration_sec']:.0f}s, {len(rec['r_peaks'])} peaks)...", end=" ")
        results = benchmark_record(rec, detect_r_peaks)
        all_results[rid] = results
        f1s = [results[m]["f1"] for m in DETECTORS]
        print(f"F1: {', '.join(f'{f:.4f}' for f in f1s)}")

    print("\n=== Summary ===\n")
    summary = summarize_results(all_results)

    for method, s in summary.items():
        print(f"{method}:")
        print(f"  Se  = {s['se_mean']:.4f} +/- {s['se_std']:.4f}")
        print(f"  PPV = {s['ppv_mean']:.4f} +/- {s['ppv_std']:.4f}")
        print(f"  F1  = {s['f1_mean']:.4f} +/- {s['f1_std']:.4f}")
        print(f"  Time = {s['time_mean_ms']:.1f} ms/record (total {s['time_total_ms']:.0f} ms)")
        print()

    df = format_result_table(all_results)
    os.makedirs("docs", exist_ok=True)
    csv_path = os.path.join("docs", "benchmark_results.csv")
    df.to_csv(csv_path, index=False)
    print(f"Detailed results saved to {csv_path}")

    plot_error_histograms(all_results, save_path=os.path.join("docs", "error_histograms.png"))
    print("Error histograms saved to docs/error_histograms.png")

    plot_scatter_se_ppv(all_results, save_path=os.path.join("docs", "se_ppv_scatter.png"))
    print("Se vs PPV scatter saved to docs/se_ppv_scatter.png")

    plot_timing_comparison(summary, save_path=os.path.join("docs", "timing_comparison.png"))
    print("Timing comparison saved to docs/timing_comparison.png")


if __name__ == "__main__":
    main()
