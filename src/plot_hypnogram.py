import matplotlib.pyplot as plt
import mne
import numpy as np
from src.load_data import STAGE_MAP

STAGE_LABELS = {
    1: "W",
    2: "N1",
    3: "N2",
    4: "N3",
    5: "R",
}


def save_hypnogram(raw, subject_id, output_path):
    sfreq = raw.info["sfreq"]
    events, _ = mne.events_from_annotations(
        raw, event_id=STAGE_MAP, chunk_duration=30.0, verbose=False
    )
    order = np.argsort(events[:, 0])
    events = events[order]

    time_hours = events[:, 0] / sfreq / 3600.0
    stages = events[:, 2]

    plt.figure(figsize=(10, 3.5))
    plt.step(time_hours, stages, where="post")
    plt.yticks(list(STAGE_LABELS.keys()), list(STAGE_LABELS.values()))
    plt.xlabel("Time (hours)")
    plt.ylabel("Sleep Stage")
    plt.title(f"Hypnogram - Subject {subject_id:02d} (30-min cropped)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()
