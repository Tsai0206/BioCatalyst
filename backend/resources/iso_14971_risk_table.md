# ISO 14971:2019 Risk Management for Medical Devices

## 常見風險映射表 (Common Risk IDs)

| Risk ID | Hazard Description | Severity | Mitigation Strategy |
|---------|-------------------|----------|---------------------|
| **R-015** | False negative in fall detection | High | Implement stride variability CV > 5% threshold |
| **R-092** | Signal bandwidth reduction masking pathology | Critical | Ensure filter cutoff ≥ 5Hz (above tremor range) |
| **R-103** | Data integrity violation (signal modification) | Critical | Implement immutable audit trail per 21 CFR Part 11 |
| **R-127** | Sensor calibration drift | Medium | Daily calibration checks, log to audit trail |
| **R-201** | Over-smoothing removes clinical features | High | Validate ≥95% PSD retention in clinical bands |

## Section 7.4.2: Signal Processing Hazards

**Key Requirements**:
- Any signal modification MUST preserve clinically relevant features
- Frequency-domain analysis (PSD) is preferred over time-domain (RMS)
- Filter parameters must be justified and documented
- Risk of false negatives must be evaluated

**Reference**:
- ISO 14971:2019, Page 42, Section 7.4.2
- Download: https://www.iso.org/standard/72704.html

## Clinical Evaluation Report (CER) Alignment

When implementing signal processing, reference gold standards:
- **Gait Analysis**: 10-meter walk test (CER standard)
- **Tremor Detection**: 4-8Hz frequency band (Parkinson's biomarker)
- **Fall Risk**: Stride Time Variability > 5% CV (Hausdorff et al., 2001)
