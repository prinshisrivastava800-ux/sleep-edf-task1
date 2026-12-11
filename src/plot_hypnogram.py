import mne
import numpy as np
import matplotlib.pyplot as plt
from src.load_data import STAGE_MAP

def save_hypnogram(raw, subject_id, output_path):
    events, _ = mne.events_from_annotations(
        raw, event_id=STAGE_MAP, chunk_duration=30.0, verbose=False
    )
    stages = events[np.isin(events[:, 2], [1, 2, 3, 4, 5]), 2]
    hours = np.arange(len(stages)) * 30.0 / 3600.0

    plt.figure(figsize=(10, 4))
    plt.step(hours, stages, where="post", color="royalblue", linewidth=1.2)
    plt.yticks([1, 2, 3, 4, 5], ["Wake", "N1", "N2", "N3", "REM"])
    plt.gca().invert_yaxis()
    plt.xlabel("Time (Hours)")
    plt.ylabel("Sleep Stage")
    plt.title(f"Sleep Hypnogram - Subject {subject_id:02d}")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()
