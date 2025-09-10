from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from datetime import datetime, timedelta

from database import get_database, Fund, PerformanceRecord, PeerFund
from models import (
    PerformanceRecordCreate,
    PerformanceRecordResponse,
    FundPerformanceComparison,
    PeerFundCreate,
    PeerFundResponse,
    StockQuote
)

# Try to import yfinance, fallback to None if not available
try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    yf = None
    YFINANCE_AVAILABLE = False

router = APIRouter()


@router.get("/fund/{fund_id}", response_model=List[PerformanceRecordResponse])
async def get_fund_performance(
    fund_id: int,
    days: Optional[int] = 30,
    db: AsyncSession = Depends(get_database)
):
    """Get performance history for a specific fund"""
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
        
        # Get performance records
        start_date = datetime.utcnow() - timedelta(days=days) if days else None
        query = select(PerformanceRecord).where(PerformanceRecord.fund_id == fund_id)
        
        if start_date:
            query = query.where(PerformanceRecord.date >= start_date)
        
        query = query.order_by(PerformanceRecord.date.desc())
        result = await session.execute(query)
        performance_records = result.scalars().all()
        
        return performance_records


@router.post("/fund/{fund_id}/record", response_model=PerformanceRecordResponse, status_code=status.HTTP_201_CREATED)
async def create_performance_record(
    fund_id: int,
    record: PerformanceRecordCreate,
    db: AsyncSession = Depends(get_database)
):
    """Create a new performance record for a fund"""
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
        
        # Override fund_id from URL
        record_data = record.model_dump()
        record_data["fund_id"] = fund_id
        
        db_record = PerformanceRecord(**record_data)
        session.add(db_record)
        await session.commit()
        await session.refresh(db_record)
        
        return db_record


@router.get("/fund/{fund_id}/compare", response_model=FundPerformanceComparison)
async def compare_fund_performance(
    fund_id: int,
    days: Optional[int] = 30,
    db: AsyncSession = Depends(get_database)
):
    """Compare fund performance with peer funds"""
    async with db as session:
        # Get fund
        fund_query = select(Fund).where(Fund.id == fund_id)
        fund_result = await session.execute(fund_query)
        fund = fund_result.scalar_one_or_none()
        
        if not fund:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Fund with id {fund_id} not found"
            )
        
        # Get fund's holdings count
        holdings_count_query = select(func.count()).select_from(
            select(1).where(fund.holdings.any())
        )
        holdings_count_result = await session.execute(holdings_count_query)
        holdings_count = holdings_count_result.scalar() or 0
        
        # Get performance data
        start_date = datetime.utcnow() - timedelta(days=days) if days else None
        perf_query = select(PerformanceRecord).where(PerformanceRecord.fund_id == fund_id)
        
        if start_date:
            perf_query = perf_query.where(PerformanceRecord.date >= start_date)
        
        perf_query = perf_query.order_by(PerformanceRecord.date.desc())
        perf_result = await session.execute(perf_query)
        performance_data = perf_result.scalars().all()
        
        # Get peer funds with similar strategy
        peers_query = select(PeerFund)
        if fund.strategy:
            peers_query = peers_query.where(PeerFund.strategy == fund.strategy)
        
        peers_result = await session.execute(peers_query)
        peer_funds = peers_result.scalars().all()
        
        # Create fund summary
        from models import FundSummary
        fund_summary = FundSummary(
            id=fund.id,
            name=fund.name,
            manager_name=fund.manager_name,
            strategy=fund.strategy,
            total_value=fund.total_value,
            holdings_count=holdings_count,
            created_at=fund.created_at
        )
        
        return FundPerformanceComparison(
            fund=fund_summary,
            performance_data=performance_data,
            peer_funds=peer_funds
        )


@router.get("/peers", response_model=List[PeerFundResponse])
async def get_peer_funds(
    skip: int = 0,
    limit: int = 100,
    strategy: Optional[str] = None,
    db: AsyncSession = Depends(get_database)
):
    """Get all peer funds, optionally filtered by strategy"""
    async with db as session:
        query = select(PeerFund)
        
        if strategy:
            query = query.where(PeerFund.strategy == strategy)
        
        query = query.offset(skip).limit(limit)
        result = await session.execute(query)
        peer_funds = result.scalars().all()
        
        return peer_funds


@router.post("/peers", response_model=PeerFundResponse, status_code=status.HTTP_201_CREATED)
async def create_peer_fund(peer: PeerFundCreate, db: AsyncSession = Depends(get_database)):
    """Create a new peer fund"""
    async with db as session:
        db_peer = PeerFund(**peer.model_dump())
        session.add(db_peer)
        await session.commit()
        await session.refresh(db_peer)
        
        return db_peer


@router.get("/quote/{ticker}", response_model=StockQuote)
async def get_stock_quote(ticker: str):
    """Get current stock quote from Yahoo Finance"""
    if not YFINANCE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Stock quote service is not available. yfinance library not installed."
        )
    
    try:
        stock = yf.Ticker(ticker.upper())
        info = stock.info
        
        if not info or "currentPrice" not in info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Stock ticker {ticker} not found"
            )
        
        current_price = info.get("currentPrice", 0)
        previous_close = info.get("previousClose", current_price)
        change = current_price - previous_close
        change_percent = (change / previous_close * 100) if previous_close != 0 else 0
        
        return StockQuote(
            ticker=ticker.upper(),
            current_price=current_price,
            previous_close=previous_close,
            change=change,
            change_percent=change_percent,
            last_updated=datetime.utcnow()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching stock data: {str(e)}"
        )


@router.put("/update-prices/{fund_id}")
async def update_fund_stock_prices(fund_id: int, db: AsyncSession = Depends(get_database)):
    """Update all stock prices for holdings in a fund"""
    async with db as session:
        # Get fund with holdings
        fund_query = select(Fund).where(Fund.id == fund_id)
        fund_result = await session.execute(fund_query)
        fund = fund_result.scalar_one_or_none()
        
        if not fund:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Fund with id {fund_id} not found"
            )
        
        # Get holdings
        from database import Holding
        holdings_query = select(Holding).where(Holding.fund_id == fund_id)
        holdings_result = await session.execute(holdings_query)
        holdings = holdings_result.scalars().all()
        
        updated_count = 0
        errors = []
        
        for holding in holdings:
            try:
                if YFINANCE_AVAILABLE:
                    stock = yf.Ticker(holding.ticker)
                    info = stock.info
                    
                    if info and "currentPrice" in info:
                        holding.current_price = info["currentPrice"]
                        holding.last_updated = datetime.utcnow()
                        updated_count += 1
                    else:
                        errors.append(f"No price data for {holding.ticker}")
                else:
                    errors.append(f"yfinance not available - cannot update {holding.ticker}")
                    
            except Exception as e:
                errors.append(f"Error updating {holding.ticker}: {str(e)}")
        
        await session.commit()
        
        # Update fund total value
        from routers.holdings import _update_fund_total_value
        await _update_fund_total_value(session, fund_id)
        
        return {
            "message": f"Updated {updated_count} holdings",
            "updated_count": updated_count,
            "total_holdings": len(holdings),
            "errors": errors
        }
