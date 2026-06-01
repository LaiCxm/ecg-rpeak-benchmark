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



def _swt_denoise(sig, level=2, wavelet="db4"):
    import pywt
    coeffs = pywt.swt(sig, wavelet, level=level)
    coeffs[0] = (np.zeros_like(coeffs[0][0]), coeffs[0][1])
    for i in range(1, level):
        thresh = np.std(coeffs[i][0]) * 0.5
        coeffs[i] = (pywt.threshold(coeffs[i][0], thresh, mode="soft"), coeffs[i][1])
    return pywt.iswt(coeffs, wavelet)


def _moving_average(sig, win_len):
    kernel = np.ones(win_len) / win_len
    return np.convolve(sig, kernel, mode="same")


def hybrid_swt_mwa(sig, fs):
    import pywt

    nyq = fs / 2.0
    b, a = butter(2, [5 / nyq, 20 / nyq], btype="band")
    filtered = filtfilt(b, a, sig)

    try:
        coeffs = pywt.swt(filtered, "db4", level=2)
        cA2, cD2 = coeffs[1]
        cA1, cD1 = coeffs[0]
        thresh_d2 = np.std(cD2) * 0.8
        thresh_d1 = np.std(cD1) * 0.4
        cD2 = pywt.threshold(cD2, thresh_d2, mode="soft")
        cD1 = pywt.threshold(cD1, thresh_d1, mode="soft")
        denoised = pywt.iswt([(cA1, cD1), (cA2, cD2)], "db4")
    except Exception:
        denoised = filtered

    abs_sig = np.abs(denoised)

    win_short = int(0.12 * fs)
    win_long = int(0.6 * fs)
    mwa_short = _moving_average(abs_sig, win_short)
    mwa_long = _moving_average(abs_sig, win_long)

    ratio = mwa_short / (mwa_long + 1e-10)
    block_mask = (ratio > 1.2) & (mwa_short > np.mean(mwa_short) * 0.3)

    refractory = int(0.2 * fs)
    min_block_len = int(0.06 * fs)
    search_win = int(0.075 * fs)
    r_peaks = []

    in_block = False
    block_start = 0

    for i in range(len(block_mask)):
        if block_mask[i] and not in_block:
            in_block = True
            block_start = i
        elif not block_mask[i] and in_block:
            in_block = False
            block_end = i - 1

            if block_end - block_start < min_block_len:
                continue

            center = (block_start + block_end) // 2
            lo = max(0, center - search_win)
            hi = min(len(sig), center + search_win + 1)
            peak_idx = lo + np.argmax(sig[lo:hi])

            if r_peaks and (peak_idx - r_peaks[-1]) < refractory:
                if sig[peak_idx] > sig[r_peaks[-1]]:
                    r_peaks[-1] = peak_idx
            else:
                r_peaks.append(peak_idx)

    if in_block:
        block_end = len(block_mask) - 1
        if block_end - block_start >= min_block_len:
            center = (block_start + block_end) // 2
            lo = max(0, center - search_win)
            hi = min(len(sig), center + search_win + 1)
            peak_idx = lo + np.argmax(sig[lo:hi])
            if not r_peaks or (peak_idx - r_peaks[-1]) >= refractory:
                r_peaks.append(peak_idx)

    return np.array(r_peaks)



def detect_r_peaks(sig, fs, method="pan_tompkins"):
    detectors = {
        "pan_tompkins": pan_tompkins,
        "hamilton": hamilton,
        "engzee": engzee,
        "hybrid_swt_mwa": hybrid_swt_mwa,
    }
    fn = detectors.get(method)
    if fn is None:
        raise ValueError(f"Unknown method: {method}. Choose from {list(detectors.keys())}")
    return fn(sig, fs)


DETECTORS = ["pan_tompkins", "hamilton", "engzee", "hybrid_swt_mwa"]
