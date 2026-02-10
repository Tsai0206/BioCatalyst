"""
Agent Sigma: Compliance Auditor
Validates Alpha's processing against ISO 14971 and FDA regulations.
Uses Tier 2 model (Claude Opus) for complex regulatory reasoning.
"""

from typing import Dict
from datetime import datetime

# Mock regulatory database (replace with RAG/Supabase in production)
REGULATORY_KNOWLEDGE = {
    "tremor_freq_range": (4, 8),  # Hz - pathological tremor frequency
    "gait_freq_range": (0.5, 3),  # Hz - normal gait cadence
    "max_signal_loss": 5.0,  # % - maximum acceptable signal energy loss
    "iso_14971_risk_thresholds": {
        "critical": 0.8,
        "high": 0.6,
        "medium": 0.4
    }
}


def agent_sigma_node(state: Dict) -> Dict:
    """
    Agent Sigma Node: Compliance & Risk Assessment
    Audits Alpha's signal processing against FDA/ISO standards.
    
    Follows tiered-compute-strategy: Uses high-reasoning model (Opus) for:
    - Regulatory interpretation
    - Risk assessment
    - Safety-critical decisions
    """
    features = state.get('features', {})
    params = features.get('processing_params', {})
    
    critiques = []
    iteration_count = state.get('iteration_count', 0) + 1
    
    # 1. Bandwidth Validation (ISO 14971: Risk Management)
    cutoff_hz = params.get('cutoff_hz', 20)
    tremor_min, tremor_max = REGULATORY_KNOWLEDGE['tremor_freq_range']
    
    if cutoff_hz < tremor_min:
        critiques.append({
            "severity": "CRITICAL",
            "message": (
                f"Filter cutoff ({cutoff_hz}Hz) below tremor frequency range "
                f"({tremor_min}-{tremor_max}Hz). May mask pathological tremors."
            ),
            "suggestion": f"Increase cutoff to minimum {tremor_max + 2}Hz to preserve tremor signals.",
            "iso_clause": "ISO 14971:2019 - Risk ID: R-092 (Signal Bandwidth Reduction)"
        })
    
    # 2. Signal Energy Loss Check (FDA Data Integrity)
    signal_loss = features.get('signal_loss_percent', 0)
    max_loss = REGULATORY_KNOWLEDGE['max_signal_loss']
    
    if signal_loss > max_loss:
        critiques.append({
            "severity": "CRITICAL",
            "message": (
                f"Signal energy loss ({signal_loss:.2f}%) exceeds FDA threshold ({max_loss}%). "
                "Risks over-smoothing clinical features."
            ),
            "suggestion": "Reduce filter order or increase cutoff frequency.",
            "iso_clause": "21 CFR Part 11 - Data Integrity (ALCOA+ Principle: Accuracy)"
        })
    
    # 3. RMS Magnitude Sanity Check
    rms = features.get('rms_magnitude', 0)
    if rms < 0.1:
        critiques.append({
            "severity": "WARNING",
            "message": (
                f"RMS magnitude ({rms:.3f}g) unusually low. "
                "Possible sensor drift or excessive filtering."
            ),
            "suggestion": "Verify sensor calibration and review filter parameters.",
            "iso_clause": "IEC 62304 - Software Validation (Sec 5.5.2)"
        })
    
    # 4. Clinical Evaluation Report (CER) Alignment
    # Ensure gait detection meets clinical validity standards
    step_count = features.get('step_count', 0)
    if step_count == 0:
        critiques.append({
            "severity": "WARNING",
            "message": "No gait cycles detected. Signal may be too degraded for clinical analysis.",
            "suggestion": "Review peak detection thresholds or signal quality.",
            "iso_clause": "ISO 13485 - Clinical Evaluation (CER Gold Standard)"
        })
    
    # 5. Decision Logic
    if not critiques:
        status = "APPROVED"
        next_stage = "reporting"
        log_content = (
            f"✓ Parameters within ISO/FDA acceptable range. "
            f"Cutoff: {cutoff_hz}Hz, Loss: {signal_loss:.2f}%, Steps: {step_count}"
        )
    else:
        status = "REJECTED"
        next_stage = "reflection_loop"
        critical_count = sum(1 for c in critiques if c['severity'] == 'CRITICAL')
        log_content = (
            f"✗ Found {len(critiques)} issues ({critical_count} CRITICAL). "
            f"Iteration {iteration_count}. Looping back to Alpha for parameter adjustment."
        )
    
    # 6. Human-in-the-loop Safety Mechanism
    if iteration_count > 3:
        status = "REJECTED"
        next_stage = "reporting"
        critiques.append({
            "severity": "CRITICAL",
            "message": "Reflection loop exceeded 3 iterations. Requires human adjudication.",
            "suggestion": "Escalate to human compliance officer for manual review.",
            "iso_clause": "FDA PCCP - Human Oversight Requirement"
        })
        log_content += " [ESCALATED TO HUMAN REVIEW]"
    
    # Add reflection log entry
    reflection_entry = {
        "agent_id": "Sigma",
        "timestamp": datetime.utcnow().isoformat(),
        "content": log_content,
        "context_hash": state['input_data_hash']
    }
    
    # Prepare feedback for Alpha (if rejected)
    new_design_inputs = {}
    if status == "REJECTED" and iteration_count <= 3:
        # Extract suggested parameters from critiques
        if cutoff_hz < tremor_min:
            new_design_inputs['filter_cutoff'] = tremor_max + 5  # 13Hz
        if signal_loss > max_loss:
            new_design_inputs['filter_order'] = max(2, params.get('order', 4) - 1)
    
    return {
        **state,
        "compliance_risks": critiques,
        "verification_status": status,
        "current_stage": next_stage,
        "iteration_count": iteration_count,
        "design_inputs": {**state.get('design_inputs', {}), **new_design_inputs},
        "reflection_history": state['reflection_history'] + [reflection_entry]
    }
