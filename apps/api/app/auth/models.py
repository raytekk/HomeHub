from pydantic import BaseModel, Field

from app.users.models import UserProfile


class BootstrapAdminRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    display_name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=12)
    can_access_cameras: bool = True


class BootstrapAdminResponse(BaseModel):
    user: UserProfile
    otp_secret: str
    otp_provisioning_uri: str
    otp_qr_data_uri: str


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    otp_required: bool = True
    challenge_token: str


class OtpRequest(BaseModel):
    challenge_token: str
    code: str = Field(min_length=6, max_length=8)


class OtpResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfile
