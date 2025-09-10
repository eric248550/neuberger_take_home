from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database import create_tables, get_database
from routers import funds, holdings, performance


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create database tables
    await create_tables()
    yield
    # Shutdown: Clean up resources if needed


app = FastAPI(
    title="Portfolio Monitoring Dashboard API",
    description="API for monitoring portfolio funds, holdings, and performance",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://localhost:3001", 
        "http://localhost:3002",
        "http://localhost:3003"
    ],  # React dev server (multiple ports)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(funds.router, prefix="/api/funds", tags=["funds"])
app.include_router(holdings.router, prefix="/api/holdings", tags=["holdings"])
app.include_router(performance.router, prefix="/api/performance", tags=["performance"])


@app.get("/")
async def root():
    return {"message": "Portfolio Monitoring Dashboard API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
