from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterIn(BaseModel):
    email: EmailStr                           # must look like an email
    password: str = Field(min_length=8)       # at least 8 characters

    @field_validator("password")
    @classmethod
    def not_too_long(cls, value):
        if len(value.encode()) > 72:          # bcrypt's limit
            raise ValueError("Password is too long")
        return value

class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(max_length=72)

class PasswordIn(BaseModel):
    old_password: str = Field(max_length=72)
    new_password: str = Field(min_length=8)

    @field_validator("new_password")
    @classmethod
    def not_too_long(cls, value):
        if len(value.encode()) > 72:
            raise ValueError("Password is too long")
        return value

class RecordIn(BaseModel):
    nickname: str = Field(min_length=1, max_length=30)
    phone: str = Field(pattern=r"^\+?\d{10,15}$")   # 10-15 digits
    lab_seat: str = Field(min_length=1, max_length=20)   # NEW
