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

SLEEP_STAGE_IDS = {2, 3, 4, 5}  # Non-Wake scored sleep stages


def verify_scored_epoch_duration(
    raw, expected_duration: float = 30.0, atol: float = 0.05, label: str = "Pre-crop annotations"
) -> float:
    descriptions = np.asarray(raw.annotations.description)
    durations = np.asarray(raw.annotations.duration, dtype=float)

    mask = np.isin(descriptions, list(STAGE_MAP.keys()))
    scored_durations = durations[mask]

    assert scored_durations.size > 0, "No scored sleep stage annotations found."
    assert np.all(scored_durations > 0), (
        f"Found non-positive scored durations: {scored_durations[scored_durations <= 0]}"
    )

    nearest_multiple = (
        np.round(scored_durations / expected_duration) * expected_duration
    )
    diffs = np.abs(scored_durations - nearest_multiple)
    bad = scored_durations[diffs > atol]

    assert bad.size == 0, (
        f"Found scored annotations not aligned to {expected_duration} s epochs "
        f"(tol={atol} s): {np.unique(bad)}"
    )

    if np.any(diffs > 1e-6):
        rounded_offsets = np.unique(np.round(scored_durations[diffs > 1e-6], 3))
        print(
            f"Note: minor annotation rounding within {atol} s tolerance: {rounded_offsets}"
        )

    total_epochs = int(np.sum(np.round(scored_durations / expected_duration)))
    print(
        f"[{label}] Verified {len(scored_durations)} scored spans "
        f"({total_epochs} x {expected_duration:.1f} s epochs; "
        f"max span {np.max(nearest_multiple):.1f} s)"
    )
    return float(expected_duration)


def crop_around_sleep(raw, pad_minutes: float = 30.0, epoch_duration: float = 30.0):
    events, _ = mne.events_from_annotations(
        raw, event_id=STAGE_MAP, chunk_duration=epoch_duration, verbose=False
    )
    sleep_events = events[np.isin(events[:, 2], list(SLEEP_STAGE_IDS))]
    if sleep_events.size == 0:
        return raw

    sfreq = raw.info["sfreq"]
    pad_sec = pad_minutes * 60.0

    first_sleep_sec = sleep_events[0, 0] / sfreq
    last_sleep_end_sec = (sleep_events[-1, 0] / sfreq) + epoch_duration

    tmin_crop = max(0.0, first_sleep_sec - pad_sec)
    tmax_crop = min(raw.times[-1], last_sleep_end_sec + pad_sec)

    if tmax_crop > tmin_crop:
        raw.crop(tmin=tmin_crop, tmax=tmax_crop)
    return raw


def load_subject(
    subject_id: int,
    recording: int = 1,
    crop: bool = True,
    pad_minutes: float = 30.0,
    verify_epochs: bool = True,
):
    files = fetch_data(subjects=[subject_id], recording=[recording])[0]
    raw = mne.io.read_raw_edf(
        files[0], stim_channel="Event marker", preload=True, verbose=False
    )
    annotations = mne.read_annotations(files[1])
    raw.set_annotations(annotations, emit_warning=False)

    if verify_epochs:
        verify_scored_epoch_duration(
    raw, expected_duration=30.0, label="Pre-crop annotations"
    )


    if crop:
        crop_around_sleep(raw, pad_minutes=pad_minutes, epoch_duration=30.0)

    return raw


if __name__ == "__main__":
    for subj in [0, 1, 2]:
        raw = load_subject(subj, recording=1, crop=True, pad_minutes=30.0)
        sfreq = raw.info["sfreq"]
        nyquist = sfreq / 2.0
        duration_hours = (raw.n_times / sfreq) / 3600.0

        print(f"Subject {subj:02d} -> Sampling rate: {sfreq} Hz | Nyquist: {nyquist} Hz")
        print(f"Verified scored epoch length: 30.0 s | Cropped duration: {duration_hours:.2f} h")
        print(f"Channels: {raw.ch_names}\n")
