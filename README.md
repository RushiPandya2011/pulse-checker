# HeartCheck (repo: pulsechecker)

An open-source heart rhythm checker that finds heartbeats in an ECG recording, measures the gaps between them, and flags the ones that look irregular. Built with Python on the MIT-BIH Arrhythmia Database, and checked against the cardiologists' own beat annotations.

> **Not a medical device.** HeartCheck is a learning and research project. It does not diagnose anything, and it must never be used to make health decisions. If you are worried about your heart, talk to a doctor.

**Status:** In progress. Phase 1 (setup) is done. See [Roadmap](#roadmap) and [Results](#results).
**Author:** Rushi
**Started:** December 5, 2026

---

## Table of contents

1. [Why this project](#why-this-project)
2. [What it does](#what-it-does)
3. [How it works](#how-it-works)
4. [Data](#data)
5. [Setup](#setup)
6. [Usage](#usage)
7. [Project structure](#project-structure)
8. [How I measure accuracy](#how-i-measure-accuracy)
9. [Results](#results)
10. [Limitations](#limitations)
11. [Roadmap](#roadmap)
12. [AI assistance](#ai-assistance)
13. [Ethics, privacy, and safety](#ethics-privacy-and-safety)
14. [Citations and references](#citations-and-references)
15. [Acknowledgements](#acknowledgements)
16. [License](#license)
17. [Lab notebook](#lab-notebook)

---

## Why this project

Irregular heart rhythms (arrhythmias) can be hard to catch because they come and go. A quick, free tool that scans a heartbeat recording and points at the odd-looking spots could help people learn what their data looks like, and could help students understand how real ECG analysis works.

My goals:

- Build something with real impact, not just a toy.
- Learn real biomedical signal processing the same way researchers do: use public clinical data, compare against doctors' labels, and report honest numbers, including where it fails.
- Make it easy to try: upload a recording, see a chart with flagged spots.

Intended uses are **education and a quick irregularity scan on research-grade recordings**, not diagnosis.

## What it does

Current (working):

- Loads an ECG record from the MIT-BIH Arrhythmia Database (record 100).
- Plots the signal.
- Finds heartbeats (R-peaks) with `scipy.signal.find_peaks`.
- Estimates heart rate by hand: number of spikes divided by seconds, times 60 (about 79 bpm on the first 8 seconds of record 100).
- First rule-based detector: flags beat gaps more than 5% away from the median gap. On the first 8 seconds of record 100 it flagged exactly the premature beat (gaps 7 and 8).

Planned:

- Compare my beats against the cardiologist annotations.
- Run on the full 30-minute recording and on many patients.
- Score accuracy honestly (beats found, missed, false alarms).
- Machine learning classifier, compared against the simple rule-based detector.
- Simple web page: upload a recording, see the chart with flagged spots.

## How it works

1. **Load** the raw ECG signal and its sampling rate using `wfdb`.
2. **Find beats.** The tall spike in each heartbeat is the R-peak. `find_peaks` looks for spikes above a height line of 0.25 and at least 100 samples apart (this stops it from counting one beat twice). These two settings are placeholders that I will tune using the cardiologist marks instead of guessing.
3. **Measure the gaps.** The time between one R-peak and the next is the **RR interval**. Healthy resting rhythm has fairly even RR intervals. Early, late, or missing beats show up as odd gaps.
4. **Flag odd gaps.** Compare each gap to the median gap. If it differs by more than a threshold (currently 5%, my own choice), flag it.
5. **Check against doctors.** The database includes beat-by-beat annotations from cardiologists. I use them as the answer key.

Why start rule-based before machine learning? A simple rule is easy to explain, easy to debug, and gives a baseline. If a machine learning model cannot beat it, the model is not worth using.

## Data

**MIT-BIH Arrhythmia Database** (PhysioNet).

- 48 half-hour, two-channel ambulatory ECG recordings from 47 subjects, collected between 1975 and 1979.
- Each record was annotated by two or more cardiologists, with disagreements resolved, giving roughly 110,000 beat annotations in total.
- Sampling rate is 360 Hz (confirm per record in the header with `record.fs`).
- Freely available under the Open Data Commons Attribution License v1.0, so **attribution is required** (see [Citations](#citations-and-references)).
- Download: https://physionet.org/content/mitdb/1.0.0/

Other PhysioNet databases I may use later:

| Database | Why |
|---|---|
| MIT-BIH Noise Stress Test Database | ECG with calibrated noise added, to test how my detector copes with messy signal |
| MIT-BIH Supraventricular Arrhythmia Database | 78 more half-hour recordings, more patients for testing |
| MIT-BIH Normal Sinus Rhythm Database | Recordings without significant arrhythmias, for checking false alarms |

The data files are **not** stored in this repository. Download them with `wfdb` (see [Setup](#setup)).

## Setup

Requirements: Python 3.9 or newer (check the current `wfdb` release notes for its minimum).

```bash
# 1. Clone
git clone https://github.com/<your-username>/pulsechecker.git
cd pulsechecker

# 2. (Recommended) virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install
pip install wfdb numpy scipy matplotlib
# later phases:
pip install pandas scikit-learn
```

Download record 100 and its annotations:

```python
import wfdb
wfdb.dl_database('mitdb', dl_dir='data/mitdb')   # whole database, about 100 MB
# or just one record:
# wfdb.dl_files('mitdb', 'data/mitdb', ['100.dat', '100.hea', '100.atr'])
```

## Usage

```bash
python heartcheck_load_data.py
```

A minimal example of the current pipeline:

```python
import numpy as np
import wfdb
from scipy.signal import find_peaks

record = wfdb.rdrecord('data/mitdb/100', sampto=2880)   # first 8 s at 360 Hz
signal = record.p_signal[:, 0]
fs = record.fs

peaks, _ = find_peaks(signal, height=0.25, distance=100)
rr = np.diff(peaks) / fs                                   # gaps in seconds
median_rr = np.median(rr)
flagged = np.where(np.abs(rr - median_rr) > 0.05 * median_rr)[0]

heart_rate = len(peaks) / (len(signal) / fs) * 60
print(f"Beats: {len(peaks)}  Heart rate: {heart_rate:.0f} bpm  Flagged gaps: {flagged}")
```

Cardiologist annotations for comparison:

```python
ann = wfdb.rdann('data/mitdb/100', 'atr', sampto=2880)
print(ann.sample, ann.symbol)
```

(Update these snippets to match my actual scripts as they change.)

## Project structure

```
pulsechecker/
├── README.md
├── LICENSE                      # to add (see License section)
├── requirements.txt
├── heartcheck_load_data.py      # load and plot a record
├── heartcheck_*.py              # other scripts, same prefix
├── data/                        # downloaded data, NOT committed
├── results/                     # tables and figures
├── notebooks/                   # experiments
├── heartcheck_tracker.xlsx      # progress tracker
└── docs/                        # notes, screenshots
```

Add `data/` to `.gitignore`.

## How I measure accuracy

Beats are scored against the cardiologist annotations, using the standard terms from the MIT-BIH documentation and the AAMI recommended practice for evaluating arrhythmia detectors.

| Term | Meaning |
|---|---|
| **True positive (TP)** | My detector found a beat and the cardiologists marked one there (within a small time window) |
| **False negative (FN)** | The cardiologists marked a beat and my detector missed it |
| **False positive (FP)** | My detector marked a beat that is not in the annotations (a false alarm) |
| **Sensitivity** | TP / (TP + FN). How many real beats I found |
| **Positive predictive value (PPV)** | TP / (TP + FP). How many of my beats were real |

For the irregular-rhythm flags I will report the same measures, plus a table by patient so it is clear where it works and where it fails.

Rules for honest reporting:

- Tune settings on some records and **test on different records** so I'm not fooling myself.
- For machine learning, the test set stays hidden during training.
- Report failures, not just wins.

## Results

*To be filled in as I finish each phase. Replace the placeholders with real numbers.*

**Beat detection, record 100, first 8 seconds**

| My beats | Cardiologist beats | Matched | Missed | False alarms |
|---|---|---|---|---|
| (pending) | (pending) | | | |

**Beat detection, all records tested**

| Record | Beats (doctors) | Sensitivity | PPV | Notes |
|---|---|---|---|---|
| 100 | | | | |

**Irregular-gap flagging (rule-based)**

| Setting | Records | Flags | Agree with annotations | Notes |
|---|---|---|---|---|
| 5% from median | | | | |

**Rule-based vs machine learning**

| Method | Sensitivity | PPV | Notes |
|---|---|---|---|
| Rule-based | | | |
| Classifier | | | |

## Limitations

Be upfront about these (add more as I find them):

- Research recordings from the 1970s, 47 subjects. Not a representative sample of everyone.
- Rules and settings were tuned on a small number of records at first.
- The 5% gap threshold is my own choice and may flag healthy variation (for example normal breathing-related changes in heart rate) as irregular.
- Beat detection with a simple height line breaks on noisy or unusual signals.
- Flagging a gap does not tell you *why* the gap is irregular.
- Not validated clinically. Not for medical use.

## Roadmap

Tracked in `heartcheck_tracker.xlsx`. Weeks are counted from the start date.

| Phase | Feature | Target week | Status |
|---|---|---|---|
| 1 Setup | Make the GitHub repo (pulsechecker) | 1 | Done |
| 1 Setup | Install Python tools (wfdb, matplotlib, numpy, scipy) | 1 | Done |
| 1 Setup | Plot the first real heartbeat (record 100) | 1 | Done |
| 1 Setup | Find beats with find_peaks (height 0.25, distance 100) | 1 | Done |
| 1 Setup | Work out heart rate by hand (about 79 bpm) | 1 | Done |
| 2 Full recordings | Load the cardiologist annotations for record 100 | 1 | Not started |
| 2 Full recordings | Compare my beat count to the cardiologists (first 8 s) | 1 | Not started |
| 2 Full recordings | Run the beat finder on the full 30-minute recording | 2 | Not started |
| 2 Full recordings | Chart heart rate over time | 2 | Not started |
| 2 Full recordings | Try different height and distance settings, keep the best | 2 | Not started |
| 3 Rule-based detector | Measure the gaps between beats (RR intervals) | 3 | Not started |
| 3 Rule-based detector | Flag gaps that are way off from normal | 3 | Not started |
| 3 Rule-based detector | Chart with flagged spots highlighted | 4 | Not started |
| 3 Rule-based detector | Test on 5+ different patient records | 4 | Not started |
| 4 Check vs doctors | Score accuracy: beats found, missed, false alarms | 6 | Not started |
| 4 Check vs doctors | Results table for all records tested | 7 | Not started |
| 4 Check vs doctors | Fix the biggest failure cases | 8 | Not started |
| 5 Machine learning | Cut each heartbeat into a small window | 9 | Not started |
| 5 Machine learning | Split into training and test sets | 10 | Not started |
| 5 Machine learning | Train a simple classifier (normal vs irregular) | 11 | Not started |
| 5 Machine learning | Compare the model to the rule-based detector | 12 | Not started |
| 6 Make it usable | Simple web page: upload a recording | 14 | Not started |
| 6 Make it usable | Show the chart with flagged spots on the page | 15 | Not started |
| 6 Make it usable | Write the full README | 16 | Not started |
| 6 Make it usable | Screenshots or a short demo video | 17 | Not started |
| 6 Make it usable | Share it publicly | 18 | Not started |

Ideas for later:

- Try a proper QRS detector (Pan-Tompkins) and compare it to `find_peaks`.
- Heart rate variability measures from RR intervals.
- Use the noise stress test database to see where detection breaks.
- Handle both ECG channels.
- Enter a PhysioNet / Computing in Cardiology Challenge if one matches the topic.

## AI assistance

I used AI tools to help with this project:

- **Claude** (Anthropic) for planning, explaining concepts, and project organization.
- **GitHub Copilot** in VS Code for coding help.

I chose the project idea, the rules, and settings such as the 5% gap threshold, and I check that results make sense against the cardiologist annotations. AI-generated code is reviewed and tested before I rely on it. Update this section if my use of AI changes.

## Ethics, privacy, and safety

- All data are public, de-identified research recordings. No private patient data is used.
- If I ever allow people to upload recordings, the page needs a clear disclaimer, and I should not store uploaded data without consent.
- Outputs must say "irregular rhythm flagged for review", never "you have X".
- Do not present this as medical advice or a screening tool.

## Citations and references

If you use or discuss this project, please also credit the data and tools below. These are the citations I used or plan to use. Items marked **(verify)** are ones I wrote from memory and should double-check before publishing.

### Data (required attribution)

1. Moody G, Mark R. **MIT-BIH Arrhythmia Database** (version 1.0.0). PhysioNet. 2005. RRID:SCR_007345. https://doi.org/10.13026/C2F305
2. Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. *IEEE Engineering in Medicine and Biology Magazine* 20(3):45-50 (2001). https://doi.org/10.1109/51.932724
3. Moody GB, Mark RG. The MIT-BIH Arrhythmia Database on CD-ROM and software for use with it. *Computers in Cardiology* 17:185-188 (1990).
4. Mark RG, Schluter PS, Moody GB, Devlin PH, Chernoff D. An annotated ECG database for evaluating arrhythmia detectors. *IEEE Transactions on Biomedical Engineering* 29(8):600 (1982).
5. Moody GB, Mark RG. **MIT-BIH Arrhythmia Database Directory.** PhysioNet. (describes records, annotation codes, and the AAMI testing guidance)

### PhysioNet (standard citations)

6. Goldberger AL, Amaral LAN, Glass L, Hausdorff JM, Ivanov PCh, Mark RG, Mietus JE, Moody GB, Peng C-K, Stanley HE. PhysioBank, PhysioToolkit, and PhysioNet: Components of a New Research Resource for Complex Physiologic Signals. *Circulation* 101(23):e215-e220 (2000). https://doi.org/10.1161/01.CIR.101.23.e215
7. Pollard T, Moody BE, Lehman L, Gow B, Fernandes C, Xie C, Johnson A, Mark RG, Heldt T. PhysioNet as a Global Platform for Biomedical Research. *Nature Health* (2026). https://doi.org/10.1038/s44360-026-00096-z
8. Moody GB, Mark RG, Goldberger AL. PhysioNet: Physiologic Signals, Time Series and Related Open Source Software for Basic, Clinical, and Applied Research. (IEEE EMBS conference paper, open access via MIT DSpace.)

### Software

9. Xie C, McCullum L, Johnson A, Pollard T, Gow B, Moody B. **Waveform Database Software Package (WFDB) for Python** (version 4.1.0). PhysioNet. 2023. RRID:SCR_007345. https://doi.org/10.13026/9njx-6322
10. Harris CR, Millman KJ, van der Walt SJ, et al. Array programming with NumPy. *Nature* 585:357-362 (2020). https://doi.org/10.1038/s41586-020-2649-2
11. Virtanen P, Gommers R, Oliphant TE, et al. SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python. *Nature Methods* 17(3):261-272 (2020). https://doi.org/10.1038/s41592-019-0686-2
12. Hunter JD. Matplotlib: A 2D Graphics Environment. *Computing in Science & Engineering* 9:90-95 (2007). https://doi.org/10.1109/MCSE.2007.55
13. McKinney W. Data Structures for Statistical Computing in Python. *Proceedings of the 9th Python in Science Conference* (2010). https://doi.org/10.25080/Majora-92bf1922-00a (pandas, if used)
14. Pedregosa F, et al. Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research* 12:2825-2830 (2011). (if used)

### Methods background

15. Pan J, Tompkins WJ. A Real-Time QRS Detection Algorithm. *IEEE Transactions on Biomedical Engineering* BME-32(3):230-236 (1985). https://doi.org/10.1109/TBME.1985.325532
16. Hamilton PS, Tompkins WJ. Quantitative investigation of QRS detection rules using the MIT/BIH arrhythmia database. *IEEE Transactions on Biomedical Engineering* BME-33:1157-1165 (1986). https://doi.org/10.1109/TBME.1986.325695
17. ANSI/AAMI EC57: Testing and reporting performance results of cardiac rhythm and ST segment measurement algorithms. **(verify the current edition and number)**
18. Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology. Heart rate variability: standards of measurement, physiological interpretation, and clinical use. *Circulation* 93(5):1043-1065 (1996). **(verify)**

### Related work worth reading (for context and for the machine learning phase)

19. Hannun AY, Rajpurkar P, Haghpanahi M, et al. Cardiologist-level arrhythmia detection and classification in ambulatory electrocardiograms using a deep neural network. *Nature Medicine* 25:65-69 (2019). https://doi.org/10.1038/s41591-018-0268-3 **(verify)**
20. Clifford GD, Liu C, Moody B, et al. AF Classification from a Short Single Lead ECG Recording: The PhysioNet/Computing in Cardiology Challenge 2017. *Computing in Cardiology* (2017). **(verify volume and DOI)**
21. Li J, Aguirre AD, Junior VM, et al. An Electrocardiogram Foundation Model Built on over 10 Million Recordings. *NEJM AI* 2(7):AIoa2401033 (2025).
22. Clifford GD, Azuaje F, McSharry PE. *Advanced Methods and Tools for ECG Data Analysis.* Artech House (2006).
23. McSharry PE, Clifford GD, Tarassenko L, Smith LA. A dynamical model for generating synthetic electrocardiogram signals. *IEEE Transactions on Biomedical Engineering* 50(3):289-294 (2003).

### BibTeX (copy and paste)

```bibtex
@misc{mitdb,
  author    = {Moody, George and Mark, Roger},
  title     = {{MIT-BIH Arrhythmia Database} (version 1.0.0)},
  year      = {2005},
  publisher = {PhysioNet},
  doi       = {10.13026/C2F305},
  url       = {https://doi.org/10.13026/C2F305}
}

@article{moody2001impact,
  author  = {Moody, George B. and Mark, Roger G.},
  title   = {The impact of the {MIT-BIH} Arrhythmia Database},
  journal = {IEEE Engineering in Medicine and Biology Magazine},
  volume  = {20},
  number  = {3},
  pages   = {45--50},
  year    = {2001},
  doi     = {10.1109/51.932724}
}

@article{goldberger2000physionet,
  author  = {Goldberger, Ary L. and Amaral, Luis A. N. and Glass, Leon and Hausdorff, Jeffrey M. and Ivanov, Plamen Ch. and Mark, Roger G. and Mietus, Joseph E. and Moody, George B. and Peng, Chung-Kang and Stanley, H. Eugene},
  title   = {{PhysioBank, PhysioToolkit, and PhysioNet}: Components of a New Research Resource for Complex Physiologic Signals},
  journal = {Circulation},
  volume  = {101},
  number  = {23},
  pages   = {e215--e220},
  year    = {2000},
  doi     = {10.1161/01.CIR.101.23.e215}
}

@misc{wfdbpython,
  author    = {Xie, Chen and McCullum, Lucas and Johnson, Alistair and Pollard, Tom and Gow, Brian and Moody, Benjamin},
  title     = {Waveform Database Software Package ({WFDB}) for Python (version 4.1.0)},
  year      = {2023},
  publisher = {PhysioNet},
  doi       = {10.13026/9njx-6322}
}

@article{harris2020numpy,
  author  = {Harris, Charles R. and Millman, K. Jarrod and van der Walt, St{\'e}fan J. and others},
  title   = {Array programming with {NumPy}},
  journal = {Nature},
  volume  = {585},
  pages   = {357--362},
  year    = {2020},
  doi     = {10.1038/s41586-020-2649-2}
}

@article{virtanen2020scipy,
  author  = {Virtanen, Pauli and Gommers, Ralf and Oliphant, Travis E. and others},
  title   = {{SciPy} 1.0: Fundamental Algorithms for Scientific Computing in Python},
  journal = {Nature Methods},
  volume  = {17},
  number  = {3},
  pages   = {261--272},
  year    = {2020},
  doi     = {10.1038/s41592-019-0686-2}
}

@article{hunter2007matplotlib,
  author  = {Hunter, John D.},
  title   = {Matplotlib: A {2D} Graphics Environment},
  journal = {Computing in Science \& Engineering},
  volume  = {9},
  pages   = {90--95},
  year    = {2007},
  doi     = {10.1109/MCSE.2007.55}
}

@article{pantompkins1985,
  author  = {Pan, Jiapu and Tompkins, Willis J.},
  title   = {A Real-Time {QRS} Detection Algorithm},
  journal = {IEEE Transactions on Biomedical Engineering},
  volume  = {BME-32},
  number  = {3},
  pages   = {230--236},
  year    = {1985},
  doi     = {10.1109/TBME.1985.325532}
}

@article{hamilton1986qrs,
  author  = {Hamilton, Patrick S. and Tompkins, Willis J.},
  title   = {Quantitative investigation of {QRS} detection rules using the {MIT/BIH} arrhythmia database},
  journal = {IEEE Transactions on Biomedical Engineering},
  volume  = {BME-33},
  pages   = {1157--1165},
  year    = {1986},
  doi     = {10.1109/TBME.1986.325695}
}
```

## Acknowledgements

- The creators of the MIT-BIH Arrhythmia Database, especially Roger Mark and George Moody, and everyone who built and maintains PhysioNet at the MIT Laboratory for Computational Physiology.
- The cardiologists who annotated every beat in the database.
- The authors and maintainers of `wfdb`, NumPy, SciPy, and Matplotlib.
- PhysioNet is supported by the NIH (NIBIB, NHLBI). See the PhysioNet "About" page for the current grant numbers.
- Anyone who gives me feedback. Add names here (with permission).

## License

Code: **choose a license before making the repo public** (MIT is a common simple choice). Add a `LICENSE` file.

Data: the MIT-BIH data is **not** mine and is not included here. It is licensed under the Open Data Commons Attribution License v1.0. Keep the attribution above.

## Lab notebook

A running log. One line per work session helps me, and it shows my progress honestly later.

| Date | What I did | What I learned / what broke |
|---|---|---|
| 2026-12-05 | Repo made, tools installed, plotted record 100, found beats, got about 79 bpm, first rule-based flag (5% from median) on the first 8 s | It flagged the premature beat (gaps 7 and 8) |
| | | |
