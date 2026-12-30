from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def inicio():
    return{"Mensaje": "Hola, soy mi primera FastAPI"}

@app.get("/ventas")
def ventas():
    return[{"id": 1, "total" : 15000} , {"id": 2, "total" : 8200}]