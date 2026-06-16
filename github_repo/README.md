# Spinning Disks & Merging Black Holes — Experimental Analogy

A General Physics group project (Group 17 / Team Physics, DGIST) reproducing and analyzing:

> **D. D. Meringolo et al., "On the Analogy Between Spinning Disks Coming to Rest and Merging Black Holes," *Am. J. Phys.* 93, 551–556 (2025).**

We experimentally measure the precession of an aluminum disk coming to rest using a smartphone
accelerometer, extract its precession angular velocity Ω(t), and test whether it follows the
same power-law divergence — Ω ∝ (1 − t/t_c)^(−β) — that governs the orbital frequency of two
merging black holes.

---

## Background

A spinning disk coming to rest and a binary black hole merger are governed by the **same
mathematical structure**: energy conservation plus monotonic dissipative loss, leading to a
finite-time singularity at t_c where the characteristic angular frequency diverges.

| Quantity | Spinning disk | Black hole merger |
|---|---|---|
| Energy | E = (3/2)·m·g·R·α | E = −G·μ·M/(2l) |
| Dissipation | P_diss = k·α^γ | P_rad ∝ G⁴μ²M³/(c⁵l⁵) |
| Angular frequency | Ω ∝ (1−t/t_c)^(−1/[2(γ+1)]) | ω_K ∝ (1−t/t_c)^(−3/8) |

The two systems become **exactly analogous** when the disk's dissipation exponent γ = 1/3.

---

## Experimental Setup

- **Disk:** aluminum, ~20 g, diameter 100 mm
- **Platform:** acrylic mirror (17 × 30 cm), supported at four corners by inverted shot glasses
- **Sensor:** smartphone accelerometer via [phyphox](https://phyphox.org) (Linear Acceleration z, 200 Hz)
- **Repetitions:** 30 trials

---

## Method

1. Record vertical platform acceleration with phyphox while the disk precesses to rest.
2. Remove the start/stop button-click spikes; define t_c from the RMS envelope.
3. Extract Ω(t) via **sliding-window FFT** (window 0.5 s, step 0.1 s).
4. Fit `log Ω = β · log(1 − t/t_c) + const` to obtain the power-law exponent β.
5. Convert to the dissipation exponent γ = 1/(2β) − 1.

---

## Results

| Quantity | This experiment (n=30) | Paper |
|---|---|---|
| β mean | **0.0096 ± 0.0208** (95% CI) | 0.13 ± 0.03 |
| β > 0 fraction | 16/30 (53%) | 30/30 (100%) |
| mean R² | 0.088 | high |

Individual trials such as Run 16 (β = 0.107, R² = 0.365) and Run 7 (β = 0.119) approached the
paper's value, but the overall mean fell short. The main cause is the **insufficient disk mass**
(20 g vs the paper's 154 g): too little rotational inertia makes the precession unstable, so the
monotonic increase of Ω is buried in noise. We report **all 30 trials** (including 14 with
β < 0) rather than cherry-picking, to transparently show how strongly experimental conditions
affect the measured exponent.

---

## Repository Structure

```
.
├── README.md
├── report/
│   ├── report.pdf            # Full 15-page report
│   └── report.tex            # LaTeX source
├── data/
│   ├── natural_frequency/    # Platform tap test (.xls)
│   └── trials/               # 30 spinning-disk runs (.xls)
├── analysis/
│   └── analyze.py            # Signal processing + FFT + power-law fit
└── figures/                  # Generated plots
```

## Reproducing the Analysis

```bash
pip install pandas numpy scipy matplotlib xlrd
python analysis/analyze.py
```

The script loads the 30 `.xls` exports from phyphox, performs spike removal, t_c detection,
sliding-window FFT extraction of Ω(t), log–log fitting, and produces the figures and summary
statistics used in the report.

---

## Authors — Group 17 / Team Physics

- **김영훈** — Presentation
- **오정민** — Experimental Setup, Data Acquisition & Technical Writing
- **이 봄** — Technical Writing & Report Editing
- **이재용** — Slide Design & Presentation Preparation

Course: General Physics · Instructor: Dr. Devecioglu Deniz Olgu · Department of Physics, DGIST

---

## References

1. D. D. Meringolo et al., *Am. J. Phys.* **93**, 551–556 (2025).
2. H. K. Moffatt, *Nature* **404**, 833–834 (2000).
3. L. Bildsten, *Phys. Rev. E* **66**, 056309 (2002).
4. B. P. Abbott et al. (LIGO), *Phys. Rev. Lett.* **116**, 061102 (2016).
5. V. Ferrari, L. Gualtieri, P. Pani, *General Relativity and Its Applications* (Taylor & Francis, 2021).

## License

Released under the MIT License. Experimental data (CC BY 4.0) may be reused with attribution.
