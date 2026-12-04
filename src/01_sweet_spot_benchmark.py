from dataclasses import dataclass
import math
from typing import Dict
import numpy as np


@dataclass(frozen=True)
class LinkProfile:
  name: str
  span_km: float
  wavelength_m: float
  attenuation_db_per_km: float
  n2_m2_per_w: float
  aeff_m2: float
  n_channels: int
  qam_order: int
  symbol_rate_baud: float
  buffer_symbols: int
  eta_unmix: float
  pilot_residual_rad: float
  linear_noise_w: float
  fec_target_ber: float
  ber_floor: float
  max_launch_power_dbm: float
  xpm_walkoff_coeff: float = 0.035


PROFILES: Dict[str, LinkProfile] = {
    "A": LinkProfile(
        name="Profile A: Legacy Long-Haul",
        span_km=250.0,
        wavelength_m=1550e-9,
        attenuation_db_per_km=0.20,
        n2_m2_per_w=2.6e-20,
        aeff_m2=80e-12,
        n_channels=16,
        qam_order=16,
        symbol_rate_baud=64e9,
        buffer_symbols=256,
        eta_unmix=0.25,
        pilot_residual_rad=0.035,
        linear_noise_w=2.5e-6,
        fec_target_ber=2e-2,
        ber_floor=1e-14,
        max_launch_power_dbm=10.0,
    ),
    "B": LinkProfile(
        name="Profile B: High-Capacity Trunk (G.654.E + DBP)",
        span_km=400.0,
        wavelength_m=1550e-9,
        attenuation_db_per_km=0.16,
        n2_m2_per_w=2.6e-20,
        aeff_m2=130e-12,
        n_channels=32,
        qam_order=64,
        symbol_rate_baud=96e9,
        buffer_symbols=1024,
        eta_unmix=0.08,
        pilot_residual_rad=0.025,
        linear_noise_w=1.8e-6,
        fec_target_ber=2e-2,
        ber_floor=1e-13,
        max_launch_power_dbm=12.0,
    ),
    "C": LinkProfile(
        name="Profile C: Ultra-Low-Latency Hollow-Core",
        span_km=50.0,
        wavelength_m=1550e-9,
        attenuation_db_per_km=0.30,
        n2_m2_per_w=3.0e-23,
        aeff_m2=350e-12,
        n_channels=16,
        qam_order=16,
        symbol_rate_baud=64e9,
        buffer_symbols=16,
        eta_unmix=0.10,
        pilot_residual_rad=0.020,
        linear_noise_w=1.5e-6,
        fec_target_ber=2e-4,
        ber_floor=1e-15,
        max_launch_power_dbm=14.0,
    ),
    "D": LinkProfile(
        name="Profile D: On-Chip / Co-Packaged Graded Waveguide",
        span_km=0.005,
        wavelength_m=1550e-9,
        attenuation_db_per_km=150.0,
        n2_m2_per_w=4.5e-18,
        aeff_m2=0.35e-12,
        n_channels=8,
        qam_order=4,
        symbol_rate_baud=56e9,
        buffer_symbols=8,
        eta_unmix=0.15,
        pilot_residual_rad=0.015,
        linear_noise_w=8.0e-6,
        fec_target_ber=2e-4,
        ber_floor=1e-15,
        max_launch_power_dbm=6.0,
        xpm_walkoff_coeff=0.045,
    ),
    "E": LinkProfile(
        name="Profile E: Optical CPU (Graded Low-Nonlinear Mesh)",
        span_km=0.002,
        wavelength_m=1550e-9,
        attenuation_db_per_km=45.0,
        n2_m2_per_w=2.5e-19,
        aeff_m2=0.80e-12,
        n_channels=32,
        qam_order=4,
        symbol_rate_baud=64e9,
        buffer_symbols=4,
        eta_unmix=0.07,
        pilot_residual_rad=0.008,
        linear_noise_w=4.5e-6,
        fec_target_ber=2e-4,
        ber_floor=1e-13,
        max_launch_power_dbm=9.0,
        xpm_walkoff_coeff=0.025,
    ),
}


