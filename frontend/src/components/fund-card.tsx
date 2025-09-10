'use client'

import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { FundSummary, fundAPI } from '@/lib/api'
import { TrendingUp, Calendar, User, Target, Trash2, MoreVertical } from 'lucide-react'
import Link from 'next/link'

interface FundCardProps {
  fund: FundSummary
}

export function FundCard({ fund }: FundCardProps) {
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false)
  const [showDropdown, setShowDropdown] = useState(false)
  const queryClient = useQueryClient()

  const deleteMutation = useMutation({
    mutationFn: () => fundAPI.deleteFund(fund.id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['funds'] })
      setShowDeleteConfirm(false)
      setShowDropdown(false)
    },
  })

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount)
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    })
  }

  const handleDeleteClick = (e: React.MouseEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setShowDeleteConfirm(true)
  }

  const handleConfirmDelete = (e: React.MouseEvent) => {
    e.preventDefault()
    e.stopPropagation()
    deleteMutation.mutate()
  }

  const handleCancelDelete = (e: React.MouseEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setShowDeleteConfirm(false)
  }

  const toggleDropdown = (e: React.MouseEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setShowDropdown(!showDropdown)
  }

  return (
    <div className="relative">
      <Link href={`/funds/${fund.id}`}>
        <div className="bg-white rounded-lg shadow-md border border-gray-200 p-6 hover:shadow-lg transition-shadow cursor-pointer">
          <div className="flex justify-between items-start mb-4">
            <h3 className="text-xl font-semibold text-gray-900">{fund.name}</h3>
            <div className="flex items-center gap-2">
              <div className="flex items-center text-green-600">
                <TrendingUp className="h-5 w-5" />
              </div>
              <div className="relative">
                <button
                  onClick={toggleDropdown}
                  className="p-1 text-gray-400 hover:text-gray-600 transition-colors"
                >
                  <MoreVertical className="h-4 w-4" />
                </button>
                
                {showDropdown && (
                  <div className="absolute right-0 top-8 bg-white border border-gray-200 rounded-md shadow-lg z-10">
                    <button
                      onClick={handleDeleteClick}
                      className="flex items-center gap-2 w-full px-4 py-2 text-sm text-red-600 hover:bg-red-50 transition-colors"
                    >
                      <Trash2 className="h-4 w-4" />
                      Delete Fund
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        
        <div className="space-y-3">
          <div className="flex items-center text-gray-600">
            <User className="h-4 w-4 mr-2" />
            <span className="text-sm">{fund.manager_name}</span>
          </div>
          
          {fund.strategy && (
            <div className="flex items-center text-gray-600">
              <Target className="h-4 w-4 mr-2" />
              <span className="text-sm">{fund.strategy}</span>
            </div>
          )}
          
          <div className="flex items-center text-gray-600">
            <Calendar className="h-4 w-4 mr-2" />
            <span className="text-sm">Created {formatDate(fund.created_at)}</span>
          </div>
        </div>
        
        <div className="mt-6 pt-4 border-t border-gray-200">
          <div className="flex justify-between items-center">
            <div>
              <p className="text-sm text-gray-600">Total Value</p>
              <p className="text-2xl font-bold text-gray-900">{formatCurrency(fund.total_value)}</p>
            </div>
            <div className="text-right">
              <p className="text-sm text-gray-600">Holdings</p>
              <p className="text-xl font-semibold text-gray-900">{fund.holdings_count}</p>
            </div>
          </div>
        </div>
      </div>
    </Link>

    {/* Delete Confirmation Modal */}
    {showDeleteConfirm && (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Delete Fund</h3>
          <p className="text-gray-600 mb-6">
            Are you sure you want to delete "{fund.name}"? This action cannot be undone and will also delete all associated holdings.
          </p>
          <div className="flex gap-3">
            <button
              onClick={handleCancelDelete}
              className="flex-1 px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
            >
              Cancel
            </button>
            <button
              onClick={handleConfirmDelete}
              disabled={deleteMutation.isPending}
              className="flex-1 px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 disabled:opacity-50 transition-colors"
            >
              {deleteMutation.isPending ? 'Deleting...' : 'Delete'}
            </button>
          </div>
        </div>
      </div>
    )}
  </div>
  )
}
