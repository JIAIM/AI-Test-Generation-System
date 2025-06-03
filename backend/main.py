from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.quiz import router as quiz_router
import os
import uvicorn

app = FastAPI()

# Налаштовуємо CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:4173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Підключаємо маршрути
app.include_router(quiz_router, prefix="/api")

# Запуск для Render
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)
