import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Types based on backend models
export interface Fund {
  id: number
  name: string
  description?: string
  strategy?: string
  manager_name: string
  created_at: string
  total_value: number
  holdings: Holding[]
}

export interface FundSummary {
  id: number
  name: string
  manager_name: string
  strategy?: string
  total_value: number
  holdings_count: number
  created_at: string
}

export interface Holding {
  id: number
  fund_id: number
  ticker: string
  company_name: string
  shares: number
  purchase_price: number
  current_price: number
  current_value: number
  total_return: number
  return_percentage: number
  purchase_date: string
  last_updated: string
}

export interface CreateFund {
  name: string
  description?: string
  strategy?: string
  manager_name: string
}

export interface CreateHolding {
  fund_id: number
  ticker: string
  company_name: string
  shares: number
  purchase_price: number
  current_price: number
  purchase_date?: string
}

export interface PerformanceRecord {
  id: number
  fund_id: number
  date: string
  total_value: number
  daily_return: number
  cumulative_return: number
}

export interface StockQuote {
  ticker: string
  current_price: number
  previous_close: number
  change: number
  change_percent: number
  last_updated: string
}

// API Functions
export const fundAPI = {
  // Get all funds
  getFunds: async (): Promise<FundSummary[]> => {
    const response = await api.get('/funds/')
    return response.data
  },

  // Get specific fund with holdings
  getFund: async (fundId: number): Promise<Fund> => {
    const response = await api.get(`/funds/${fundId}`)
    return response.data
  },

  // Create new fund
  createFund: async (fund: CreateFund): Promise<Fund> => {
    const response = await api.post('/funds/', fund)
    return response.data
  },

  // Update fund
  updateFund: async (fundId: number, fund: Partial<CreateFund>): Promise<Fund> => {
    const response = await api.put(`/funds/${fundId}`, fund)
    return response.data
  },

  // Delete fund
  deleteFund: async (fundId: number): Promise<void> => {
    await api.delete(`/funds/${fundId}`)
  },
}

export const holdingAPI = {
  // Get holdings for a fund
  getFundHoldings: async (fundId: number): Promise<Holding[]> => {
    const response = await api.get(`/holdings/fund/${fundId}`)
    return response.data
  },

  // Get specific holding
  getHolding: async (holdingId: number): Promise<Holding> => {
    const response = await api.get(`/holdings/${holdingId}`)
    return response.data
  },

  // Create new holding
  createHolding: async (holding: CreateHolding): Promise<Holding> => {
    const response = await api.post('/holdings/', holding)
    return response.data
  },

  // Update holding
  updateHolding: async (holdingId: number, holding: Partial<CreateHolding>): Promise<Holding> => {
    const response = await api.put(`/holdings/${holdingId}`, holding)
    return response.data
  },

  // Delete holding
  deleteHolding: async (holdingId: number): Promise<void> => {
    await api.delete(`/holdings/${holdingId}`)
  },

  // Update holding price
  updateHoldingPrice: async (holdingId: number, currentPrice: number): Promise<Holding> => {
    const response = await api.put(`/holdings/${holdingId}/price`, { current_price: currentPrice })
    return response.data
  },
}

export const performanceAPI = {
  // Get fund performance history
  getFundPerformance: async (fundId: number, days: number = 30): Promise<PerformanceRecord[]> => {
    const response = await api.get(`/performance/fund/${fundId}?days=${days}`)
    return response.data
  },

  // Create performance record
  createPerformanceRecord: async (fundId: number, record: Omit<PerformanceRecord, 'id' | 'fund_id'>): Promise<PerformanceRecord> => {
    const response = await api.post(`/performance/fund/${fundId}/record`, record)
    return response.data
  },

  // Get stock quote
  getStockQuote: async (ticker: string): Promise<StockQuote> => {
    const response = await api.get(`/performance/quote/${ticker}`)
    return response.data
  },

  // Update all stock prices in fund
  updateFundPrices: async (fundId: number): Promise<void> => {
    await api.put(`/performance/update-prices/${fundId}`)
  },
}

export default api
