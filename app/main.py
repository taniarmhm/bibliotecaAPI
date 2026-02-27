from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field
from typing import Literal
from datetime import datetime
from uuid import uuid4

app = FastAPI()

# ----------------------------
# MODELOS
# ----------------------------

class Usuario(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    correo: EmailStr

class Libro(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    autor: str
    año: int = Field(gt=1450, le=datetime.now().year)
    paginas: int = Field(gt=1)
    estado: Literal["disponible", "prestado"] = "disponible"

class Prestamo(BaseModel):
    libro: str
    usuario: Usuario

# ----------------------------
# BASE DE DATOS EN MEMORIA
# ----------------------------

libros = []
prestamos = {}

# ----------------------------
# ENDPOINTS
# ----------------------------

# Registrar libro
@app.post("/libros", status_code=201)
def registrar_libro(libro: Libro):

    for l in libros:
        if l["nombre"].lower() == libro.nombre.lower():
            raise HTTPException(status_code=400, detail="Libro ya registrado")

    libros.append(libro.model_dump())

    return {"mensaje": "Libro registrado correctamente"}


# Listar libros
@app.get("/libros")
def listar_libros():
    return libros


# Buscar libro
@app.get("/libros/{nombre}")
def buscar_libro(nombre: str):

    for libro in libros:
        if libro["nombre"].lower() == nombre.lower():
            return libro

    raise HTTPException(status_code=400, detail="Libro no encontrado")


# Registrar préstamo
@app.post("/prestamos", status_code=201)
def registrar_prestamo(prestamo: Prestamo):

    for libro in libros:

        if libro["nombre"].lower() == prestamo.libro.lower():

            if libro["estado"] == "prestado":
                raise HTTPException(status_code=409, detail="Libro ya prestado")

            libro["estado"] = "prestado"

            id_prestamo = str(uuid4())

            prestamos[id_prestamo] = prestamo.model_dump()

            return {
                "mensaje": "Préstamo registrado",
                "id": id_prestamo
            }

    raise HTTPException(status_code=400, detail="Libro no encontrado")


# Devolver libro
@app.put("/prestamos/{id}/devolver", status_code=200)
def devolver_libro(id: str):

    if id not in prestamos:
        raise HTTPException(status_code=409, detail="El registro de préstamo no existe")

    libro_nombre = prestamos[id]["libro"]

    for libro in libros:
        if libro["nombre"].lower() == libro_nombre.lower():
            libro["estado"] = "disponible"

    del prestamos[id]

    return {"mensaje": "Libro devuelto correctamente"}


# Eliminar préstamo
@app.delete("/prestamos/{id}", status_code=200)
def eliminar_prestamo(id: str):

    if id not in prestamos:
        raise HTTPException(status_code=409, detail="El registro de préstamo no existe")

    del prestamos[id]

    return {"mensaje": "Préstamo eliminado correctamente"}