from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "AI Tech Consultant Knowledge Brain is running!"}