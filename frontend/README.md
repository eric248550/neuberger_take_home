# Portfolio Monitoring Dashboard - Frontend

A modern React/Next.js frontend for the Portfolio Monitoring Dashboard, providing an intuitive interface for managing investment funds, holdings, and tracking performance.

## Features

- **Fund Management**: Create, view, and manage investment funds with detailed information
- **Holdings Dashboard**: Track individual stock holdings within funds with real-time data
- **Performance Monitoring**: Visualize fund performance and track returns
- **Real-time Updates**: Automatic refresh capabilities for current stock prices
- **Responsive Design**: Modern UI built with Tailwind CSS that works on all devices
- **Interactive Modals**: User-friendly forms for creating funds and holdings

## Tech Stack

- **Framework**: Next.js 15.5.2 with React 19.1.0
- **Styling**: Tailwind CSS 4.0 for modern, responsive design
- **State Management**: TanStack Query (React Query) for server state management
- **HTTP Client**: Axios for API communication
- **Icons**: Lucide React for consistent iconography
- **UI Components**: Headless UI for accessible components
- **TypeScript**: Full TypeScript support for type safety

## Getting Started

### Prerequisites

Make sure the backend API is running on `http://localhost:8000`. See the backend README for setup instructions.

### Installation

1. **Install Dependencies**:
   ```bash
   npm install
   ```

2. **Start Development Server**:
   ```bash
   npm run dev
   ```

3. **Open Application**:
   Navigate to [http://localhost:3000](http://localhost:3000) in your browser.

### Available Scripts

- `npm run dev` - Start development server with Turbopack
- `npm run build` - Build production application with Turbopack
- `npm start` - Start production server
- `npm run lint` - Run ESLint for code quality

## Project Structure

```
src/
├── app/                    # Next.js App Router
│   ├── funds/[id]/        # Dynamic fund detail pages
│   ├── globals.css        # Global styles
│   ├── layout.tsx         # Root layout component
│   └── page.tsx           # Home page
├── components/            # Reusable UI components
│   ├── create-fund-modal.tsx
│   ├── create-holding-modal.tsx
│   ├── fund-card.tsx
│   └── providers.tsx
└── lib/                   # Utilities and configurations
    ├── api.ts            # API client and type definitions
    └── query-client.ts   # React Query configuration
```

## Key Components

### Fund Management
- **FundCard**: Displays fund summary with key metrics
- **CreateFundModal**: Form for creating new investment funds

### Holdings Management
- **CreateHoldingModal**: Form for adding new stock holdings to funds
- **Holdings Display**: Detailed view of individual stock positions

### API Integration
- **Typed API Client**: Full TypeScript interfaces matching backend models
- **React Query Integration**: Optimistic updates and caching
- **Error Handling**: User-friendly error states and retry mechanisms

## API Integration

The frontend communicates with the FastAPI backend through a typed API client located in `src/lib/api.ts`. Key features:

- **Type Safety**: Full TypeScript interfaces for all API responses
- **Automatic Retries**: Built-in retry logic for failed requests
- **Caching**: React Query handles intelligent caching and synchronization
- **Real-time Updates**: Automatic refresh capabilities for live data

### API Endpoints Used

- Fund management (`/api/funds/`)
- Holdings management (`/api/holdings/`)
- Performance data (`/api/performance/`)
- Real-time stock quotes

## Development

### Code Style
- ESLint configuration for code quality
- TypeScript strict mode enabled
- Consistent component patterns using React hooks

### State Management
- React Query for server state
- Local component state for UI interactions
- Context providers for global app state

### Styling
- Tailwind CSS for utility-first styling
- Responsive design patterns
- Consistent color scheme and spacing

## Environment Configuration

The frontend is configured to connect to the backend API at `http://localhost:8000`. This can be modified in `src/lib/api.ts` if needed.

## Error Handling

The application includes comprehensive error handling:
- API connection errors with retry options
- Loading states for all async operations
- User-friendly error messages
- Fallback UI for missing data

## Performance

- **Turbopack**: Fast development builds and hot reloading
- **React Query**: Intelligent caching and background updates
- **Code Splitting**: Automatic route-based code splitting
- **Optimized Images**: Next.js image optimization
