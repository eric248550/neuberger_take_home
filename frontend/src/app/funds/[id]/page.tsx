'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useParams, useRouter } from 'next/navigation'
import { fundAPI, holdingAPI, performanceAPI } from '@/lib/api'
import { CreateHoldingModal } from '@/components/create-holding-modal'
import { ArrowLeft, Plus, RefreshCw, TrendingUp, TrendingDown, Trash2, MoreVertical } from 'lucide-react'
import Link from 'next/link'

export default function FundDetailPage() {
  const params = useParams()
  const router = useRouter()
  const fundId = parseInt(params.id as string)
  const queryClient = useQueryClient()
  
  const [isUpdatingPrices, setIsUpdatingPrices] = useState(false)
  const [isCreateHoldingModalOpen, setIsCreateHoldingModalOpen] = useState(false)
  const [showDeleteFundConfirm, setShowDeleteFundConfirm] = useState(false)
  const [deletingHoldingId, setDeletingHoldingId] = useState<number | null>(null)
  
  const { data: fund, isLoading, error } = useQuery({
    queryKey: ['fund', fundId],
    queryFn: () => fundAPI.getFund(fundId),
    enabled: !!fundId,
  })

  const updatePricesMutation = useMutation({
    mutationFn: () => performanceAPI.updateFundPrices(fundId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['fund', fundId] })
      setIsUpdatingPrices(false)
    },
    onError: () => {
      setIsUpdatingPrices(false)
    },
  })

  const deleteFundMutation = useMutation({
    mutationFn: () => fundAPI.deleteFund(fundId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['funds'] })
      router.push('/')
    },
  })

  const deleteHoldingMutation = useMutation({
    mutationFn: (holdingId: number) => holdingAPI.deleteHolding(holdingId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['fund', fundId] })
      queryClient.invalidateQueries({ queryKey: ['funds'] })
      setDeletingHoldingId(null)
    },
  })

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount)
  }

  const formatPercentage = (percentage: number) => {
    return `${percentage >= 0 ? '+' : ''}${percentage.toFixed(2)}%`
  }

  const handleUpdatePrices = () => {
    setIsUpdatingPrices(true)
    updatePricesMutation.mutate()
  }

  const handleDeleteFund = () => {
    deleteFundMutation.mutate()
  }

  const handleDeleteHolding = (holdingId: number) => {
    deleteHoldingMutation.mutate(holdingId)
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <RefreshCw className="h-8 w-8 animate-spin text-blue-600" />
        <span className="ml-2 text-gray-600">Loading fund details...</span>
      </div>
    )
  }

  if (error || !fund) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Fund not found</h2>
          <p className="text-gray-600 mb-4">The fund you're looking for doesn't exist or has been deleted.</p>
          <Link href="/" className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors">
            Back to Dashboard
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Navigation */}
        <div className="flex items-center mb-6">
          <Link href="/" className="flex items-center text-gray-600 hover:text-gray-900 mr-4">
            <ArrowLeft className="h-4 w-4 mr-1" />
            Back to Dashboard
          </Link>
        </div>

        {/* Fund Header */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex justify-between items-start mb-4">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">{fund.name}</h1>
              <p className="text-gray-600 mt-1">Managed by {fund.manager_name}</p>
              {fund.strategy && (
                <p className="text-sm text-blue-600 mt-1">Strategy: {fund.strategy}</p>
              )}
              {fund.description && (
                <p className="text-gray-700 mt-2">{fund.description}</p>
              )}
            </div>
            
            <div className="text-right">
              <p className="text-sm text-gray-600">Total Value</p>
              <p className="text-3xl font-bold text-gray-900">{formatCurrency(fund.total_value)}</p>
              <p className="text-sm text-gray-600 mt-1">{fund.holdings.length} holdings</p>
            </div>
          </div>
          
          <div className="flex gap-3">
            <button
              onClick={handleUpdatePrices}
              disabled={isUpdatingPrices}
              className="flex items-center gap-2 px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors disabled:opacity-50"
            >
              <RefreshCw className={`h-4 w-4 ${isUpdatingPrices ? 'animate-spin' : ''}`} />
              {isUpdatingPrices ? 'Updating...' : 'Update Prices'}
            </button>
            <button
              onClick={() => setShowDeleteFundConfirm(true)}
              className="flex items-center gap-2 px-4 py-2 text-red-600 bg-red-50 rounded-md hover:bg-red-100 transition-colors"
            >
              <Trash2 className="h-4 w-4" />
              Delete Fund
            </button>
          </div>
        </div>

        {/* Holdings */}
        <div className="bg-white rounded-lg shadow-md">
          <div className="px-6 py-4 border-b border-gray-200">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-semibold text-gray-900">Holdings</h2>
              <button 
                onClick={() => setIsCreateHoldingModalOpen(true)}
                className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
              >
                <Plus className="h-4 w-4" />
                Add Holding
              </button>
            </div>
          </div>
          
          {fund.holdings.length === 0 ? (
            <div className="text-center py-12">
              <h3 className="text-lg font-medium text-gray-900 mb-2">No holdings yet</h3>
              <p className="text-gray-600 mb-4">Add your first stock holding to get started</p>
              <button 
                onClick={() => setIsCreateHoldingModalOpen(true)}
                className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors"
              >
                Add Holding
              </button>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Stock
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Shares
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Purchase Price
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Current Price
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Current Value
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Return
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {fund.holdings.map((holding) => (
                    <tr key={holding.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div>
                          <div className="text-sm font-medium text-gray-900">{holding.ticker}</div>
                          <div className="text-sm text-gray-500">{holding.company_name}</div>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {holding.shares.toLocaleString()}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {formatCurrency(holding.purchase_price)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {formatCurrency(holding.current_price)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {formatCurrency(holding.current_value)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className={`flex items-center text-sm ${
                          holding.return_percentage >= 0 ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {holding.return_percentage >= 0 ? (
                            <TrendingUp className="h-4 w-4 mr-1" />
                          ) : (
                            <TrendingDown className="h-4 w-4 mr-1" />
                          )}
                          <div>
                            <div>{formatCurrency(holding.total_return)}</div>
                            <div className="text-xs">{formatPercentage(holding.return_percentage)}</div>
                          </div>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <button
                          onClick={() => setDeletingHoldingId(holding.id)}
                          className="text-red-600 hover:text-red-800 transition-colors"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      <CreateHoldingModal
        isOpen={isCreateHoldingModalOpen}
        onClose={() => setIsCreateHoldingModalOpen(false)}
        fundId={fundId}
      />

      {/* Delete Fund Confirmation Modal */}
      {showDeleteFundConfirm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Delete Fund</h3>
            <p className="text-gray-600 mb-6">
              Are you sure you want to delete "{fund?.name}"? This action cannot be undone and will also delete all associated holdings.
            </p>
            <div className="flex gap-3">
              <button
                onClick={() => setShowDeleteFundConfirm(false)}
                className="flex-1 px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleDeleteFund}
                disabled={deleteFundMutation.isPending}
                className="flex-1 px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 disabled:opacity-50 transition-colors"
              >
                {deleteFundMutation.isPending ? 'Deleting...' : 'Delete'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Delete Holding Confirmation Modal */}
      {deletingHoldingId && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Delete Holding</h3>
            <p className="text-gray-600 mb-6">
              Are you sure you want to delete this holding? This action cannot be undone.
            </p>
            <div className="flex gap-3">
              <button
                onClick={() => setDeletingHoldingId(null)}
                className="flex-1 px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={() => handleDeleteHolding(deletingHoldingId)}
                disabled={deleteHoldingMutation.isPending}
                className="flex-1 px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 disabled:opacity-50 transition-colors"
              >
                {deleteHoldingMutation.isPending ? 'Deleting...' : 'Delete'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
