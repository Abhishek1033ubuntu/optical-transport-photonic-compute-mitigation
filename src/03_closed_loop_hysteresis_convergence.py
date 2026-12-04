import math
from typing import Dict, List
import numpy as np
from src.01_sweet_spot_benchmark import LinkProfile, PROFILES, ber_qam, effective_length_m, required_snr_db


def simulate_hysteresis_convergence(
    profile: LinkProfile,
    num_frames: int = 25,
    delta_t_k: float = 35.0,
    extra_loss_db: float = 4.0,
    margin_low_db: float = 10.5,
    margin_high_db: float = 11.2,
    persistence_frames: int = 2,
    alpha_fec: float = 0.22,
    probe_period: int = 4,
    alpha_sound: float = 0.40,
    r_min: float = 0.2925,
) -> List[Dict[str, float]]:
  p_w = 10.0 ** ((profile.max_launch_power_dbm - 30.0) / 10.0)
  loss_factor = 10.0 ** (extra_loss_db / 10.0)
  snr_lin_base = (p_w / loss_factor) / profile.linear_noise_w

  gamma = (2.0 * math.pi * profile.n2_m2_per_w) / (
      profile.wavelength_m * profile.aeff_m2
  )
  l_eff = effective_length_m(profile)
  neighbors = max(profile.n_channels - 1, 1)
  rms_xpm_base = (
      profile.eta_unmix * gamma * p_w * l_eff * neighbors * profile.xpm_walkoff_coeff
  )
  temp_factor = max(abs(delta_t_k) / 10.0, 0.0)
  rms_th_base = profile.pilot_residual_rad * (0.5 + 0.5 * temp_factor)

  req_db = required_snr_db(
      profile.qam_order, profile.fec_target_ber, profile.ber_floor
  )
  frame_ns = (profile.buffer_symbols / profile.symbol_rate_baud) * 1e9

  r = 1.0
  fast_active = False
  below_streak = 0
  rows: List[Dict[str, float]] = []

  for frame in range(num_frames):
    var_phi = ((r * rms_xpm_base) ** 2) + ((r * rms_th_base) ** 2)
    snr_eff = snr_lin_base / (1.0 + snr_lin_base * var_phi)
    snr_db = float(10.0 * math.log10(max(snr_eff, 1e-12)))
    margin_db = snr_db - req_db
    ber_val = float(
        ber_qam(np.array([snr_eff]), profile.qam_order, profile.ber_floor)[0]
    )

    rows.append({
        "frame": float(frame),
        "time_ns": frame * frame_ns,
        "r_factor": r,
        "snr_db": snr_db,
        "margin_db": margin_db,
        "ber": ber_val,
    })

    # 2-frame persistence + 0.7 dB hysteresis deadband (10.5 dB / 11.2 dB)
    if margin_db < margin_low_db:
      below_streak += 1
      if below_streak >= persistence_frames:
        fast_active = True
    else:
      below_streak = 0
      if margin_db >= margin_high_db:
        fast_active = False

    if fast_active:
      r = max(r_min, r * (1.0 - alpha_fec))

    if frame > 0 and (frame % probe_period == 0):
      r = max(r_min, r * (1.0 - alpha_sound))

  return rows


if __name__ == "__main__":
  checkpoints = [0, 1, 2, 4, 8, 12, 16, 24]
  print("=== ITERATION 3: TUNED HYSTERESIS (10.5 / 11.2 dB, PROBE=4, PERSIST=2) ===")
  for _, prof in PROFILES.items():
    trace = simulate_hysteresis_convergence(prof, num_frames=25)
    print(f"\n--- {prof.name} ---")
    for idx in checkpoints:
      item = trace[idx]
      print(
          f"Frame {int(item['frame']):2d} ({item['time_ns']:6.2f} ns) | "
          f"r={item['r_factor']:.3f} | SNR={item['snr_db']:.2f} dB | "
          f"Margin={item['margin_db']:+.2f} dB | BER={item['ber']:.2e}"
      )
