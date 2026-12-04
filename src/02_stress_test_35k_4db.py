import math
from typing import Dict
import numpy as np
from src.01_sweet_spot_benchmark import LinkProfile, PROFILES, ber_qam, effective_length_m, required_snr_db


def evaluate_stressed(
    profile: LinkProfile,
    p_grid_dbm: np.ndarray,
    delta_t_k: float = 35.0,
    extra_loss_db: float = 4.0,
) -> Dict[str, float]:
  capped = p_grid_dbm[p_grid_dbm <= profile.max_launch_power_dbm]
  if len(capped) == 0:
    capped = np.array([profile.max_launch_power_dbm])

  p_w = 10.0 ** ((capped - 30.0) / 10.0)
  loss_factor = 10.0 ** (extra_loss_db / 10.0)
  snr_lin = (p_w / loss_factor) / profile.linear_noise_w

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
  ber_vals = ber_qam(snr_eff, profile.qam_order, profile.ber_floor)

  best_idx = int(np.argmax(snr_eff))
  req_db = required_snr_db(
      profile.qam_order, profile.fec_target_ber, profile.ber_floor
  )

  return {
      "stress_p_dbm": float(capped[best_idx]),
      "snr_db": float(snr_db[best_idx]),
      "margin_db": float(snr_db[best_idx]) - req_db,
      "th_rms_rad": float(rms_th),
      "ber": float(ber_vals[best_idx]),
  }


if __name__ == "__main__":
  sweep = np.linspace(-15.0, 22.0, 75)
  print("=== ITERATION 2: OPEN-LOOP STRESS TEST (35 K DRIFT + 4.0 dB LOSS) ===")
  for _, prof in PROFILES.items():
    res = evaluate_stressed(prof, sweep, delta_t_k=35.0, extra_loss_db=4.0)
    print(
        f"{prof.name} | P={res['stress_p_dbm']:+.1f} dBm | "
        f"SNR={res['snr_db']:.2f} dB | Margin={res['margin_db']:+.2f} dB | "
        f"ThRMS={res['th_rms_rad']:.4f} rad | BER={res['ber']:.2e}"
    )
