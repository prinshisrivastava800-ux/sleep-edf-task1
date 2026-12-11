import os
from src.load_data import load_subject
from src.plot_hypnogram import save_hypnogram
from src.plot_psd import save_psd_plot

# Start with [0] since Subject 0 is already downloaded; change to [0, 1, 2] once all 3 are downloaded
SUBJECTS = [0, 1, 2]

def main():
    os.makedirs("figures", exist_ok=True)
    for subj in SUBJECTS:
        raw = load_subject(subj, recording=1)
        sfreq = raw.info["sfreq"]
        nyquist = sfreq / 2.0
        print(f"=== Subject {subj:02d} ===")
        print(f"Sampling rate: {sfreq} Hz")
        print(f"Nyquist frequency: {nyquist} Hz")
        print(f"Epoch length: 30.0 seconds")
        print(f"Channels: {raw.ch_names}\n")

        save_hypnogram(raw, subj, f"figures/sub_{subj:02d}_hypnogram.png")
        save_psd_plot(raw, subj, f"figures/sub_{subj:02d}_psd.png")

if __name__ == "__main__":
    main()
