from dataclasses import dataclass, field
from typing import Any


REQUIRED_WOUND_FIELDS = (
    "wound_type",
    "location",
    "length_cm",
    "width_cm",
    "depth_cm",
    "drainage_amount",
)


@dataclass
class Evidence:
    coverage_active_mcb: bool | None = None
    wound_type: str | None = None
    stage: str | None = None
    location: str | None = None
    length_cm: float | None = None
    width_cm: float | None = None
    depth_cm: float | None = None
    drainage_amount: str | None = None
    diagnosis_evidence: list[str] = field(default_factory=list)
    note_evidence: list[str] = field(default_factory=list)
    assessment_evidence: list[str] = field(default_factory=list)
    missing_fields: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    confidence: float = 0.0
    llm_recommended: bool = False


@dataclass
class PatientResult:
    patient_id: str
    internal_patient_id: int
    name: str
    facility_id: int
    route: str
    recommendation: str
    reason: str
    evidence: Evidence
    raw: dict[str, Any]

