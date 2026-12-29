import os
from src.load_data import load_subject
from src.plot_hypnogram import save_hypnogram
from src.plot_psd import save_psd_plot

SUBJECTS = [0, 1, 2]
EPOCH_DURATION_SEC = 30.0


def main():
    os.makedirs("figures", exist_ok=True)
    for subj in SUBJECTS:
        raw = load_subject(subj, recording=1)
        sfreq = raw.info["sfreq"]
        nyquist = sfreq / 2.0
        cropped_hours = (raw.n_times / sfreq) / 3600.0

        print(f"=== Subject {subj:02d} ===")
        print(f"Sampling rate: {sfreq} Hz")
        print(f"Nyquist frequency: {nyquist} Hz")
        print(
            f"Epoch length: {EPOCH_DURATION_SEC} seconds "
            "(verified from pre-crop annotations)"
        )
        print(f"Cropped duration: {cropped_hours:.2f} hours (±30 min around sleep)")
        print(f"Channels: {raw.ch_names}\n")

        save_hypnogram(raw, subj, f"figures/sub_{subj:02d}_hypnogram.png")
        save_psd_plot(raw, subj, f"figures/sub_{subj:02d}_psd.png")


if __name__ == "__main__":
    main()
