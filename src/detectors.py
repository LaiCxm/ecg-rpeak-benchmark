import numpy as np
from scipy.signal import butter, filtfilt, find_peaks


def pan_tompkins(sig, fs):
    nyq = fs / 2.0
    b_low, a_low = butter(1, [5 / nyq, 15 / nyq], btype="band")
    filtered = filtfilt(b_low, a_low, sig)

    diff = np.diff(filtered)
    squared = diff ** 2

    win_len = int(0.15 * fs)
    kernel = np.ones(win_len) / win_len
    integrated = np.convolve(squared, kernel, mode="same")

    refractory = int(0.2 * fs)
    height_thresh = np.mean(integrated) + 0.5 * np.std(integrated)
    peaks, _ = find_peaks(integrated, distance=refractory, height=height_thresh)

    r_peaks = []
    search_win = int(0.075 * fs)
    for p in peaks:
        lo = max(0, p - search_win)
        hi = min(len(sig), p + search_win)
        r_peaks.append(lo + np.argmax(sig[lo:hi]))

    return np.array(r_peaks)


def hamilton(sig, fs):
    nyq = fs / 2.0
    b, a = butter(1, [8 / nyq, 20 / nyq], btype="band")
    filtered = filtfilt(b, a, sig)

    diff = np.abs(np.diff(filtered))

    win_len = int(0.08 * fs)
    kernel = np.ones(win_len) / win_len
    integrated = np.convolve(diff, kernel, mode="same")

    refractory = int(0.2 * fs)
    peaks, _ = find_peaks(integrated, distance=refractory)

    if len(peaks) == 0:
        return np.array([], dtype=int)

    spk = np.mean(integrated[peaks[:8]]) if len(peaks) >= 8 else np.mean(integrated[peaks])
    threshold = 0.375 * spk

    r_peaks = []
    search_win = int(0.075 * fs)
    for p in peaks:
        if integrated[p] < threshold:
            continue
        lo = max(0, p - search_win)
        hi = min(len(sig), p + search_win)
        r_peaks.append(lo + np.argmax(sig[lo:hi]))

    return np.array(r_peaks)


def engzee(sig, fs):
    nyq = fs / 2.0
    b, a = butter(1, [5 / nyq, 25 / nyq], btype="band")
    filtered = filtfilt(b, a, sig)

    diff = np.zeros(len(filtered))
    diff[1:] = filtered[1:] - filtered[:-1]

    win_len = int(0.06 * fs)
    diff_sq = diff ** 2
    kernel = np.ones(win_len) / win_len
    squaring = np.convolve(diff_sq, kernel, mode="same")
    squaring[:win_len] = 0

    refractory = int(0.2 * fs)
    peaks, _ = find_peaks(squaring, distance=refractory,
                          height=np.std(squaring) * 0.1)

    r_peaks = []
    search_win = int(0.075 * fs)
    for p in peaks:
        lo = max(0, p - search_win)
        hi = min(len(sig), p + search_win)
        r_peaks.append(lo + np.argmax(sig[lo:hi]))

    return np.array(r_peaks)


def detect_r_peaks(sig, fs, method="pan_tompkins"):
    detectors = {
        "pan_tompkins": pan_tompkins,
        "hamilton": hamilton,
        "engzee": engzee,
    }
    fn = detectors.get(method)
    if fn is None:
        raise ValueError(f"Unknown method: {method}. Choose from {list(detectors.keys())}")
    return fn(sig, fs)


DETECTORS = ["pan_tompkins", "hamilton", "engzee"]
