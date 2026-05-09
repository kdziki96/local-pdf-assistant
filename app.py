from contextlib import asynccontextmanager

from fastapi import FastAPI

from pdf_rag.services.vector_store import close_qdrant
from pdf_rag.web.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    close_qdrant()


app = FastAPI(
    title="PDF Knowledge Assistant",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
