import numpy as np


def match_peaks(detected, reference, tolerance_ms=150, fs=360):
    tol_samples = int(tolerance_ms * fs / 1000)

    tp = 0
    fp = 0
    fn = 0
    errors = []

    matched_ref = set()

    for d in detected:
        diffs = np.abs(reference - d)
        if len(diffs) == 0:
            fp += 1
            continue
        min_idx = np.argmin(diffs)
        if diffs[min_idx] <= tol_samples and min_idx not in matched_ref:
            tp += 1
            matched_ref.add(min_idx)
            errors.append((d - reference[min_idx]) / fs * 1000)
        else:
            fp += 1

    fn = len(reference) - len(matched_ref)

    se = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    ppv = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    f1 = 2 * se * ppv / (se + ppv) if (se + ppv) > 0 else 0.0

    errors = np.array(errors)
    error_mean = np.mean(errors) if len(errors) > 0 else 0.0
    error_std = np.std(errors) if len(errors) > 0 else 0.0

    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "se": se,
        "ppv": ppv,
        "f1": f1,
        "error_mean_ms": error_mean,
        "error_std_ms": error_std,
        "n_detected": len(detected),
        "n_reference": len(reference),
        "errors": errors,
    }


def benchmark_record(record, detectors_fn, methods=None):
    if methods is None:
        methods = ["pan_tompkins", "hamilton", "engzee", "hybrid_swt_mwa"]

    sig = record["signal"]
    fs = record["fs"]
    ref = record["r_peaks"]
    rid = record["record_id"]

    import time
    results = {}
    for method in methods:
        t0 = time.time()
        detected = detectors_fn(sig, fs, method=method)
        elapsed = time.time() - t0

        metrics = match_peaks(detected, ref, fs=fs)
        metrics["time_sec"] = elapsed
        metrics["record_id"] = rid
        metrics["method"] = method
        results[method] = metrics

    return results


def format_result_table(all_results):
    import pandas as pd

    rows = []
    for rid, methods in all_results.items():
        for method, m in methods.items():
            rows.append({
                "record": rid,
                "method": method,
                "se": f"{m['se']:.4f}",
                "ppv": f"{m['ppv']:.4f}",
                "f1": f"{m['f1']:.4f}",
                "fp": m["fp"],
                "fn": m["fn"],
                "err_mean_ms": f"{m['error_mean_ms']:.2f}",
                "err_std_ms": f"{m['error_std_ms']:.2f}",
                "time_ms": f"{m['time_sec']*1000:.1f}",
            })
    return pd.DataFrame(rows)


def summarize_results(all_results, methods=None):
    if methods is None:
        methods = ["pan_tompkins", "hamilton", "engzee", "hybrid_swt_mwa"]

    summary = {}
    for method in methods:
        ses = []
        ppvs = []
        f1s = []
        times = []
        for rid in all_results:
            if method in all_results[rid]:
                m = all_results[rid][method]
                ses.append(m["se"])
                ppvs.append(m["ppv"])
                f1s.append(m["f1"])
                times.append(m["time_sec"])

        summary[method] = {
            "se_mean": np.mean(ses),
            "se_std": np.std(ses),
            "ppv_mean": np.mean(ppvs),
            "ppv_std": np.std(ppvs),
            "f1_mean": np.mean(f1s),
            "f1_std": np.std(f1s),
            "time_mean_ms": np.mean(times) * 1000,
            "time_total_ms": np.sum(times) * 1000,
        }
    return summary
