# Changelog

All notable changes to the **Multi-Profile Optical Transport & Photonic Compute — Challenge Mitigation POC** (`optical-transport-photonic-compute-mitigation`) repository are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-12-04

**Author:** Abhishek Singh (`ORCID: 0009-0004-6913-096X` | `GitHub: Abhishek1033ubuntu`)  
**AI Collaborative Support:** Google Gemini (`team Gemini AI`)  
**License:** MIT  

### Added
- **Five-Profile Benchmark Suite (`src/01_sweet_spot_benchmark.py`):** Implemented sweet-spot launch power evaluation under physical power caps across **Profiles A–E** (Legacy Long-Haul, High-Capacity G.654.E + DBP Trunk, Ultra-Low-Latency Hollow-Core Fiber, On-Chip Graded Waveguide, and Upgraded Optical CPU Mesh).
- **Graded Low-Nonlinear Optical CPU Mesh (`Profile E`):** Upgraded Profile E to a graded low-nonlinear $\text{SiN}_x$ routing baseline ($n_2 = 2.5 \times 10^{-19}\text{ m}^2/\text{W}$, `+9.0 dBm` cap, $\eta_{\text{unmix}} = 0.07$), lifting nominal SNR to `31.75 dB` (`+20.34 dB` FEC margin at `0.06 ns` buffer delay).
- **Severe Shock Stress Simulation (`src/02_stress_test_35k_4db.py`):** Added open-loop shock evaluation under a simultaneous `35 K` thermal shift and `+4.0 dB` excess link loss (`+16.16 dB` open-loop stress margin on Profile E; `+3.86 dB` initial shock margin on `64-QAM` Profile B).
- **Dual-Timescale Hysteresis & Sounding Convergence (`src/03_closed_loop_hysteresis_convergence.py`):** Implemented frame-by-frame closed-loop mitigation combining a `10.5 dB` engage / `11.2 dB` release soft-margin hysteresis deadband, `probe_period = 4` sounding refresh, and a `2-frame` persistence anti-chatter guard (`+12.24 dB` settled margin on Profile B, `+15.02 dB` on Profile A, `+16.67 dB` on Profile C, `+11.33 dB` on Profile D, and `+16.97 dB` on Profile E).
- **Repository Package & Governance Files:** Added `src/__init__.py`, `README.md` (with badges, problem statement, international reference links, and functional charts), `CITATION.cff`, and `References.md` (withholding public literature citations on GitHub for IP protection, available on request).

### Scope Boundaries
- Focused strictly on physical, material, DSP, and closed-loop challenge mitigation for simulated proof-of-concept (POC) technological IP; excludes hardware implementation mapping and techno-commercial cost modeling.
