from fastapi import FastAPI

app = FastAPI(
    title="Taste Twin API"
)

@app.get("/")
def home():
    return {
        "message": "Taste Twin API Running"
    }