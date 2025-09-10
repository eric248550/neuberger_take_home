'use client'

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { fundAPI } from '@/lib/api'
import { FundCard } from '@/components/fund-card'
import { CreateFundModal } from '@/components/create-fund-modal'
import { Plus, RefreshCw } from 'lucide-react'

export default function Home() {
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false)
  
  const { data: funds, isLoading, error, refetch } = useQuery({
    queryKey: ['funds'],
    queryFn: fundAPI.getFunds,
  })

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Unable to connect to API</h2>
          <p className="text-gray-600 mb-4">Make sure the backend server is running on port 8000</p>
          <button
            onClick={() => refetch()}
            className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors"
          >
            Try Again
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Portfolio Monitor</h1>
            <p className="text-gray-600 mt-1">Monitor your investment funds and holdings</p>
          </div>
          
          <div className="flex gap-3">
            <button
              onClick={() => refetch()}
              disabled={isLoading}
              className="flex items-center gap-2 px-4 py-2 text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors disabled:opacity-50"
            >
              <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
              Refresh
            </button>
            
            <button
              onClick={() => setIsCreateModalOpen(true)}
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
            >
              <Plus className="h-4 w-4" />
              Create Fund
            </button>
          </div>
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="flex items-center justify-center py-12">
            <RefreshCw className="h-8 w-8 animate-spin text-blue-600" />
            <span className="ml-2 text-gray-600">Loading funds...</span>
          </div>
        )}

        {/* Funds Grid */}
        {funds && (
          <>
            {funds.length === 0 ? (
              <div className="text-center py-12">
                <h3 className="text-lg font-medium text-gray-900 mb-2">No funds yet</h3>
                <p className="text-gray-600 mb-4">Create your first fund to get started</p>
                <button
                  onClick={() => setIsCreateModalOpen(true)}
                  className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors"
                >
                  Create Fund
                </button>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {funds.map((fund) => (
                  <FundCard key={fund.id} fund={fund} />
                ))}
              </div>
            )}
          </>
        )}
      </div>

      <CreateFundModal
        isOpen={isCreateModalOpen}
        onClose={() => setIsCreateModalOpen(false)}
      />
    </div>
  )
}