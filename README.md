# Multi-Profile Optical Transport & Photonic Compute — Challenge Mitigation POC

[![Status](https://img.shields.io/badge/Status-POC%20Baseline%20Complete-brightgreen)](#)
[![Domain](https://img.shields.io/badge/Focus-Challenge%20Mitigation%20Only-blue)](#)
[![Model](https://img.shields.io/badge/Type-Simulated%20POC%20IP-informational)](#)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0004--6913--096X-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0004-6913-096X)
[![GitHub](https://img.shields.io/badge/GitHub-Abhishek1033ubuntu-181717?logo=github)](https://github.com/Abhishek1033ubuntu)  
[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.24829622-blue?style=for-the-badge&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.24829622)  

**Author:** Abhishek Singh (`ORCID: 0009-0004-6913-096X` | `GitHub: Abhishek1033ubuntu`)  
**AI Collaborative Support:** Google Gemini (`Team Gemini AI`)

> **Scope Note:** This repository presents a simulated proof-of-concept (POC) challenge-mitigation study across five optical transport and photonic compute profiles (**Profiles A–E**). It focuses strictly on physical, material, DSP, and closed-loop control mitigation rather than production software, hardware implementation mapping, or commercial cost modeling.

---

## Problem Statement & International Reference Context

Modern optical networks and photonic compute interconnects face a coupled trade-off between **launch power / signal-to-noise ratio (SNR)**, **Kerr cross-phase modulation (XPM)**, **thermal phase drift ($\Delta T$)**, and **excess link attenuation ($\Delta L$)**:

- **Excess Attenuation & Noise Floor:** Extra span or connector loss (`+4.0 dB` stress test) directly reduces received linear SNR, eroding Forward Error Correction (FEC) margin.
- **Kerr XPM Phase Distortion:** Higher launch power across multi-channel WDM links increases nonlinear phase noise ($\sigma_{\phi,\text{XPM}}$), creating a power ceiling beyond which pushing optical power degrades rather than improves effective SNR.
- **Thermal Drift ($\Delta T = 35\text{ K}$):** Temperature shifts perturb optical path length and interferometer/ring phase bias, penalizing higher-order QAM constellations (`64-QAM` and `16-QAM`) and threatening phase-sensitive photonic compute weights.

### International Standards & Case Study Portals
- **ITU-T G.654 Large-Effective-Area Fiber Recommendation:** [ITU-T G.654 Optical Fibre Cables](https://www.itu.int/rec/T-REC-G.654)
- **Hollow-Core & Low-Latency Fiber Research (Optica):** [Optica Publishing Group — Hollow-Core & Fiber Optics](https://opg.optica.org/)
- **Photonic Interconnects & Co-Packaged Optics (IEEE Photonics):** [IEEE Photonics Society](https://ieeexplore.ieee.org/)

---

## Functional Viewers: Impairment & Recovery Charts

### A. Launch Power vs. Effective SNR Trade-Off (Functional Curve)
```text
Effective SNR (dB)
  ^
  |              /--- Linear SNR growth (low launch power)
  |             /       .--- Peak Sweet Spot (capped by physical/XPM limit)
  |            /      .'     \
  |           /     .'        \  <-- Kerr XPM + Thermal Phase Variance Roll-Off
  |          /    .'           \
  +-----------------------------------------> Launch Power P (dBm)

```

### B. Closed-Loop Margin Recovery Under 35 K Drift & +4 dB Loss (Tuned: 10.5/11.2 dB, Probe=4)

```text
FEC Margin (dB)
17 |                                          * Profile C (+16.67 dB @ Frame 12)
15 |                               * Profile A (+15.02 dB @ Frame 8)
12 |                       * Profile B (+12.24 dB @ Frame 8)
10 |-------------- 10.5 dB Engage Threshold ----------------------
 8 |        * Profile C (Frame 1)
 6 |     * Profile B (Frame 1)
 4 |  * Profile B (Frame 0 Shock: +3.86 dB)
 0 +--+-----+-----+-----+-----+-----+-----+---------------------> Frames (0..16)
    F0    F1    F2    F4    F8    F12   F16

```

---

## What We Attempted to Mitigate & Step-by-Step Solution

| Step | Challenge Targeted | Mitigation Applied | Key Result |
| --- | --- | --- | --- |
| **1. Baseline Sweet-Spot & Cap Calibration** | Over-driving launch power into Kerr XPM penalty | Sweep launch power under physical `max_launch_power_dbm` caps | Identifies power-limited vs. nonlinear-limited operating points across Profiles A–E |
| **2. Graded Optical CPU Mesh Upgrade** | Kerr phase/weight distortion across 32 WDM channels in Profile E | Upgrade Profile E to graded low-nonlinear $\text{SiN}_x$ routing ($n_2 = 2.5\times 10^{-19}\text{ m}^2/\text{W}$, `+9.0 dBm` cap) | Nominal SNR rises from `23.75 dB` to **`31.75 dB`** (`+20.34 dB` margin, `0.06 ns` buffer) |
| **3. Severe Shock Stress Test** | Simultaneous `35 K` thermal jump + `+4.0 dB` extra link loss | Benchmark open-loop survival vs. margin erosion across all 5 profiles | Profile E holds **`+16.16 dB`** open-loop; `64-QAM` Profile B drops to `+3.86`–`+4.37 dB` |
| **4. Dual-Timescale Closed-Loop Recovery** | Recovering lost margin without losing net payload throughput | Combine fast error/soft-margin feedback with periodic probe sounding (`1.5%–3.5%` overhead) | Restores **`+7.38 dB` to `+9.58 dB**` margin across Profiles A–C while keeping BER at floor |
| **5. Tuned Hysteresis & Anti-Chatter Rule** | Slow hard-BER trigger lag and soft-margin noise chatter | Use `10.5 dB` engage / `11.2 dB` release hysteresis (`probe_period = 4`) + 2-frame persistence filter | Profile B crosses `10.5 dB` by Frame 4 (`42.67 ns`) and settles by Frame 8 (`85.33 ns`) with zero chatter |

---

## Iterative `src/` Repository Structure

* `src/01_sweet_spot_benchmark.py` — Baseline sweet-spot power evaluation and graded Profile E parameters across Profiles A–E.
* `src/02_stress_test_35k_4db.py` — Open-loop shock evaluation under `35 K` thermal drift and `+4.0 dB` extra link loss.
* `src/03_closed_loop_hysteresis_convergence.py` — Frame-by-frame closed-loop simulation with `10.5 / 11.2 dB` hysteresis, `probe_period = 4`, and 2-frame persistence stability guard.
* `References.md` — Intellectual property policy withholding public literature references on GitHub (available on request).

---

## ⚡ Support

| Platform | Link |
| :--- | :--- |
| **PayPal** | [![PayPal](https://img.shields.io/badge/Donate-PayPal-blue.svg?logo=paypal)](https://www.paypal.me/Abhishek1033ubuntu) |
| **GitHub Sponsors** | [![GitHub Sponsors](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa.svg?logo=github)](https://github.com/sponsors/Abhishek1033ubuntu) |

