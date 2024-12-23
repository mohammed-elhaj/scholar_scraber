from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class ScholarshipType(enum.Enum):
    BACHELOR = "Bachelor"
    MASTER = "Master"
    PHD = "PhD"
    CONFERENCE = "Conference"
    EXCHANGE = "Exchange"
    FELLOWSHIP = "Fellowship"
    INTERNSHIP = "Internship"
    ONLINE = "Online"

class Scholarship(Base):
    __tablename__ = 'scholarships'

    scholarship_id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    program_name = Column(String(255))
    post_date = Column(DateTime)
    author = Column(String(100))
    academic_year = Column(String(20))
    description = Column(Text)
    scholarships_available = Column(Integer)
    application_start = Column(DateTime)
    application_end = Column(DateTime)
    decision_date = Column(DateTime)
    program_start = Column(DateTime)
    submission_method = Column(String(50))
    application_link = Column(String(255))
    status = Column(String(50))
    type = Column(Enum(ScholarshipType))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    funding = relationship("ScholarshipFunding", back_populates="scholarship")
    locations = relationship("ProgramLocation", back_populates="scholarship")
    degree_levels = relationship("DegreeLevel", back_populates="scholarship")
    study_fields = relationship("StudyField", back_populates="scholarship")
    required_documents = relationship("RequiredDocument", back_populates="scholarship")
    benefits = relationship("Benefit", back_populates="scholarship")
    eligibility_criteria = relationship("EligibilityCriteria", back_populates="scholarship")
    contact_info = relationship("ContactInfo", back_populates="scholarship")

class ScholarshipFunding(Base):
    __tablename__ = 'scholarship_funding'

    funding_id = Column(Integer, primary_key=True)
    scholarship_id = Column(Integer, ForeignKey('scholarships.scholarship_id'))
    primary_funder = Column(String(255))
    funding_type = Column(String(100))
    amount = Column(Float)
    currency = Column(String(10))
    frequency = Column(String(50))
    coverage_details = Column(Text)

    scholarship = relationship("Scholarship", back_populates="funding")

class ProgramLocation(Base):
    __tablename__ = 'program_locations'

    location_id = Column(Integer, primary_key=True)
    scholarship_id = Column(Integer, ForeignKey('scholarships.scholarship_id'))
    country = Column(String(100))
    city = Column(String(100))
    institution = Column(String(255))
    is_host = Column(Boolean, default=False)
    campus_details = Column(Text)

    scholarship = relationship("Scholarship", back_populates="locations")

class DegreeLevel(Base):
    __tablename__ = 'degree_levels'

    level_id = Column(Integer, primary_key=True)
    scholarship_id = Column(Integer, ForeignKey('scholarships.scholarship_id'))
    level_name = Column(String(50))
    duration_years = Column(Integer)
    duration_semesters = Column(Integer)
    duration_details = Column(Text)
    degree_type = Column(String(100))
    awarding_institution = Column(String(255))

    scholarship = relationship("Scholarship", back_populates="degree_levels")

class StudyField(Base):
    __tablename__ = 'study_fields'

    field_id = Column(Integer, primary_key=True)
    scholarship_id = Column(Integer, ForeignKey('scholarships.scholarship_id'))
    subject_area = Column(String(255))
    specialization = Column(String(255))
    research_area = Column(String(255))
    restrictions = Column(Text)

    scholarship = relationship("Scholarship", back_populates="study_fields")

class RequiredDocument(Base):
    __tablename__ = 'required_documents'

    document_id = Column(Integer, primary_key=True)
    scholarship_id = Column(Integer, ForeignKey('scholarships.scholarship_id'))
    document_name = Column(String(255))
    document_type = Column(String(100))
    is_mandatory = Column(Boolean, default=True)
    special_instructions = Column(Text)
    degree_level = Column(String(50))

    scholarship = relationship("Scholarship", back_populates="required_documents")

class Benefit(Base):
    __tablename__ = 'benefits'

    benefit_id = Column(Integer, primary_key=True)
    scholarship_id = Column(Integer, ForeignKey('scholarships.scholarship_id'))
    benefit_type = Column(String(100))
    amount = Column(Float)
    currency = Column(String(10))
    frequency = Column(String(50))
    coverage_details = Column(Text)
    eligibility_conditions = Column(Text)

    scholarship = relationship("Scholarship", back_populates="benefits")

class EligibilityCriteria(Base):
    __tablename__ = 'eligibility_criteria'

    criteria_id = Column(Integer, primary_key=True)
    scholarship_id = Column(Integer, ForeignKey('scholarships.scholarship_id'))
    criteria_type = Column(String(100))
    requirement = Column(String(255))
    details = Column(Text)
    minimum_value = Column(String(100))
    maximum_value = Column(String(100))
    is_mandatory = Column(Boolean, default=True)

    scholarship = relationship("Scholarship", back_populates="eligibility_criteria")

class ContactInfo(Base):
    __tablename__ = 'contact_info'

    contact_id = Column(Integer, primary_key=True)
    scholarship_id = Column(Integer, ForeignKey('scholarships.scholarship_id'))
    department = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    website = Column(String(255))
    office_hours = Column(String(255))
    contact_type = Column(String(50))
    social_media_links = Column(Text)

    scholarship = relationship("Scholarship", back_populates="contact_info")

# Database initialization function
def init_db():
    engine = create_engine('sqlite:///scholarships.db', echo=True)
    Base.metadata.create_all(engine)
    return engine