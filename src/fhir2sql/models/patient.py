import uuid

from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fhir2sql.database import Base


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    identifier: Mapped[str | None] = mapped_column(String(255), nullable=True)
    family_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    given_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    birth_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    gender: Mapped[str | None] = mapped_column(String(20), nullable=True)
    address_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    encounters: Mapped[list["Encounter"]] = relationship(back_populates="patient", cascade="all, delete-orphan")
    conditions: Mapped[list["Condition"]] = relationship(back_populates="patient", cascade="all, delete-orphan")
    observations: Mapped[list["Observation"]] = relationship(back_populates="patient", cascade="all, delete-orphan")
    medication_requests: Mapped[list["MedicationRequest"]] = relationship(back_populates="patient", cascade="all, delete-orphan")
    allergy_intolerances: Mapped[list["AllergyIntolerance"]] = relationship(back_populates="patient", cascade="all, delete-orphan")
    procedures: Mapped[list["Procedure"]] = relationship(back_populates="patient", cascade="all, delete-orphan")

    @staticmethod
    def generate_id() -> str:
        return str(uuid.uuid4())
