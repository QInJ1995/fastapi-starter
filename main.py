import uvicorn

from app.config.setting import settings

if __name__ == "__main__":
    uvicorn.run(
        "app:create_app",
        factory=True,
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
