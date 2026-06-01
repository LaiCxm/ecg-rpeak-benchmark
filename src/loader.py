import wfdb
import numpy as np

RECORDS_48 = [
    "100", "101", "102", "103", "104", "105", "106", "107",
    "108", "109", "111", "112", "113", "114", "115", "116",
    "117", "118", "119", "121", "122", "123", "124", "200",
    "201", "202", "203", "205", "207", "208", "209", "210",
    "212", "213", "214", "215", "217", "219", "220", "221",
    "222", "223", "228", "230", "231", "232", "233", "234",
]

RECORDS_WITH_ANNOTATION_ISSUES = {"102", "104", "107", "217"}


def load_record(record_id, data_dir=None, channel=0):
    pn_dir = "mitdb"
    if data_dir and os.path.isdir(os.path.join(data_dir, "mitdb")):
        pn_dir = os.path.join(data_dir, "mitdb")
    elif data_dir and os.path.isfile(os.path.join(data_dir, record_id + ".dat")):
        pn_dir = data_dir

    rec = wfdb.rdrecord(record_id, pn_dir=pn_dir)
    sig = rec.p_signal[:, channel]
    fs = rec.fs

    ann = wfdb.rdann(record_id, "atr", pn_dir=pn_dir)
    r_peaks = ann.sample

    return {
        "signal": sig,
        "fs": fs,
        "r_peaks": r_peaks,
        "record_id": record_id,
        "n_samples": len(sig),
        "duration_sec": len(sig) / fs,
    }


def load_records(record_ids=None, data_dir=None, channel=0):
    if record_ids is None:
        record_ids = RECORDS_48

    records = []
    for rid in record_ids:
        try:
            rec = load_record(rid, data_dir=data_dir, channel=channel)
            records.append(rec)
        except Exception as e:
            print(f"  Failed to load {rid}: {e}")
    return records
