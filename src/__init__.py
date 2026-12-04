"""Multi-Profile Optical Transport & Photonic Compute — Challenge Mitigation POC.

Author: Abhishek Singh (ORCID: 0009-0004-6913-096X | GitHub: Abhishek1033ubuntu)
AI Collaborative Support: Google Gemini (team Gemini AI)
Scope: Simulated proof-of-concept (POC) challenge-mitigation models (Profiles A-E).
"""

from importlib import import_module

__title__ = "optical-transport-photonic-compute-mitigation"
__version__ = "1.0.0"
__author__ = "Abhishek Singh"
__orcid__ = "0009-0004-6913-096X"

_mod_01 = import_module(".01_sweet_spot_benchmark", package=__name__)
_mod_02 = import_module(".02_stress_test_35k_4db", package=__name__)
_mod_03 = import_module(".03_closed_loop_hysteresis_convergence", package=__name__)

LinkProfile = _mod_01.LinkProfile
PROFILES = _mod_01.PROFILES
evaluate_baseline = _mod_01.evaluate_baseline
evaluate_stressed = _mod_02.evaluate_stressed
simulate_hysteresis_convergence = _mod_03.simulate_hysteresis_convergence

__all__ = [
    "LinkProfile",
    "PROFILES",
    "evaluate_baseline",
    "evaluate_stressed",
    "simulate_hysteresis_convergence",
]
