import asyncio
from datetime import datetime, timedelta
import random
from sqlalchemy.ext.asyncio import AsyncSession

from database import AsyncSessionLocal, Fund, Holding, PerformanceRecord, PeerFund

# Try to import yfinance, fallback to None if not available
try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    yf = None
    YFINANCE_AVAILABLE = False
    print("Warning: yfinance not available, using mock data for stock prices")


async def create_sample_data():
    """Create sample data for testing and demo purposes"""
    async with AsyncSessionLocal() as session:
        try:
            # Create sample funds
            funds_data = [
                {
                    "name": "Tech Growth Fund",
                    "description": "Focused on high-growth technology companies",
                    "strategy": "Technology Focus",
                    "manager_name": "Sarah Johnson"
                },
                {
                    "name": "Blue Chip Dividend Fund",
                    "description": "Conservative dividend-paying large cap stocks",
                    "strategy": "Dividend Growth",
                    "manager_name": "Michael Chen"
                },
                {
                    "name": "Healthcare Innovation Fund",
                    "description": "Investing in healthcare and biotech companies",
                    "strategy": "Healthcare Focus",
                    "manager_name": "Dr. Emily Rodriguez"
                }
            ]
            
            funds = []
            for fund_data in funds_data:
                fund = Fund(**fund_data)
                session.add(fund)
                funds.append(fund)
            
            await session.commit()
            
            # Refresh to get IDs
            for fund in funds:
                await session.refresh(fund)
            
            # Create sample holdings
            holdings_data = [
                # Tech Growth Fund holdings
                {"fund_id": funds[0].id, "ticker": "AAPL", "company_name": "Apple Inc.", "shares": 100, "purchase_price": 150.00},
                {"fund_id": funds[0].id, "ticker": "GOOGL", "company_name": "Alphabet Inc.", "shares": 50, "purchase_price": 2500.00},
                {"fund_id": funds[0].id, "ticker": "MSFT", "company_name": "Microsoft Corporation", "shares": 75, "purchase_price": 300.00},
                {"fund_id": funds[0].id, "ticker": "NVDA", "company_name": "NVIDIA Corporation", "shares": 25, "purchase_price": 400.00},
                
                # Blue Chip Dividend Fund holdings
                {"fund_id": funds[1].id, "ticker": "JNJ", "company_name": "Johnson & Johnson", "shares": 200, "purchase_price": 160.00},
                {"fund_id": funds[1].id, "ticker": "PG", "company_name": "Procter & Gamble", "shares": 150, "purchase_price": 140.00},
                {"fund_id": funds[1].id, "ticker": "KO", "company_name": "The Coca-Cola Company", "shares": 300, "purchase_price": 55.00},
                {"fund_id": funds[1].id, "ticker": "JPM", "company_name": "JPMorgan Chase & Co.", "shares": 100, "purchase_price": 130.00},
                
                # Healthcare Innovation Fund holdings
                {"fund_id": funds[2].id, "ticker": "UNH", "company_name": "UnitedHealth Group", "shares": 50, "purchase_price": 450.00},
                {"fund_id": funds[2].id, "ticker": "PFE", "company_name": "Pfizer Inc.", "shares": 400, "purchase_price": 35.00},
                {"fund_id": funds[2].id, "ticker": "ABBV", "company_name": "AbbVie Inc.", "shares": 100, "purchase_price": 140.00},
            ]
            
            # Get current stock prices and create holdings
            holdings = []
            for holding_data in holdings_data:
                try:
                    # Try to get current price from yfinance if available
                    if YFINANCE_AVAILABLE:
                        stock = yf.Ticker(holding_data["ticker"])
                        info = stock.info
                        current_price = info.get("currentPrice", holding_data["purchase_price"] * random.uniform(0.8, 1.2))
                    else:
                        # Use mock data if yfinance is not available
                        current_price = holding_data["purchase_price"] * random.uniform(0.8, 1.2)
                except:
                    # Fallback to random price variation if API fails
                    current_price = holding_data["purchase_price"] * random.uniform(0.8, 1.2)
                
                holding = Holding(
                    **holding_data,
                    current_price=current_price,
                    purchase_date=datetime.utcnow() - timedelta(days=random.randint(30, 365))
                )
                session.add(holding)
                holdings.append(holding)
            
            await session.commit()
            
            # Update fund total values
            for fund in funds:
                fund_holdings = [h for h in holdings if h.fund_id == fund.id]
                fund.total_value = sum(h.current_value for h in fund_holdings)
            
            await session.commit()
            
            # Create sample performance records
            for fund in funds:
                base_value = fund.total_value
                for days_ago in range(30, 0, -1):
                    date = datetime.utcnow() - timedelta(days=days_ago)
                    
                    # Simulate performance with some randomness
                    daily_change = random.uniform(-0.03, 0.03)  # -3% to +3% daily change
                    value_change = base_value * daily_change
                    total_value = base_value + value_change
                    
                    # Calculate returns
                    daily_return = daily_change * 100
                    cumulative_return = ((total_value - base_value) / base_value) * 100
                    
                    performance_record = PerformanceRecord(
                        fund_id=fund.id,
                        date=date,
                        total_value=total_value,
                        daily_return=daily_return,
                        cumulative_return=cumulative_return
                    )
                    session.add(performance_record)
                    
                    base_value = total_value  # Use this as base for next day
            
            await session.commit()
            
            # Create sample peer funds
            peer_funds_data = [
                {
                    "name": "Vanguard Technology ETF",
                    "firm_name": "Vanguard",
                    "strategy": "Technology Focus",
                    "benchmark_return": 12.5
                },
                {
                    "name": "Fidelity Blue Chip Growth",
                    "firm_name": "Fidelity",
                    "strategy": "Technology Focus",
                    "benchmark_return": 11.8
                },
                {
                    "name": "SPDR Dividend ETF",
                    "firm_name": "State Street",
                    "strategy": "Dividend Growth",
                    "benchmark_return": 8.2
                },
                {
                    "name": "iShares Healthcare ETF",
                    "firm_name": "BlackRock",
                    "strategy": "Healthcare Focus",
                    "benchmark_return": 9.7
                }
            ]
            
            for peer_data in peer_funds_data:
                peer_fund = PeerFund(**peer_data)
                session.add(peer_fund)
            
            await session.commit()
            
            print("Sample data created successfully!")
            print(f"Created {len(funds)} funds with {len(holdings)} total holdings")
            print(f"Created performance records for the last 30 days")
            print(f"Created {len(peer_funds_data)} peer funds for comparison")
            
        except Exception as e:
            print(f"Error creating sample data: {e}")
            await session.rollback()
            raise


async def clear_all_data():
    """Clear all data from the database"""
    async with AsyncSessionLocal() as session:
        try:
            # Delete in reverse order of dependencies
            await session.execute("DELETE FROM performance_records")
            await session.execute("DELETE FROM holdings")
            await session.execute("DELETE FROM funds")
            await session.execute("DELETE FROM peer_funds")
            await session.commit()
            print("All data cleared successfully!")
        except Exception as e:
            print(f"Error clearing data: {e}")
            await session.rollback()
            raise


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "clear":
        asyncio.run(clear_all_data())
    else:
        asyncio.run(create_sample_data())
