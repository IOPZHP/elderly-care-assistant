from fastapi import FastAPI
from app.routers import medications

app = FastAPI()

app.include_router(medications.router)

@app.get("/")
def root():
    connected_message = dict(message="Elderly Care Assistant is running")
    return connected_message


        