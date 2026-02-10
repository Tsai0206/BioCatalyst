"""
Agent Alpha: Data Scientist
Processes physiological signals using scipy and extracts clinical features.
Uses Tier 1 model (Claude Sonnet) for fast execution.
"""

import pandas as pd
import numpy as np
from scipy.signal import find_peaks, butter, filtfilt
from typing import Dict, TypedDict
from datetime import datetime


class OverallState(TypedDict):
    """State schema for the Catalyst workflow"""
    session_id: str
    file_path: str
    iteration_count: int
    input_data_hash: str
    features: Dict
    compliance_risks: list
    reflection_history: list
    current_stage: str
    verification_status: str
    design_inputs: Dict  # Parameters from Sigma feedback
    metadata: Dict
    error_message: str


def agent_alpha_node(state: OverallState) -> Dict:
    """
    Agent Alpha Node: Signal Processing & Feature Extraction
    Uses scipy.signal for deterministic computation.
    
    Follows tiered-compute-strategy: Uses fast model (Sonnet) for:
    - Data validation
    - Signal processing parameter selection
    - Feature extraction logging
    """
    try:
        # 1. Data Integrity Check (FDA 21 CFR Part 11 requirement)
        df = pd.read_csv(state['file_path'])
        
        # Validate required columns
        required_cols = {'acc_x', 'acc_y', 'acc_z'}
        if not required_cols.issubset(df.columns):
            raise ValueError(
                f"CSV missing required accelerometer columns. "
                f"Found: {df.columns.tolist()}, Required: {list(required_cols)}"
            )
        
        # Check for nulls/NaNs (Data Integrity Check)
        if df[list(required_cols)].isnull().any().any():
            null_counts = df[list(required_cols)].isnull().sum()
            raise ValueError(
                f"Data integrity violation: Found null values. {null_counts.to_dict()}"
            )
        
        # 2. Extract Sampling Rate (dynamic, not hardcoded)
        fs = state.get('metadata', {}).get('sampling_rate', 100)
        
        # Calculate acceleration magnitude
        accel_mag = np.sqrt(
            df['acc_x']**2 + df['acc_y']**2 + df['acc_z']**2
        )
        
        # 3. Signal Preprocessing
        # Get filter parameters (from Sigma feedback loop or defaults)
        cutoff = state.get('design_inputs', {}).get('filter_cutoff', 20)
        filter_order = state.get('design_inputs', {}).get('filter_order', 4)
        
        # Apply Butterworth low-pass filter
        b, a = butter(filter_order, cutoff, fs=fs, btype='low')
        filtered_sig = filtfilt(b, a, accel_mag)
        
        # 4. Feature Extraction: Gait Cycle Detection
        # Dynamic thresholds from design inputs
        min_height = state.get('design_inputs', {}).get('peak_height', 1.2)
        min_distance = state.get('design_inputs', {}).get('peak_distance', 50)
        
        peaks, properties = find_peaks(
            filtered_sig,
            height=min_height,
            distance=min_distance
        )
        
        step_count = len(peaks)
        rms_val = np.sqrt(np.mean(filtered_sig**2))
        
        # Calculate signal energy loss (for Sigma audit)
        original_rms = np.sqrt(np.mean(accel_mag**2))
        signal_loss_pct = ((original_rms - rms_val) / original_rms) * 100
        
        # 5. Update State with Features
        new_features = {
            "rms_magnitude": float(rms_val),
            "step_count": int(step_count),
            "signal_loss_percent": float(signal_loss_pct),
            "processing_params": {
                "filter_type": "butterworth_lowpass",
                "cutoff_hz": cutoff,
                "order": filter_order,
                "sampling_rate": fs
            }
        }
        
        # Add reflection log entry
        reflection_entry = {
            "agent_id": "Alpha",
            "timestamp": datetime.utcnow().isoformat(),
            "content": f"Processed signal with {cutoff}Hz filter. Detected {step_count} steps. Signal loss: {signal_loss_pct:.2f}%",
            "context_hash": state['input_data_hash']
        }
        
        return {
            **state,
            "features": new_features,
            "current_stage": "feature_extraction",
            "reflection_history": state['reflection_history'] + [reflection_entry]
        }
        
    except Exception as e:
        error_entry = {
            "agent_id": "Alpha",
            "timestamp": datetime.utcnow().isoformat(),
            "content": f"ERROR: {str(e)}",
            "context_hash": state['input_data_hash']
        }
        
        return {
            **state,
            "current_stage": "error",
            "error_message": str(e),
            "reflection_history": state['reflection_history'] + [error_entry]
        }
