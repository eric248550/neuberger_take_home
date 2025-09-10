# Portfolio Monitoring Dashboard - Backend API

A FastAPI-based backend for monitoring portfolio funds, holdings, and performance data.

## Features

- **Fund Management**: Create, read, update, and delete investment funds
- **Holdings Tracking**: Manage individual stock holdings within funds
- **Performance Monitoring**: Track fund performance over time with historical data
- **Peer Comparison**: Compare fund performance against peer funds
- **Real-time Stock Prices**: Integration with Yahoo Finance for current stock prices
- **SQLite Database**: Lightweight database for development and testing

## Quick Start

1. **Activate Virtual Environment**:
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install Dependencies** (if not already installed):
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Server with Sample Data**:
   ```bash
   python run.py
   ```

4. **Access the API**:
   - API Server: http://localhost:8000
   - Interactive API Documentation: http://localhost:8000/docs
   - Alternative API Docs: http://localhost:8000/redoc

## API Endpoints

### Funds
- `GET /api/funds/` - List all funds with summary info
- `GET /api/funds/{fund_id}` - Get specific fund with holdings
- `POST /api/funds/` - Create new fund
- `PUT /api/funds/{fund_id}` - Update fund
- `DELETE /api/funds/{fund_id}` - Delete fund

### Holdings
- `GET /api/holdings/fund/{fund_id}` - Get all holdings for a fund
- `GET /api/holdings/{holding_id}` - Get specific holding
- `POST /api/holdings/` - Create new holding
- `PUT /api/holdings/{holding_id}` - Update holding
- `DELETE /api/holdings/{holding_id}` - Delete holding
- `PUT /api/holdings/{holding_id}/price` - Update holding price

### Performance
- `GET /api/performance/fund/{fund_id}` - Get fund performance history
- `POST /api/performance/fund/{fund_id}/record` - Create performance record
- `GET /api/performance/fund/{fund_id}/compare` - Compare with peer funds
- `GET /api/performance/peers` - List peer funds
- `POST /api/performance/peers` - Create peer fund
- `GET /api/performance/quote/{ticker}` - Get real-time stock quote
- `PUT /api/performance/update-prices/{fund_id}` - Update all stock prices in fund

## Sample Data

The backend includes sample data with:
- 3 sample funds (Tech Growth, Blue Chip Dividend, Healthcare Innovation)
- 11 stock holdings across the funds
- 30 days of performance history
- 4 peer funds for comparison

To reset sample data:
```bash
python seed_data.py clear  # Clear all data
python seed_data.py        # Create fresh sample data
```

## Database Schema

### Tables
- **funds**: Fund information and metadata
- **holdings**: Individual stock holdings within funds
- **performance_records**: Historical performance data
- **peer_funds**: Competitor funds for benchmarking

### Key Relationships
- One fund can have many holdings
- One fund can have many performance records
- Holdings automatically calculate current value and returns
- Fund total value is updated when holdings change

## Development

The backend follows FastAPI best practices:
- Async/await for database operations
- Pydantic models for request/response validation
- SQLAlchemy 2.0 with async support
- Proper error handling and HTTP status codes
- CORS enabled for frontend integration

## Architecture Decisions

1. **SQLite for Development**: Easy setup, no external dependencies
2. **Yahoo Finance Integration**: Free real-time stock data
3. **Async Database Operations**: Better performance for I/O operations
4. **Modular Router Structure**: Organized by domain (funds, holdings, performance)
5. **Automatic Price Updates**: Endpoint to refresh all stock prices in a fund
