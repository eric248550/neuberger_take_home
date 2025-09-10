#!/usr/bin/env python3
"""
Simple script to run the FastAPI server with sample data
"""
import asyncio
import uvicorn
from seed_data import create_sample_data


async def setup_and_run():
    """Setup sample data and run the server"""
    print("Setting up sample data...")
    try:
        await create_sample_data()
        print("Sample data setup complete!")
    except Exception as e:
        print(f"Note: Sample data setup failed (this is OK if data already exists): {e}")
    
    print("Starting FastAPI server...")
    print("API will be available at: http://localhost:8000")
    print("API documentation at: http://localhost:8000/docs")


if __name__ == "__main__":
    # Run setup first
    asyncio.run(setup_and_run())
    
    # Then start the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
