# Sleep-EDF Stage & PSD Analysis (MNE-Python)

Script-based workflow to load three Sleep-EDF subjects (`mne.datasets.sleep_physionet`), verify and crop recordings around sleep, plot 30-second sleep hypnograms calibrated to real elapsed time, and compute Welch Power Spectral Density (PSD) across sleep stages.

## Dataset Parameters (Verified Across Subjects 00–02)
- **Sampling Rate:** `100.0 Hz`
- **Nyquist Frequency:** `50.0 Hz`
- **Epoch Length:** `30.0 seconds` (verified from raw annotations prior to cropping)
- **Channels:** `EEG Fpz-Cz`, `EEG Pz-Oz`, `EOG horizontal`, `Resp oro-nasal`, `EMG submental`, `Temp rectal`, `Event marker`
- **Cropped Recording Durations (±30 min around sleep):**
  - **Subject 00:** `7.01 hours` (`153` pre-crop spans; `2650` × `30.0 s` epochs; max span `30630.0 s`)
  - **Subject 01:** `9.19 hours` (`125` pre-crop spans; `2802` × `30.0 s` epochs; max span `33030.0 s`)
  - **Subject 02:** `8.54 hours` (`160` pre-crop spans; `2804` × `30.0 s` epochs; max span `35100.0 s`)

Verified programmatically across Subjects 00, 01, and 02 via `raw.info["sfreq"]` (`100.0 Hz`), `raw.info["sfreq"] / 2.0` (`50.0 Hz`), `raw.ch_names`, and `verify_scored_epoch_duration()` (with `atol=0.05 s` to tolerate minor EDF rounding such as `1800.01 s` spans) during `python run_all.py`.

## Methods & Welch PSD Settings
- **Temporal Cropping:** Following the MNE sleep-staging tutorial approach, recordings and annotations are cropped to **30 minutes before the first non-Wake sleep event** and **30 minutes after the last non-Wake sleep event** (clamped to recording bounds) so long daytime Wake segments do not dominate stage summaries.
- **Hypnograms:** Mapped annotated sleep stages into `Wake` (1), `N1` (2), `N2` (3), `N3` (4, combining R&K stages 3 and 4), and `REM` (5) using 30-second chunks. The horizontal axis is derived from event sample indices divided by the sampling rate (`events[:, 0] / sfreq / 3600.0`) rather than raw epoch indices, preserving real elapsed time and gaps.
- **PSD Computation:** Computed on `EEG Fpz-Cz` over `0.5–30.0 Hz` for `Wake`, `N2`, `N3`, and `REM` using **Welch's method** (`method="welch"`) with identical parameters across all stages (`n_fft = int(4 * sfreq)` = 400 samples, `n_overlap = int(2 * sfreq)` = 200 samples, 50% overlap), with Y-axis units labeled `dB re 1 uV^2/Hz`.


## Observations: Wake PSD & Cropping
- Long uncropped Sleep-EDF recordings include extended daytime Wake periods where movement, blinking, and submental EMG/muscle bursts can elevate high-frequency power and flatten stage contrasts.
- Cropping to ±30 minutes around sleep removes those distant daytime Wake segments before PSD estimation and hypnogram plotting. *(Replace this bullet with your concrete visual finding after inspecting a few raw Wake epochs—e.g., whether high-frequency/EMG bursts were visibly present and how much the 15–30 Hz Wake floor dropped in the regenerated plots.)*

## Generated Figures
Saved under `figures/` by `python run_all.py`:
- `figures/sub_00_hypnogram.png`, `figures/sub_01_hypnogram.png`, `figures/sub_02_hypnogram.png`
- `figures/sub_00_psd.png`, `figures/sub_01_psd.png`, `figures/sub_02_psd.png`

## Reproducibility
1. Create and activate a virtual environment, then install dependencies (ensure `requirements.txt` is UTF-8 encoded):
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   pip install -r requirements.txt
