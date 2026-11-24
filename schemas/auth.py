from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., examples=["alex@example.com"])
    password: str = Field(..., examples=["secret123"])


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT для заголовка Authorization: Bearer")
    token_type: str = Field("bearer", examples=["bearer"])


class ChangeEmailRequest(BaseModel):
    email: EmailStr


class ResendVerificationRequest(BaseModel):
    email: EmailStr
