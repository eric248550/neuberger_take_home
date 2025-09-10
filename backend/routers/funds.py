from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List

from database import get_database, Fund, Holding
from models import FundCreate, FundUpdate, FundResponse, FundSummary

router = APIRouter()


@router.get("/", response_model=List[FundSummary])
async def get_funds(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_database)
):
    """Get all funds with summary information"""
    async with db as session:
        # Query funds with holdings count
        query = select(
            Fund,
            func.count(Holding.id).label("holdings_count")
        ).outerjoin(Holding).group_by(Fund.id).offset(skip).limit(limit)
        
        result = await session.execute(query)
        funds_with_counts = result.all()
        
        fund_summaries = []
        for fund, holdings_count in funds_with_counts:
            fund_summaries.append(FundSummary(
                id=fund.id,
                name=fund.name,
                manager_name=fund.manager_name,
                strategy=fund.strategy,
                total_value=fund.total_value,
                holdings_count=holdings_count or 0,
                created_at=fund.created_at
            ))
        
        return fund_summaries


@router.get("/{fund_id}", response_model=FundResponse)
async def get_fund(fund_id: int, db: AsyncSession = Depends(get_database)):
    """Get a specific fund with all its holdings"""
    async with db as session:
        query = select(Fund).where(Fund.id == fund_id)
        result = await session.execute(query)
        fund = result.scalar_one_or_none()
        
        if not fund:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Fund with id {fund_id} not found"
            )
        
        # Load holdings separately
        holdings_query = select(Holding).where(Holding.fund_id == fund_id)
        holdings_result = await session.execute(holdings_query)
        holdings = holdings_result.scalars().all()
        
        # Create a dict response to avoid SQLAlchemy relationship issues
        return {
            "id": fund.id,
            "name": fund.name,
            "description": fund.description,
            "strategy": fund.strategy,
            "manager_name": fund.manager_name,
            "created_at": fund.created_at,
            "total_value": fund.total_value,
            "holdings": holdings
        }


@router.post("/", response_model=FundResponse, status_code=status.HTTP_201_CREATED)
async def create_fund(fund: FundCreate, db: AsyncSession = Depends(get_database)):
    """Create a new fund"""
    async with db as session:
        db_fund = Fund(**fund.model_dump())
        session.add(db_fund)
        await session.commit()
        await session.refresh(db_fund)
        
        # Return dict response with empty holdings list
        return {
            "id": db_fund.id,
            "name": db_fund.name,
            "description": db_fund.description,
            "strategy": db_fund.strategy,
            "manager_name": db_fund.manager_name,
            "created_at": db_fund.created_at,
            "total_value": db_fund.total_value,
            "holdings": []
        }


@router.put("/{fund_id}", response_model=FundResponse)
async def update_fund(
    fund_id: int,
    fund_update: FundUpdate,
    db: AsyncSession = Depends(get_database)
):
    """Update a fund"""
    async with db as session:
        query = select(Fund).where(Fund.id == fund_id)
        result = await session.execute(query)
        db_fund = result.scalar_one_or_none()
        
        if not db_fund:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Fund with id {fund_id} not found"
            )
        
        # Update only provided fields
        update_data = fund_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_fund, field, value)
        
        await session.commit()
        await session.refresh(db_fund)
        
        # Load holdings for response
        holdings_query = select(Holding).where(Holding.fund_id == fund_id)
        holdings_result = await session.execute(holdings_query)
        holdings = holdings_result.scalars().all()
        
        # Create a dict response to avoid SQLAlchemy relationship issues
        return {
            "id": db_fund.id,
            "name": db_fund.name,
            "description": db_fund.description,
            "strategy": db_fund.strategy,
            "manager_name": db_fund.manager_name,
            "created_at": db_fund.created_at,
            "total_value": db_fund.total_value,
            "holdings": holdings
        }


@router.delete("/{fund_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_fund(fund_id: int, db: AsyncSession = Depends(get_database)):
    """Delete a fund and all its holdings"""
    async with db as session:
        query = select(Fund).where(Fund.id == fund_id)
        result = await session.execute(query)
        db_fund = result.scalar_one_or_none()
        
        if not db_fund:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Fund with id {fund_id} not found"
            )
        
        await session.delete(db_fund)
        await session.commit()
