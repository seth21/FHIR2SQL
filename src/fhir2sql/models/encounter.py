from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fhir2sql.database import Base
from fhir2sql.models.patient import Patient


class Encounter(Base):
    __tablename__ = "encounters"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    patient_id: Mapped[str] = mapped_column(String(64), ForeignKey("patients.id"), nullable=False)
    identifier: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    class_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    class_display: Mapped[str | None] = mapped_column(String(255), nullable=True)
    period_start: Mapped[str | None] = mapped_column(String(50), nullable=True)
    period_end: Mapped[str | None] = mapped_column(String(50), nullable=True)

    patient: Mapped["Patient"] = relationship(back_populates="encounters")
    conditions: Mapped[list["Condition"]] = relationship(back_populates="encounter")
    observations: Mapped[list["Observation"]] = relationship(back_populates="encounter")
    medication_requests: Mapped[list["MedicationRequest"]] = relationship(back_populates="encounter")
    procedures: Mapped[list["Procedure"]] = relationship(back_populates="encounter")
