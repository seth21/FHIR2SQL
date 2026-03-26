from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fhir2sql.database import Base
from fhir2sql.models.patient import Patient
from fhir2sql.models.encounter import Encounter


class MedicationRequest(Base):
    __tablename__ = "medication_requests"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    patient_id: Mapped[str] = mapped_column(String(64), ForeignKey("patients.id"), nullable=False)
    encounter_id: Mapped[str | None] = mapped_column(String(64), ForeignKey("encounters.id"), nullable=True)
    medication_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    medication_display: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    authored_on: Mapped[str | None] = mapped_column(String(50), nullable=True)
    intent: Mapped[str | None] = mapped_column(String(50), nullable=True)

    patient: Mapped["Patient"] = relationship(back_populates="medication_requests")
    encounter: Mapped["Encounter"] = relationship(back_populates="medication_requests")
