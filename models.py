from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from housing_database import engine, Base

class Applicant(Base):
    __tablename__ = "applicants"

    applicant_id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    national_id = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone_number = Column(String, nullable=False)
    gender = Column(String)
    county = Column(String)
    date_of_birth = Column(Date)
    is_disabled = Column(Boolean, default=False)
    is_single_parent = Column(Boolean, default=False)
    age = Column(Integer)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    applications = relationship("Application", back_populates="applicant")


class Application(Base):
    __tablename__ = "applications"

    application_id = Column(Integer, primary_key=True, index=True)

    applicant_id = Column(Integer, ForeignKey("applicants.applicant_id"))
    house_id = Column(Integer, ForeignKey("houses.house_id"), nullable=True)

    application_date = Column(DateTime, default=datetime.utcnow)

    housing_type = Column(String)
    income_level = Column(String)
    monthly_income = Column(Float)

    family_size = Column(Integer)
    score = Column(Float)
    
    status = Column(String, default="Pending")

    applicant = relationship("Applicant", back_populates="applications")
    house = relationship("House", back_populates="applications")


class House(Base):
    __tablename__ = "houses"

    house_id = Column(Integer, primary_key=True, index=True)
    house_type = Column(String)
    location = Column(String)
    price = Column(Float)

    is_allocated = Column(Boolean, default=False)

    applications = relationship("Application", back_populates="house")

class UserAdmin(Base):
    __tablename__ = 'user_admin'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(255), nullable=False) # Store hashed passwords
    email = Column(String(100), nullable=False, unique=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)