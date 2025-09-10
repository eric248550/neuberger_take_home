from pydantic import BaseModel, Field, field_validator
from datetime import datetime, date
from typing import List, Optional, Union


class HoldingBase(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10, description="Stock ticker symbol")
    company_name: str = Field(..., min_length=1, max_length=255, description="Company name")
    shares: float = Field(..., gt=0, description="Number of shares owned")
    purchase_price: float = Field(..., gt=0, description="Price per share at purchase")
    current_price: float = Field(..., gt=0, description="Current price per share")
    purchase_date: Optional[Union[datetime, date, str]] = None
    
    @field_validator('purchase_date', mode='before')
    @classmethod
    def validate_purchase_date(cls, v):
        if v is None:
            return None
        if isinstance(v, datetime):
            return v
        if isinstance(v, date):
            return datetime.combine(v, datetime.min.time())
        if isinstance(v, str):
            # Handle date-only strings by adding time component
            if 'T' not in v and ' ' not in v and len(v) == 10:  # YYYY-MM-DD format
                v += 'T00:00:00'
            return datetime.fromisoformat(v.replace('Z', '+00:00'))
        return v


class HoldingCreate(HoldingBase):
    fund_id: int = Field(..., gt=0, description="Fund ID this holding belongs to")


class HoldingUpdate(BaseModel):
    ticker: Optional[str] = Field(None, min_length=1, max_length=10)
    company_name: Optional[str] = Field(None, min_length=1, max_length=255)
    shares: Optional[float] = Field(None, gt=0)
    purchase_price: Optional[float] = Field(None, gt=0)
    current_price: Optional[float] = Field(None, gt=0)


class HoldingResponse(HoldingBase):
    id: int
    fund_id: int
    current_value: float
    total_return: float
    return_percentage: float
    purchase_date: datetime
    last_updated: datetime
    
    class Config:
        from_attributes = True


class FundBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Fund name")
    description: Optional[str] = Field(None, description="Fund description")
    strategy: Optional[str] = Field(None, max_length=255, description="Investment strategy")
    manager_name: str = Field(..., min_length=1, max_length=255, description="Portfolio manager name")


class FundCreate(FundBase):
    pass


class FundUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    strategy: Optional[str] = Field(None, max_length=255)
    manager_name: Optional[str] = Field(None, min_length=1, max_length=255)


class FundResponse(FundBase):
    id: int
    created_at: datetime
    total_value: float
    holdings: List[HoldingResponse] = []
    
    class Config:
        from_attributes = True


class FundSummary(BaseModel):
    id: int
    name: str
    manager_name: str
    strategy: Optional[str]
    total_value: float
    holdings_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class PerformanceRecordBase(BaseModel):
    date: datetime
    total_value: float = Field(..., ge=0, description="Total fund value")
    daily_return: float = Field(default=0.0, description="Daily return percentage")
    cumulative_return: float = Field(default=0.0, description="Cumulative return percentage")


class PerformanceRecordCreate(PerformanceRecordBase):
    fund_id: int = Field(..., gt=0, description="Fund ID")


class PerformanceRecordResponse(PerformanceRecordBase):
    id: int
    fund_id: int
    
    class Config:
        from_attributes = True


class PeerFundBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Peer fund name")
    firm_name: str = Field(..., min_length=1, max_length=255, description="Firm name")
    strategy: Optional[str] = Field(None, max_length=255, description="Investment strategy")
    benchmark_return: float = Field(default=0.0, description="Annual return percentage")


class PeerFundCreate(PeerFundBase):
    pass


class PeerFundResponse(PeerFundBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class FundPerformanceComparison(BaseModel):
    fund: FundSummary
    performance_data: List[PerformanceRecordResponse]
    peer_funds: List[PeerFundResponse]
    
    class Config:
        from_attributes = True


class StockQuote(BaseModel):
    ticker: str
    current_price: float
    previous_close: float
    change: float
    change_percent: float
    last_updated: datetime
