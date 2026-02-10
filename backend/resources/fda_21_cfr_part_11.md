# 21 CFR Part 11: Electronic Records & Signatures

## ALCOA+ Principles

| Principle | Requirement | Implementation |
|-----------|-------------|----------------|
| **Attributable** | Who created/modified the record? | Log `operator_id`, `timestamp` in all functions |
| **Legible** | Can the record be read? | Use structured JSON, not binary |
| **Contemporaneous** | Created at time of activity? | Auto-timestamp with `datetime.utcnow()` |
| **Original** | Is this the first recording? | Store raw data separately, never overwrite |
| **Accurate** | Free from errors? | Hash original data, validate NaN/null |
| **Complete** | All data captured? | Include metadata: sampling rate, sensor ID |
| **Consistent** | Same format across records? | Use Pydantic schemas for validation |
| **Enduring** | Preserved for lifecycle? | Immutable storage (Supabase, hash chain) |
| **Available** | Accessible for review? | API endpoints for audit trail retrieval |

## Code Implementation Checklist

```python
# ✅ Compliant Function Signature
def process_ecg_signal(
    data: pd.DataFrame,
    operator_id: str,  # Attributable
    timestamp: datetime,  # Contemporaneous
    session_id: str,  # Traceable
    metadata: Dict  # Complete
) -> Dict:
    """
    21 CFR Part 11 compliant ECG processing.
    Returns: Immutable audit trail entry
    """
    # Validate input (Accurate)
    if data.isnull().any().any():
        raise ValueError("NaN detected - Data Integrity violation")
    
    # Create immutable record (Original + Enduring)
    record = {
        "session_id": session_id,
        "operator_id": operator_id,
        "timestamp": timestamp.isoformat(),
        "input_hash": hashlib.sha256(data.to_json().encode()).hexdigest(),
        "metadata": metadata,
        "result": {...}  # Processing output
    }
    
    # Log to immutable storage (Available)
    audit_log.append(record)
    
    return record
```

## Reference
- FDA Guidance: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/part-11-electronic-records
