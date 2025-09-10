import aiosqlite
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

DATABASE_URL = "sqlite+aiosqlite:///./portfolio.db"

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

Base = declarative_base()


class Fund(Base):
    __tablename__ = "funds"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    strategy = Column(String(255))  # e.g., "Technology Focus", "Government Bonds"
    manager_name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    total_value = Column(Float, default=0.0)
    
    # Relationships
    holdings = relationship("Holding", back_populates="fund", cascade="all, delete-orphan")
    performance_records = relationship("PerformanceRecord", back_populates="fund", cascade="all, delete-orphan")


class Holding(Base):
    __tablename__ = "holdings"
    
    id = Column(Integer, primary_key=True, index=True)
    fund_id = Column(Integer, ForeignKey("funds.id"), nullable=False)
    ticker = Column(String(10), nullable=False)  # Stock ticker (e.g., AAPL, GOOGL)
    company_name = Column(String(255), nullable=False)
    shares = Column(Float, nullable=False)
    purchase_price = Column(Float, nullable=False)
    current_price = Column(Float, nullable=False)
    purchase_date = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    fund = relationship("Fund", back_populates="holdings")
    
    @property
    def current_value(self) -> float:
        return self.shares * self.current_price
    
    @property
    def total_return(self) -> float:
        return (self.current_price - self.purchase_price) * self.shares
    
    @property
    def return_percentage(self) -> float:
        if self.purchase_price == 0:
            return 0.0
        return ((self.current_price - self.purchase_price) / self.purchase_price) * 100


class PerformanceRecord(Base):
    __tablename__ = "performance_records"
    
    id = Column(Integer, primary_key=True, index=True)
    fund_id = Column(Integer, ForeignKey("funds.id"), nullable=False)
    date = Column(DateTime, nullable=False)
    total_value = Column(Float, nullable=False)
    daily_return = Column(Float, default=0.0)  # Daily return percentage
    cumulative_return = Column(Float, default=0.0)  # Cumulative return percentage
    
    # Relationships
    fund = relationship("Fund", back_populates="performance_records")


class PeerFund(Base):
    __tablename__ = "peer_funds"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    firm_name = Column(String(255), nullable=False)
    strategy = Column(String(255))
    benchmark_return = Column(Float, default=0.0)  # Annual return percentage
    created_at = Column(DateTime, default=datetime.utcnow)


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_database() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
