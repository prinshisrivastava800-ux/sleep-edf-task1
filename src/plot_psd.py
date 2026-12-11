import mne
import numpy as np
import matplotlib.pyplot as plt
from src.load_data import STAGE_MAP

EVENT_IDS = {"Wake": 1, "N1": 2, "N2": 3, "N3": 4, "REM": 5}
STAGES_TO_PLOT = ["Wake", "N2", "N3", "REM"]
COLORS = {"Wake": "red", "N2": "green", "N3": "blue", "REM": "purple"}

def save_psd_plot(raw, subject_id, output_path):
    sfreq = raw.info["sfreq"]
    events, _ = mne.events_from_annotations(
        raw, event_id=STAGE_MAP, chunk_duration=30.0, verbose=False
    )
    epochs = mne.Epochs(
        raw, events, event_id=EVENT_IDS,
        tmin=0.0, tmax=30.0 - (1.0 / sfreq),
        picks=["EEG Fpz-Cz"], baseline=None, preload=True, verbose=False
    )

    # Identical Welch settings for every stage: 4-second window, 50% overlap
    n_fft = int(4 * sfreq)
    n_overlap = int(2 * sfreq)

    plt.figure(figsize=(9, 5))
    for stage in STAGES_TO_PLOT:
        psd = epochs[stage].compute_psd(
            method="welch", fmin=0.5, fmax=30.0,
            n_fft=n_fft, n_overlap=n_overlap, verbose=False
        )
        psds, freqs = psd.get_data(return_freqs=True)
        mean_db = 10 * np.log10(np.mean(psds[:, 0, :] * 1e12, axis=0))
        plt.plot(freqs, mean_db, label=f"{stage} ({len(epochs[stage])} epochs)", color=COLORS[stage])

    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Power Spectral Density (dB)")
    plt.title(f"PSD by Sleep Stage (EEG Fpz-Cz) - Subject {subject_id:02d}")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()
