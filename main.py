from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from housing_database import SessionLocal, engine, Base
from datetime import datetime
from security import hash_password, verify_password
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import text
import models
import secrets


# create tables
print("Tables registered:", models.Base.metadata.tables.keys())
models.Base.metadata.create_all(bind=engine)


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for now (later restrict)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = "postgresql://postgres:1234@localhost:5432/housing_system_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
    )

Base = declarative_base()
# ---------------- DB CONNECTION ----------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- ROOT ----------------
@app.get("/")
def read_root():
    return {"message": "Backend running"}

# ---------------- APPLICANTS ----------------

class ApplicantCreate(BaseModel):
    first_name: str
    last_name: str
    national_id: str
    email: str
    phone_number: str
    gender: str
    county: str
    date_of_birth: str
    password: str
    is_disabled: bool
    is_single_parent: bool

@app.post("/applicants/")
def create_applicant(data: ApplicantCreate, db: Session = Depends(get_db)):
    try:
        print("Incoming data:", data)

        # Convert date
        dob = datetime.strptime(data.date_of_birth, "%Y-%m-%d")

        # Calculate age
        today = datetime.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

        
        password_hash = hash_password(data.password) 

        new_applicant = models.Applicant(
            first_name=data.first_name,
            last_name=data.last_name,
            national_id=data.national_id,
            email=data.email,
            phone_number=data.phone_number,
            gender=data.gender,
            county=data.county,
            date_of_birth=dob,
            age=age,
            is_disabled=data.is_disabled,
            is_single_parent=data.is_single_parent,
            password_hash=password_hash,
        )

        db.add(new_applicant)
        db.commit()
        db.refresh(new_applicant)

        print("SUCCESS INSERT")

        return new_applicant

    except Exception as e:
        print("ERROR OCCURRED:", str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/applicants/")
def get_applicants(db: Session = Depends(get_db)):
    count = db.execute(text("SELECT COUNT(*) FROM applicants")).fetchall()
    print("ROW COUNT IN APP:", count)

    return db.query(models.Applicant).all()


# ---------------- LOGIN ----------------

from auth import create_token

class LoginData(BaseModel):
    email: str
    password: str


from auth import create_token

@app.post("/login/")
def login(data: LoginData, db: Session = Depends(get_db)):

    print("LOGIN ATTEMPT:", data.email)

    # -------------------- APPLICANT LOGIN --------------------
    applicant = db.query(models.Applicant).filter(
        models.Applicant.email == data.email.strip()
    ).first()

    if applicant:
        if not verify_password(data.password, applicant.password_hash):
            raise HTTPException(status_code=401, detail="Invalid password")

        token = create_token({
            "email": applicant.email,
            "role": "user"
        })

        return {
            "message": "Login successful",
            "token": token,
            "role": "user",
            "user_id": applicant.applicant_id,
            "name": applicant.first_name
        }

    # -------------------- ADMIN LOGIN --------------------
    admin = db.query(models.UserAdmin).filter(
        models.UserAdmin.email == data.email.strip()
    ).first()

    if admin:
        if not verify_password(data.password, admin.password):
            raise HTTPException(status_code=401, detail="Invalid password")

        token = create_token({
            "email": admin.email,
            "role": "admin"
        })

        return {
            "message": "Admin login successful",
            "token": token,
            "role": "admin",
            "name": admin.username
        }

    # -------------------- NOT FOUND --------------------
    raise HTTPException(status_code=404, detail="User not found")

# ---------------- LOGIC ----------------
def get_income_level(monthly_income):
    if monthly_income < 20000:
        return "Low"
    elif monthly_income < 50000:
        return "Medium"
    else:
        return "High"


def calculate_score(monthly_income, family_size,  applicant):
    score = 0

    # Income
    if monthly_income < 20000:
        score += 50
    elif monthly_income < 50000:
        score += 30
    else:
        score += 10

    # Family size
    score += family_size * 5

    # Special priority
    if applicant.is_disabled == "Yes":
        score += 40

    if applicant.is_single_parent == "Yes":
        score += 30

    if applicant.age >= 60:
        score += 35

    return score


def is_affordable(monthly_income, house_price):
    return house_price <= (monthly_income * 0.3)


# ---------------- APPLICATION ----------------

class ApplicationCreate(BaseModel):
    applicant_id: int
    housing_type: str
    monthly_income: float
    family_size: int


@app.post("/applications/")
def create_application(data: ApplicationCreate, db: Session = Depends(get_db)):

    applicant_id = data.applicant_id
    housing_type = data.housing_type
    monthly_income = data.monthly_income
    family_size = data.family_size
    # prevent duplicate

    existing = db.query(models.Application).filter(
        models.Application.applicant_id == applicant_id,
        models.Application.status == "Pending"
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="You already applied")
    # get applicant
    applicant = db.query(models.Applicant).filter(
        models.Applicant.applicant_id == applicant_id
    ).first()

    if not applicant:
        raise HTTPException(status_code=404, detail="Applicant not found")

    income_level = get_income_level(monthly_income)
    score = calculate_score(monthly_income, family_size, applicant)

    new_application = models.Application(
        applicant_id=applicant_id,
        housing_type=housing_type,
        monthly_income=monthly_income,
        income_level=income_level,
        family_size=family_size,
        score=score,
        status="Pending"
    )

    db.add(new_application)
    db.commit()
    db.refresh(new_application)

    print("SUCCESS - Application created with ID:", 
          new_application.application_id)

    return {
        "message": "Application submitted successfully",
         "application_id": new_application.application_id,
         "score": score,
         "income_level": income_level
    }


@app.get("/applications/")
def get_applications(db: Session = Depends(get_db)):
    return db.query(models.Application).all()

@app.get("/applications/user/{applicant_id}")
def get_user_applications(applicant_id: int, db: Session = Depends(get_db)):
    applications = db.query(models.Application).filter(
        models.Application.applicant_id == applicant_id
    ).all()

    return applications

@app.get("/applications/ranked/")
def get_ranked_applications(db: Session = Depends(get_db)):
    applications = db.query(models.Application).filter(
        models.Application.status == "Pending"
    ).order_by(models.Application.score.desc()).all()

    return applications

@app.put("/applications/{application_id}/status/")
def update_application_status(
    application_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    app_obj = db.query(models.Application).filter(
        models.Application.application_id == application_id
    ).first()

    if not app_obj:
        raise HTTPException(status_code=404, detail="Application not found")

    if status not in ["Approved", "Rejected", "Pending", "Waiting"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    app_obj.status = status
    db.commit()

    return {"message": f"Application updated to {status}"}

# ---------------- HOUSES ----------------
@app.post("/houses/")
def create_house(house_type: str, location: str, price: float, db: Session = Depends(get_db)):
    house = models.House(
        house_type=house_type,
        location=location,
        price=price
    )

    db.add(house)
    db.commit()
    db.refresh(house)

    return house


@app.get("/houses/")
def get_houses(db: Session = Depends(get_db)):
    return db.query(models.House).all()


# ---------------- ALLOCATION ----------------
@app.post("/allocate/")
def allocate_houses(db: Session = Depends(get_db)):

    applications = db.query(models.Application).filter(
        models.Application.status == "Pending"
    ).order_by(models.Application.score.desc()).all()

    allocated_count = 0
    waiting = 0

    for app_obj in applications:

        houses = db.query(models.House).filter(
            models.House.house_type == app_obj.housing_type,
            models.House.is_allocated == "False"
        ).all()

        allocated = False

        for house in houses:
            if is_affordable(app_obj.monthly_income, house.price):
                app_obj.house_id = house.house_id
                app_obj.status = "Approved"
                house.is_allocated = "True"

                allocated = True
                allocated_count += 1
                break

        if not allocated:
            app_obj.status = "Waiting"
            waiting += 1

    db.commit()

    return {
        "message": "Allocation complete",
        "allocated": allocated_count,
        "waiting": waiting
    
    }

@app.get("/applications/ranked/")
def get_ranked_applications(db: Session = Depends(get_db)):
    applications = db.query(models.Application).filter(
        models.Application.status == "Pending"
    ).order_by(models.Application.score.desc()).all()

    return applications

# -------------------------# ADMIN CHECK# -------------------------def get_current_admin(token: str):    user = decode_token(token)    if not user or user.role != "admin":        raise HTTPException(status_code=403, detail="Not authorized")    return user# -------------------------# GET ALL APPLICATIONS# -------------------------@app.get("/admin/applications", response_model=List[schemas.ApplicationResponse])def get_all_applications(    token: str = Depends(oauth2_scheme),    db: Session = Depends(get_db)):    get_current_admin(token)    return db.query(models.Application).all()# -------------------------# GET ONE APPLICATION# -------------------------@app.get("/admin/applications/{application_id}", response_model=schemas.ApplicationResponse)def get_application(    application_id: int,    token: str = Depends(oauth2_scheme),    db: Session = Depends(get_db)):    get_current_admin(token)    application = db.query(models.Application).filter(        models.Application.application_id == application_id    ).first()    if not application:        raise HTTPException(status_code=404, detail="Application not found")    return application# -------------------------# UPDATE STATUS# -------------------------@app.put("/admin/applications/{application_id}")def update_application_status(    application_id: int,    request: schemas.UpdateStatusRequest,    token: str = Depends(oauth2_scheme),    db: Session = Depends(get_db)):    get_current_admin(token)    application = db.query(models.Application).filter(        models.Application.application_id == application_id    ).first()    if not application:        raise HTTPException(status_code=404, detail="Application not found")    valid_status = ["Approved", "Rejected", "Pending", "Under Review"]    if request.status not in valid_status:        raise HTTPException(status_code=400, detail="Invalid status")    application.status = request.status    application.remarks = request.remarks    db.commit()    db.refresh(application)    return {"message": "Status updated successfully"}
# ================= ADMIN AUTH =================
from fastapi.security import OAuth2PasswordBearer
from typing import List
import schemas
from auth import decode_token  # make sure this exists

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_current_admin(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    user_data = decode_token(token)

    if not user_data:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(models.UserAdmin).filter(
        models.UserAdmin.email == user_data["email"]
    ).first()

    if not user or not user.is_admin:
        raise HTTPException(status_code=403, detail="Admins only")

    return user


# ================= ADMIN ROUTES =================

# 🔹 Get all applications
@app.get("/admin/applications")
def get_all_applications(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    return db.query(models.Application).all()


# 🔹 Get one application
@app.get("/admin/applications/{application_id}")
def get_application(application_id: int, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    application = db.query(models.Application).filter(
        models.Application.application_id == application_id
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    return application


# 🔹 Update application status
class UpdateStatusRequest(BaseModel):
    status: str
    remarks: str = None


@app.put("/admin/applications/{application_id}")
def update_application_status(
    application_id: int,
    request: UpdateStatusRequest,
    admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    application = db.query(models.Application).filter(
        models.Application.application_id == application_id
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    valid_status = ["Approved", "Rejected", "Pending", "Waiting"]

    if request.status not in valid_status:
        raise HTTPException(status_code=400, detail="Invalid status")

    application.status = request.status
    application.remarks = request.remarks

    db.commit()
    db.refresh(application)

    return {"message": "Status updated successfully"}

class AdminCreate(BaseModel):
    username: str
    email: str
    password: str

@app.post("/create-admin/")
def create_admin(data: AdminCreate, db: Session = Depends(get_db)):
    hashed_password = hash_password(data.password)

    admin = models.UserAdmin(
        username=data.username,
        email=data.email,
        password=hashed_password,
        is_admin=True
    )

    db.add(admin)
    db.commit()
    db.refresh(admin)

    return {"message": "Admin created successfully"}