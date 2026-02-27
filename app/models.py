from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Literal

class Usuario(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    correo: EmailStr

class Libro(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    autor: str
    anio: int
    paginas: int
    estado: Literal["disponible", "prestado"] = "disponible"

    @field_validator("anio")
    @classmethod
    def validar_anio(cls, v):
        if v <= 1450 or v > datetime.now().year:
            raise ValueError("Año inválido")
        return v