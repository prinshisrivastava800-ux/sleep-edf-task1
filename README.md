# Sleep-EDF Stage & PSD Analysis (MNE-Python)

Script-based workflow to load three Sleep-EDF subjects (`mne.datasets.sleep_physionet`), plot 30-second sleep hypnograms, and compute Welch Power Spectral Density (PSD) across sleep stages.

## Dataset Parameters (Verified Across Subjects 00–02)
- **Sampling Rate:** `100.0 Hz`
- **Nyquist Frequency:** `50.0 Hz`
- **Epoch Length:** `30.0 seconds`
- **Channels:** `EEG Fpz-Cz`, `EEG Pz-Oz`, `EOG horizontal`, `Resp oro-nasal`, `EMG submental`, `Temp rectal`, `Event marker`

Verified programmatically across Subjects 00, 01, and 02 via `raw.info["sfreq"]` (`100.0 Hz`), `raw.info["sfreq"] / 2.0` (`50.0 Hz`), `raw.ch_names`, and `30.0 s` scoring epochs during `python run_all.py`.

## Methods & Welch PSD Settings
- **Hypnograms:** Mapped annotated sleep stages into `Wake` (1), `N1` (2), `N2` (3), `N3` (4, combining stages 3 and 4), and `REM` (5) using 30-second chunks.
- **PSD Computation:** Computed on `EEG Fpz-Cz` over `0.5–30.0 Hz` for `Wake`, `N2`, `N3`, and `REM` using identical Welch parameters across all stages (`n_fft = int(4 * sfreq)` = 400 samples, `n_overlap = int(2 * sfreq)` = 200 samples).

## Reproducibility
1. Create and activate a virtual environment, then install exact dependencies:
   ```bash
   pip install -r requirements.txt


