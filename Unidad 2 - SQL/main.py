# -*- coding: utf-8 -*-
"""
Mini-proyecto 1 — API de Citas Médicas
======================================
Un CRUD clásico de citas médicas usando listas en memoria (sin base de datos).

Objetivos de aprendizaje:
  - Rutas GET y POST con FastAPI
  - Modelos Pydantic para validar los datos de entrada
  - Path parameters (/citas/{cita_id}) y query parameters (?doctor=...)
  - Códigos de estado HTTP correctos (200, 201, 404)

Cómo ejecutarlo (en Codespaces o local):
    pip install -r requirements.txt
    uvicorn main:app --reload
Luego abre http://127.0.0.1:8000/docs para probar la API desde Swagger UI.
"""

from datetime import date, time
from typing import Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(
    title="API de Citas Médicas",
    description="Mini-proyecto del curso FastAPI — CRUD de citas en memoria.",
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# Modelos Pydantic
# ---------------------------------------------------------------------------
class Cita(BaseModel):
    """Representa una cita médica tal como se almacena (con id)."""

    id: int = Field(description="Identificador único de la cita")
    paciente: str = Field(min_length=3, description="Nombre del paciente")
    doctor: str = Field(description="Doctor asignado")
    especialidad: str = Field(description="Especialidad médica")
    fecha: date = Field(description="Fecha de la cita (YYYY-MM-DD)")
    hora: time = Field(description="Hora de la cita (HH:MM)")
    confirmada: bool = Field(default=False, description="Si la cita está confirmada")


class CitaEntrada(BaseModel):
    """Datos que el usuario envía al crear una cita (sin id: lo genera la API)."""

    paciente: str = Field(min_length=3)
    doctor: str
    especialidad: str
    fecha: date
    hora: time


# ---------------------------------------------------------------------------
# "Base de datos" en memoria
# ---------------------------------------------------------------------------
_citas: list[Cita] = [
    Cita(id=1, paciente="Ana Pérez", doctor="Dra. Soto", especialidad="Cardiología",
         fecha=date(2026, 12, 10), hora=time(9, 0), confirmada=True),
    Cita(id=2, paciente="Luis Rojas", doctor="Dr. Vera", especialidad="Pediatría",
         fecha=date(2026, 12, 11), hora=time(10, 30), confirmada=False),
    Cita(id=3, paciente="Carla Muñoz", doctor="Dra. Soto", especialidad="Cardiología",
         fecha=date(2026, 12, 12), hora=time(15, 0), confirmada=True),
]


def _siguiente_id() -> int:
    """Devuelve el id correlativo para la próxima cita."""
    return max((c.id for c in _citas), default=0) + 1


# ---------------------------------------------------------------------------
# Rutas (endpoints)
# ---------------------------------------------------------------------------
@app.get("/", tags=["Info"])
def raiz():
    """Mensaje de bienvenida: confirma que la API está viva."""
    return {"mensaje": "API de Citas Médicas", "docs": "/docs"}


@app.get("/citas", response_model=list[Cita], tags=["Citas"])
def listar_citas(
    doctor: Optional[str] = None,
    especialidad: Optional[str] = None,
):
    """Lista todas las citas.

    Filtros opcionales por query parameter:
      - /citas?doctor=Dra. Soto
      - /citas?especialidad=Cardiología
    """
    resultado = _citas
    if doctor:
        resultado = [c for c in resultado if doctor.lower() in c.doctor.lower()]
    if especialidad:
        resultado = [c for c in resultado if especialidad.lower() in c.especialidad.lower()]
    return resultado


@app.get("/citas/{cita_id}", response_model=Cita, tags=["Citas"])
def obtener_cita(cita_id: int):
    """Devuelve una cita por su id. Error 404 si no existe."""
    for cita in _citas:
        if cita.id == cita_id:
            return cita
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No existe la cita con id {cita_id}",
    )


@app.post("/citas", response_model=Cita, status_code=status.HTTP_201_CREATED, tags=["Citas"])
def crear_cita(cita: CitaEntrada):
    """Crea una nueva cita. Pydantic valida automáticamente los datos."""
    nueva = Cita(id=_siguiente_id(), **cita.model_dump())
    _citas.append(nueva)
    return nueva


@app.delete("/citas/{cita_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Citas"])
def eliminar_cita(cita_id: int):
    """Elimina una cita por su id. Error 404 si no existe."""
    for i, cita in enumerate(_citas):
        if cita.id == cita_id:
            _citas.pop(i)
            return None
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No existe la cita con id {cita_id}",
    )


# ---------------------------------------------------------------------------
# EJERCICIOS (resuélvelos tú — las respuestas están en el README.md)
# ---------------------------------------------------------------------------
# 1. Agrega un endpoint PUT /citas/{cita_id} que reemplace los datos de una
#    cita existente (recibe CitaEntrada y devuelve la cita actualizada).
#
# 2. Agrega un endpoint GET /citas/confirmadas que devuelva solo las citas
#    con confirmada=True. ¡Cuidado con el orden de las rutas!
#
# 3. Agrega un endpoint GET /estadisticas que devuelva:
#    {"total": N, "confirmadas": M}