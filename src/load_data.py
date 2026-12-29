import mne
import numpy as np
from mne.datasets.sleep_physionet.age import fetch_data

STAGE_MAP = {
    "Sleep stage W": 1,
    "Sleep stage 1": 2,
    "Sleep stage 2": 3,
    "Sleep stage 3": 4,
    "Sleep stage 4": 4,  # Combines R&K stages 3 & 4 into modern N3
    "Sleep stage R": 5,
}


def load_subject(subject_id: int, recording: int = 1):
    files = fetch_data(subjects=[subject_id], recording=[recording])[0]
    raw = mne.io.read_raw_edf(
        files[0], stim_channel="Event marker", preload=True, verbose=False
    )
    annotations = mne.read_annotations(files[1])
    raw.set_annotations(annotations, emit_warning=False)
    return raw


def verify_scored_epoch_duration(raw, expected_duration: float = 30.0) -> float:
    descriptions = np.asarray(raw.annotations.description)
    durations = np.asarray(raw.annotations.duration, dtype=float)

    mask = np.isin(descriptions, list(STAGE_MAP.keys()))
    scored_durations = durations[mask]

    assert scored_durations.size > 0, "No scored sleep stage annotations found."
    assert np.allclose(scored_durations, expected_duration, atol=1e-6), (
        f"Expected all scored epochs to be {expected_duration} s, "
        f"got unique durations: {np.unique(scored_durations)}"
    )
    return float(expected_duration)


if __name__ == "__main__":
    for subj in [0, 1, 2]:
        raw = load_subject(subj, recording=1)
        sfreq = raw.info["sfreq"]
        nyquist = sfreq / 2.0
        epoch_len = verify_scored_epoch_duration(raw, expected_duration=30.0)

        print(f"Subject {subj:02d} -> Sampling rate: {sfreq} Hz | Nyquist: {nyquist} Hz")
        print(f"Verified scored epoch length: {epoch_len} s")
        print(f"Channels: {raw.ch_names}\n")
