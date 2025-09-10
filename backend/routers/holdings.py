from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import List
from datetime import datetime

from database import get_database, Holding, Fund
from models import HoldingCreate, HoldingUpdate, HoldingResponse

router = APIRouter()


@router.get("/fund/{fund_id}", response_model=List[HoldingResponse])
async def get_fund_holdings(
    fund_id: int,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_database)
):
    """Get all holdings for a specific fund"""
    async with db as session:
        # Verify fund exists
        fund_query = select(Fund).where(Fund.id == fund_id)
        fund_result = await session.execute(fund_query)
        fund = fund_result.scalar_one_or_none()
        
        if not fund:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Fund with id {fund_id} not found"
            )
        
        # Get holdings
        query = select(Holding).where(Holding.fund_id == fund_id).offset(skip).limit(limit)
        result = await session.execute(query)
        holdings = result.scalars().all()
        
        return holdings


@router.get("/{holding_id}", response_model=HoldingResponse)
async def get_holding(holding_id: int, db: AsyncSession = Depends(get_database)):
    """Get a specific holding"""
    async with db as session:
        query = select(Holding).where(Holding.id == holding_id)
        result = await session.execute(query)
        holding = result.scalar_one_or_none()
        
        if not holding:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Holding with id {holding_id} not found"
            )
        
        return holding


@router.post("/", response_model=HoldingResponse, status_code=status.HTTP_201_CREATED)
async def create_holding(holding: HoldingCreate, db: AsyncSession = Depends(get_database)):
    """Create a new holding"""
    async with db as session:
        # Verify fund exists
        fund_query = select(Fund).where(Fund.id == holding.fund_id)
        fund_result = await session.execute(fund_query)
        fund = fund_result.scalar_one_or_none()
        
        if not fund:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Fund with id {holding.fund_id} not found"
            )
        
        # Create holding
        holding_data = holding.model_dump()
        if not holding_data.get("purchase_date"):
            holding_data["purchase_date"] = datetime.utcnow()
        
        db_holding = Holding(**holding_data)
        session.add(db_holding)
        await session.commit()
        await session.refresh(db_holding)
        
        # Update fund total value
        await _update_fund_total_value(session, holding.fund_id)
        
        return db_holding


@router.put("/{holding_id}", response_model=HoldingResponse)
async def update_holding(
    holding_id: int,
    holding_update: HoldingUpdate,
    db: AsyncSession = Depends(get_database)
):
    """Update a holding"""
    async with db as session:
        query = select(Holding).where(Holding.id == holding_id)
        result = await session.execute(query)
        db_holding = result.scalar_one_or_none()
        
        if not db_holding:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Holding with id {holding_id} not found"
            )
        
        # Update only provided fields
        update_data = holding_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_holding, field, value)
        
        db_holding.last_updated = datetime.utcnow()
        
        await session.commit()
        await session.refresh(db_holding)
        
        # Update fund total value
        await _update_fund_total_value(session, db_holding.fund_id)
        
        return db_holding


@router.delete("/{holding_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_holding(holding_id: int, db: AsyncSession = Depends(get_database)):
    """Delete a holding"""
    async with db as session:
        query = select(Holding).where(Holding.id == holding_id)
        result = await session.execute(query)
        db_holding = result.scalar_one_or_none()
        
        if not db_holding:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Holding with id {holding_id} not found"
            )
        
        fund_id = db_holding.fund_id
        await session.delete(db_holding)
        await session.commit()
        
        # Update fund total value
        await _update_fund_total_value(session, fund_id)


@router.put("/{holding_id}/price", response_model=HoldingResponse)
async def update_holding_price(
    holding_id: int,
    current_price: float,
    db: AsyncSession = Depends(get_database)
):
    """Update the current price of a holding"""
    if current_price <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current price must be greater than 0"
        )
    
    async with db as session:
        query = select(Holding).where(Holding.id == holding_id)
        result = await session.execute(query)
        db_holding = result.scalar_one_or_none()
        
        if not db_holding:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Holding with id {holding_id} not found"
            )
        
        db_holding.current_price = current_price
        db_holding.last_updated = datetime.utcnow()
        
        await session.commit()
        await session.refresh(db_holding)
        
        # Update fund total value
        await _update_fund_total_value(session, db_holding.fund_id)
        
        return db_holding


async def _update_fund_total_value(session: AsyncSession, fund_id: int):
    """Helper function to update fund total value based on holdings"""
    holdings_query = select(Holding).where(Holding.fund_id == fund_id)
    holdings_result = await session.execute(holdings_query)
    holdings = holdings_result.scalars().all()
    
    total_value = sum(holding.current_value for holding in holdings)
    
    update_query = update(Fund).where(Fund.id == fund_id).values(total_value=total_value)
    await session.execute(update_query)
    await session.commit()
