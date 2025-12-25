from pydantic import BaseModel, EmailStr, Field


# ---------- AUTH REQUESTS ----------

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=4)

    class Config:
        anystr_strip_whitespace = True   


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=4)

    class Config:
        anystr_strip_whitespace = True   

class RefreshRequest(BaseModel):
    refresh_token: str

    class Config:
        anystr_strip_whitespace = True   


class LogoutRequest(BaseModel):
    refresh_token: str

    class Config:
        anystr_strip_whitespace = True   


# ---------- AUTH RESPONSES ----------

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
