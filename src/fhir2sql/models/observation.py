from sqlalchemy import String, ForeignKey, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fhir2sql.database import Base
from fhir2sql.models.patient import Patient
from fhir2sql.models.encounter import Encounter


class Observation(Base):
    __tablename__ = "observations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    patient_id: Mapped[str] = mapped_column(String(64), ForeignKey("patients.id"), nullable=False)
    encounter_id: Mapped[str | None] = mapped_column(String(64), ForeignKey("encounters.id"), nullable=True)
    code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    display: Mapped[str | None] = mapped_column(String(255), nullable=True)
    value_quantity: Mapped[float | None] = mapped_column(Float, nullable=True)
    value_unit: Mapped[str | None] = mapped_column(String(50), nullable=True)
    value_string: Mapped[str | None] = mapped_column(String(500), nullable=True)
    effective_date: Mapped[str | None] = mapped_column(String(50), nullable=True)
    status: Mapped[str | None] = mapped_column(String(50), nullable=True)

    patient: Mapped["Patient"] = relationship(back_populates="observations")
    encounter: Mapped["Encounter"] = relationship(back_populates="observations")
