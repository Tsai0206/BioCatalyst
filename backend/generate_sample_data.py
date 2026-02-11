"""
Generate synthetic gait data CSV files for testing.
Creates "normal" and "high_noise" versions.
"""

import numpy as np
import pandas as pd
from pathlib import Path

def generate_gait_csv(filename: str, noise_level: float = 0.3):
    """
    Generate synthetic accelerometer data simulating walking gait.
    
    Parameters:
    - filename: Output CSV path
    - noise_level: Gaussian noise amplitude (0.3 = normal, 1.5 = high noise)
    """
    # Simulation parameters
    duration = 10  # seconds
    fs = 100  # sampling rate (Hz)
    n_samples = duration * fs
    
    # Time vector
    t = np.linspace(0, duration, n_samples)
    
    # Simulate gait cycle (approx 1.1 Hz cadence)
    gait_freq = 1.1  # Hz
    
    # Z-axis: heel strikes (sharp peaks)
    acc_z = 1.0 + 0.5 * np.sin(2 * np.pi * gait_freq * t)
    heel_strikes = np.sin(2 * np.pi * gait_freq * t) > 0.95
    acc_z[heel_strikes] += 1.5  # Sharp impact
    
    # X-axis: forward/backward sway
    acc_x = 0.3 * np.sin(2 * np.pi * gait_freq * t + np.pi/4)
    
    # Y-axis: medial/lateral sway
    acc_y = 0.2 * np.cos(2 * np.pi * gait_freq * t)
    
    # Add noise
    acc_x += np.random.normal(0, noise_level, n_samples)
    acc_y += np.random.normal(0, noise_level, n_samples)
    acc_z += np.random.normal(0, noise_level, n_samples)
    
    # Add 50Hz mains hum (realistic artifact)
    mains_hum = 0.05 * np.sin(2 * np.pi * 50 * t)
    acc_z += mains_hum
    
    # Create DataFrame
    df = pd.DataFrame({
        'timestamp': t,
        'acc_x': acc_x,
        'acc_y': acc_y,
        'acc_z': acc_z
    })
    
    # Save to CSV
    df.to_csv(filename, index=False)
    print(f"✓ Generated {filename} ({len(df)} samples, {noise_level} noise)")


if __name__ == "__main__":
    # Determine data directory relative to this script
    base_dir = Path(__file__).parent
    data_dir = base_dir / "data"
    data_dir.mkdir(exist_ok=True)
    
    # Normal gait data
    generate_gait_csv(
        data_dir / "sample_gait_normal.csv",
        noise_level=0.3
    )
    
    # High noise version (to trigger Sigma warnings)
    generate_gait_csv(
        data_dir / "sample_gait_high_noise.csv",
        noise_level=1.5
    )
    
    print("\n✓ Sample data generated successfully!")
    print("  - sample_gait_normal.csv: Clean signal for baseline testing")
    print("  - sample_gait_high_noise.csv: Noisy signal to trigger Sigma critiques")
