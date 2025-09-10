# Portfolio Monitoring Dashboard

A full-stack web application for monitoring investment portfolios, tracking fund performance, and managing stock holdings. Built with FastAPI (backend) and Next.js (frontend).

## 🚀 Features

### Fund Management
- Create and manage investment funds with detailed metadata
- Track fund performance over time with historical data
- Compare fund performance against peer benchmarks
- Real-time fund valuation updates

### Holdings Management
- Add and track individual stock holdings within funds
- Real-time stock price updates via Yahoo Finance integration
- Calculate returns, gains/losses, and portfolio allocation
- Batch price updates for all holdings in a fund

### Performance Analytics
- Historical performance tracking with daily records
- Peer fund comparison and benchmarking
- Return calculations (daily, cumulative)
- Performance visualization and reporting

### Modern UI/UX
- Responsive design that works on all devices
- Real-time data updates with optimistic UI
- Interactive modals and forms
- Clean, modern interface with Tailwind CSS

## 🏗️ Architecture

This is a full-stack application with clear separation between frontend and backend:

```
nueburger/
├── backend/          # FastAPI REST API
│   ├── routers/      # API route handlers
│   ├── models.py     # SQLAlchemy database models
│   ├── database.py   # Database configuration
│   └── main.py       # FastAPI application
└── frontend/         # Next.js React application
    ├── src/app/      # Next.js App Router pages
    ├── src/components/ # Reusable UI components
    └── src/lib/      # API client and utilities
```

### Tech Stack

**Backend:**
- **FastAPI**: Modern, fast Python web framework
- **SQLAlchemy**: SQL toolkit and ORM with async support
- **SQLite**: Lightweight database for development
- **Pydantic**: Data validation using Python type annotations
- **Yahoo Finance**: Real-time stock data integration

**Frontend:**
- **Next.js 15**: React framework with App Router
- **React 19**: Latest React with modern features
- **TypeScript**: Full type safety across the application
- **Tailwind CSS 4**: Utility-first CSS framework
- **TanStack Query**: Server state management and caching
- **Axios**: HTTP client for API communication

## 🚀 Quick Start

### Prerequisites
- Python 3.8+ for backend
- Node.js 18+ for frontend
- Git for version control

### 1. Clone the Repository
```bash
git clone <repository-url>
cd nueburger
```

### 2. Backend Setup
```bash
cd backend

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies (if not already installed)
pip install -r requirements.txt

# Run with sample data
python run.py
```

The backend will be available at:
- API Server: http://localhost:8000
- Interactive API Docs: http://localhost:8000/docs
- Alternative API Docs: http://localhost:8000/redoc

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at: http://localhost:3000

### 4. Access the Application
1. Open http://localhost:3000 in your browser
2. The app will automatically connect to the backend API
3. Sample data includes 3 funds with stock holdings and performance history

## 📊 Sample Data

The application comes with pre-populated sample data:

**Sample Funds:**
- **Tech Growth Fund**: Focus on technology stocks (AAPL, GOOGL, MSFT, NVDA)
- **Blue Chip Dividend Fund**: Established dividend-paying stocks (JNJ, PG, KO, PFE)
- **Healthcare Innovation Fund**: Healthcare and biotech stocks (UNH, ABBV, TMO)

**Features:**
- 11 stock holdings across the funds
- 30 days of historical performance data
- 4 peer funds for comparison
- Real-time stock price integration

To reset or modify sample data:
```bash
cd backend
python seed_data.py clear  # Clear all data
python seed_data.py        # Create fresh sample data
```

## 🔧 Development

### Backend Development
The backend follows FastAPI best practices:
- Async/await for database operations
- Pydantic models for request/response validation
- SQLAlchemy 2.0 with async support
- Modular router structure organized by domain
- Comprehensive error handling

**Key Files:**
- `main.py`: FastAPI application and CORS configuration
- `models.py`: Database models and relationships
- `routers/`: API endpoints organized by domain
- `database.py`: Database connection and session management

### Frontend Development
The frontend uses modern React patterns:
- App Router for file-based routing
- Server and client components
- TypeScript for type safety
- React Query for server state management
- Tailwind CSS for styling

**Key Directories:**
- `src/app/`: Next.js pages and layouts
- `src/components/`: Reusable UI components
- `src/lib/`: API client and utility functions

### API Documentation

The backend provides comprehensive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Main API endpoints:
- `GET/POST /api/funds/` - Fund management
- `GET/POST/PUT/DELETE /api/holdings/` - Holdings management
- `GET/POST /api/performance/` - Performance tracking
- `GET /api/performance/quote/{ticker}` - Real-time stock quotes

## 🔄 Data Flow

1. **Fund Creation**: Users create investment funds through the frontend
2. **Holdings Management**: Add stock holdings to funds with purchase details
3. **Price Updates**: Real-time stock prices fetched from Yahoo Finance
4. **Performance Tracking**: Daily performance records calculated and stored
5. **Visualization**: Frontend displays performance charts and analytics

## 🚀 Deployment

### Backend Deployment
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Frontend Deployment
```bash
cd frontend
npm run build
npm start
```

### Environment Variables
Create `.env` files as needed:

**Backend (.env):**
```
DATABASE_URL=sqlite:///./portfolio.db
CORS_ORIGINS=http://localhost:3000
```

**Frontend (.env.local):**
```
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋‍♂️ Support

If you encounter any issues:
1. Check that both backend (port 8000) and frontend (port 3000) are running
2. Verify the API connection in the browser developer tools
3. Review the console logs for any error messages
4. Check the API documentation at http://localhost:8000/docs

## 🔮 Future Enhancements

- **Real-time WebSocket Updates**: Live price streaming
- **Advanced Charts**: Interactive performance charts with Chart.js
- **User Authentication**: Multi-user support with JWT authentication
- **Portfolio Analytics**: Risk metrics, Sharpe ratio, beta calculations
- **Export Features**: PDF reports and CSV data export
- **Mobile App**: React Native mobile application
- **Database Options**: PostgreSQL support for production deployments
