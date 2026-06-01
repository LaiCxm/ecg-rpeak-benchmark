import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from detectors import pan_tompkins, hamilton, engzee, detect_r_peaks
from evaluate import match_peaks


def _make_clean_ecg(duration_sec=10, fs=360, heart_rate=72):
    t = np.arange(int(duration_sec * fs)) / fs
    rr_interval = 60.0 / heart_rate

    ecg = np.zeros_like(t)
    beat_times = np.arange(0, duration_sec, rr_interval)

    for bt in beat_times:
        idx = int(bt * fs)
        if idx + 20 >= len(ecg):
            continue
        ecg[idx] = 0.0
        ecg[idx + 2] = 0.15
        ecg[idx + 5] = 1.0
        ecg[idx + 8] = -0.2
        ecg[idx + 12] = 0.1
        ecg[idx + 16] = 0.05

    r_peaks_ref = np.array([int(bt * fs) + 5 for bt in beat_times if int(bt * fs) + 20 < len(ecg)])
    noise = np.random.default_rng(42).standard_normal(len(t)) * 0.02
    ecg = ecg + noise

    return ecg, r_peaks_ref, fs


def test_pan_tompkins_finds_r_peaks():
    sig, ref, fs = _make_clean_ecg()
    detected = pan_tompkins(sig, fs)
    assert len(detected) > 0
    metrics = match_peaks(detected, ref, fs=fs)
    assert metrics["se"] > 0.8


def test_hamilton_finds_r_peaks():
    sig, ref, fs = _make_clean_ecg()
    detected = hamilton(sig, fs)
    assert len(detected) > 0
    metrics = match_peaks(detected, ref, fs=fs)
    assert metrics["se"] > 0.8


def test_engzee_finds_r_peaks():
    sig, ref, fs = _make_clean_ecg()
    detected = engzee(sig, fs)
    assert len(detected) > 0
    metrics = match_peaks(detected, ref, fs=fs)
    assert metrics["se"] > 0.5


def test_detect_r_peaks_method_dispatch():
    sig, ref, fs = _make_clean_ecg()
    for method in ["pan_tompkins", "hamilton", "engzee"]:
        detected = detect_r_peaks(sig, fs, method=method)
        assert isinstance(detected, np.ndarray)


def test_match_peaks_perfect():
    ref = np.array([100, 200, 300, 400])
    detected = np.array([101, 199, 302, 398])
    m = match_peaks(detected, ref, tolerance_ms=150, fs=360)
    assert m["tp"] == 4
    assert m["fp"] == 0
    assert m["fn"] == 0
    assert m["se"] == 1.0
    assert m["ppv"] == 1.0


def test_match_peaks_with_fp():
    ref = np.array([100, 200, 300])
    detected = np.array([100, 150, 200, 300])
    m = match_peaks(detected, ref, tolerance_ms=150, fs=360)
    assert m["fp"] >= 1


def test_match_peaks_with_fn():
    ref = np.array([100, 200, 300])
    detected = np.array([100, 300])
    m = match_peaks(detected, ref, tolerance_ms=150, fs=360)
    assert m["fn"] >= 1
