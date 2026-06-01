import numpy as np


def plot_waveform_comparison(record, detections, save_path=None, window_sec=5, offset_sec=0):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sig = record["signal"]
    fs = record["fs"]
    ref = record["r_peaks"]

    start = int(offset_sec * fs)
    end = int((offset_sec + window_sec) * fs)
    end = min(end, len(sig))

    t = np.arange(start, end) / fs
    seg = sig[start:end]

    colors = {"pan_tompkins": "#e74c3c", "hamilton": "#2ecc71", "engzee": "#3498db"}

    fig, axes = plt.subplots(len(detections) + 1, 1, figsize=(14, 3 * (len(detections) + 1)), sharex=True)

    ax = axes[0]
    ax.plot(t, seg, "k-", linewidth=0.5)
    ref_in = ref[(ref >= start) & (ref < end)]
    for r in ref_in:
        ax.axvline(r / fs, color="gray", alpha=0.5, linestyle="--", linewidth=0.8)
    ax.set_ylabel("ECG (mV)")
    ax.set_title(f"Record {record['record_id']} — Ground Truth")
    ax.set_xlim(t[0], t[-1])

    for i, (method, detected) in enumerate(detections.items()):
        ax = axes[i + 1]
        ax.plot(t, seg, "k-", linewidth=0.5)
        det_in = detected[(detected >= start) & (detected < end)]
        ref_in = ref[(ref >= start) & (ref < end)]
        for r in ref_in:
            ax.axvline(r / fs, color="gray", alpha=0.3, linestyle="--", linewidth=0.8)
        for d in det_in:
            ax.axvline(d / fs, color=colors.get(method, "red"), alpha=0.7, linewidth=0.8)
        ax.set_ylabel("ECG (mV)")
        ax.set_title(f"{method} ({len(det_in)} detections)")

    axes[-1].set_xlabel("Time (s)")
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
    else:
        plt.show()


def plot_error_histograms(all_results, methods=None, save_path=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if methods is None:
        methods = ["pan_tompkins", "hamilton", "engzee"]

    all_errors = {m: [] for m in methods}
    for rid in all_results:
        for method in methods:
            if method in all_results[rid]:
                all_errors[method].extend(all_results[rid][method]["errors"])

    colors = {"pan_tompkins": "#e74c3c", "hamilton": "#2ecc71", "engzee": "#3498db"}

    fig, axes = plt.subplots(1, len(methods), figsize=(5 * len(methods), 4), sharey=True)
    for i, method in enumerate(methods):
        errs = np.array(all_errors[method])
        if len(errs) > 0:
            axes[i].hist(errs, bins=50, color=colors.get(method, "blue"), alpha=0.7, edgecolor="white")
            axes[i].axvline(np.mean(errs), color="red", linestyle="--", label=f"mean={np.mean(errs):.2f}ms")
            axes[i].axvline(0, color="black", linestyle="-", linewidth=0.5)
            axes[i].legend(fontsize=8)
        axes[i].set_title(method)
        axes[i].set_xlabel("Error (ms)")

    axes[0].set_ylabel("Count")
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
    else:
        plt.show()


def plot_scatter_se_ppv(all_results, methods=None, save_path=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if methods is None:
        methods = ["pan_tompkins", "hamilton", "engzee"]

    colors = {"pan_tompkins": "#e74c3c", "hamilton": "#2ecc71", "engzee": "#3498db"}

    fig, ax = plt.subplots(figsize=(7, 6))
    for method in methods:
        ses = []
        ppvs = []
        for rid in all_results:
            if method in all_results[rid]:
                m = all_results[rid][method]
                ses.append(m["se"])
                ppvs.append(m["ppv"])
        ax.scatter(ses, ppvs, c=colors.get(method, "blue"), label=method, alpha=0.6, s=30)

    ax.set_xlabel("Sensitivity")
    ax.set_ylabel("Positive Predictive Value")
    ax.set_title("Se vs PPV per Record")
    ax.legend()
    ax.set_xlim(0.9, 1.005)
    ax.set_ylim(0.9, 1.005)
    ax.plot([0.9, 1.0], [0.9, 1.0], "k--", alpha=0.2)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
    else:
        plt.show()


def plot_timing_comparison(summary, save_path=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    methods = list(summary.keys())
    times = [summary[m]["time_mean_ms"] for m in methods]
    colors = {"pan_tompkins": "#e74c3c", "hamilton": "#2ecc71", "engzee": "#3498db"}
    bar_colors = [colors.get(m, "gray") for m in methods]

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(methods, times, color=bar_colors, edgecolor="white", linewidth=1.5)
    ax.set_ylabel("Mean time per record (ms)")
    ax.set_title("Detection Speed Comparison")
    for i, t in enumerate(times):
        ax.text(i, t + max(times) * 0.02, f"{t:.1f}ms", ha="center", fontsize=9)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
    else:
        plt.show()