def effective_length_m(profile: LinkProfile) -> float:
  length_m = profile.span_km * 1000.0
  alpha_np = (profile.attenuation_db_per_km * math.log(10.0)) / 10_000.0
  if alpha_np * length_m < 1e-9:
    return length_m
  return (1.0 - math.exp(-alpha_np * length_m)) / alpha_np


def ber_qam(snr_lin: np.ndarray, m_order: int, ber_floor: float) -> np.ndarray:
  bits_per_sym = math.log2(m_order)
  scale = 3.0 / (2.0 * (m_order - 1.0))
  arg = np.sqrt(np.maximum(scale * snr_lin, 0.0))
  erfc_vals = np.vectorize(math.erfc)(arg)
  raw_ber = (4.0 / bits_per_sym) * (1.0 - 1.0 / math.sqrt(m_order)) * erfc_vals
  return np.maximum(raw_ber, ber_floor)


def required_snr_db(m_order: int, target_ber: float, ber_floor: float) -> float:
  grid_db = np.linspace(0.0, 35.0, 3501)
  vals = ber_qam(10.0 ** (grid_db / 10.0), m_order, ber_floor)
  idx = np.where(vals <= target_ber)[0]
  return float(grid_db[idx[0]]) if len(idx) else float("nan")


def evaluate_baseline(
    profile: LinkProfile, p_grid_dbm: np.ndarray, delta_t_k: float = 15.0
) -> Dict[str, float]:
  capped = p_grid_dbm[p_grid_dbm <= profile.max_launch_power_dbm]
  if len(capped) == 0:
    capped = np.array([profile.max_launch_power_dbm])

  p_w = 10.0 ** ((capped - 30.0) / 10.0)
  snr_lin = p_w / profile.linear_noise_w
  gamma = (2.0 * math.pi * profile.n2_m2_per_w) / (
      profile.wavelength_m * profile.aeff_m2
  )
  l_eff = effective_length_m(profile)
  neighbors = max(profile.n_channels - 1, 1)

  rms_xpm = profile.eta_unmix * gamma * p_w * l_eff * neighbors * profile.xpm_walkoff_coeff
  temp_factor = max(abs(delta_t_k) / 10.0, 0.0)
  rms_th = profile.pilot_residual_rad * (0.5 + 0.5 * temp_factor)

  snr_eff = snr_lin / (1.0 + snr_lin * ((rms_xpm**2) + (rms_th**2)))
  snr_db = 10.0 * np.log10(np.maximum(snr_eff, 1e-12))
  best_idx = int(np.argmax(snr_eff))
  req_db = required_snr_db(
      profile.qam_order, profile.fec_target_ber, profile.ber_floor
  )
  buf_ns = (profile.buffer_symbols / profile.symbol_rate_baud) * 1e9
  rate_gbps = profile.symbol_rate_baud * math.log2(profile.qam_order) * 2.0 / 1e9

  return {
      "opt_p_dbm": float(capped[best_idx]),
      "snr_db": float(snr_db[best_idx]),
      "margin_db": float(snr_db[best_idx]) - req_db,
      "buf_ns": buf_ns,
      "rate_gbps": rate_gbps,
  }


if __name__ == "__main__":
  sweep = np.linspace(-15.0, 22.0, 75)
  print("=== ITERATION 1: BASELINE SWEET SPOTS (DELTA_T = 15 K) ===")
  for code, prof in PROFILES.items():
    res = evaluate_baseline(prof, sweep, delta_t_k=15.0)
    print(
        f"{prof.name} | P={res['opt_p_dbm']:+.1f} dBm | "
        f"SNR={res['snr_db']:.2f} dB | Margin={res['margin_db']:+.2f} dB | "
        f"Rate={res['rate_gbps']:.0f} Gbps | Buf={res['buf_ns']:.2f} ns"
    )
