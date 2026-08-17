from fastapi import Depends
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from database import Base
from database import engine
from database import get_db

from models import MedicalStaff

from password import hash_password
from password import verify_password

from jwt_auth import create_access_token
from jwt_auth import decode_access_token

from schemas import LoginRequest
from schemas import PrescriptionRequest
from schemas import RegisterRequest


Base.metadata.create_all(bind=engine)

app = FastAPI()

security = HTTPBearer()


@app.post("/api/v1/medical/register")
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):
    staff = db.query(MedicalStaff).filter(
        MedicalStaff.username == data.username
    ).first()

    if staff:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    hashed_password = hash_password(data.password)

    new_staff = MedicalStaff(
        username=data.username,
        hashed_password=hashed_password,
        role=data.role
    )

    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)

    return {
        "message": "Register successfully"
    }


@app.post("/api/v1/medical/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    staff = db.query(MedicalStaff).filter(
        MedicalStaff.username == data.username
    ).first()

    if staff is None:
        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    password_correct = verify_password(
        data.password,
        staff.hashed_password
    )

    if not password_correct:
        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    token = create_access_token(
        staff.username,
        staff.role
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = decode_access_token(token)

        username = payload.get("sub")
        role = payload.get("role")

        if username is None or role is None:
            raise HTTPException(
                status_code=401,
                detail="Token không hợp lệ"
            )

        return {
            "username": username,
            "role": role
        }

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Token đã hết hạn"
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Token không hợp lệ"
        )


@app.post("/api/v1/prescriptions")
def create_prescription(
    data: PrescriptionRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "doctor":
        raise HTTPException(
            status_code=403,
            detail="Bạn không có quyền tạo đơn thuốc"
        )

    return {
        "message": "Tạo đơn thuốc thành công",
        "doctor": current_user["username"],
        "patient_name": data.patient_name,
        "medicine": data.medicine,
        "quantity": data.quantity
    }


@app.get("/api/v1/prescriptions/view")
def view_prescriptions(
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "Bạn được phép xem đơn thuốc",
        "username": current_user["username"],
        "role": current_user["role"]
    }