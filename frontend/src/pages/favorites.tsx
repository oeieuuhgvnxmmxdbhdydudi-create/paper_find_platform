import React, { useState, useEffect } from 'react'
import PaperCard from '../components/PaperCard'
import Link from 'next/link'

export default function Favorites() {
  const [favorites, setFavorites] = useState<any[]>([])

  // Load favorites from localStorage on component mount
  useEffect(() => {
    const savedFavorites = localStorage.getItem('favorites')
    if (savedFavorites) {
      try {
        setFavorites(JSON.parse(savedFavorites))
      } catch (e) {
        console.error('Failed to parse favorites', e)
      }
    }
  }, [])

  // Save favorites to localStorage whenever they change
  useEffect(() => {
    localStorage.setItem('favorites', JSON.stringify(favorites))
  }, [favorites])

  const toggleFavorite = (paper: any) => {
    const isFavorite = favorites.some(fav => fav.id === paper.id)
    if (isFavorite) {
      // Remove from favorites
      setFavorites(favorites.filter(fav => fav.id !== paper.id))
    } else {
      // Add to favorites
      setFavorites([...favorites, paper])
    }
  }

  const isFavorite = (paper: any) => {
    return favorites.some(fav => fav.id === paper.id)
  }

  const clearAll = () => {
    if (confirm('Are you sure you want to clear all favorites?')) {
      setFavorites([])
    }
  }

  const exportAsMarkdown = () => {
    const ids = favorites.map(p => p.id).join(',')
    const baseUrl = process.env.NEXT_PUBLIC_BACKEND_URL || ''
    window.open(`${baseUrl}/api/export/markdown?ids=${encodeURIComponent(ids)}`, '_blank')
  }

  const exportAsBibtex = () => {
    const ids = favorites.map(p => p.id).join(',')
    const baseUrl = process.env.NEXT_PUBLIC_BACKEND_URL || ''
    window.open(`${baseUrl}/api/export/bibtex?ids=${encodeURIComponent(ids)}`, '_blank')
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-3xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-bold">Favorites</h1>
          <Link href="/" className="text-blue-600 hover:underline">
            ← Back to Search
          </Link>
        </div>

        {favorites.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-gray-600 mb-4">You have no favorite papers yet.</p>
            <Link href="/" className="text-blue-600 hover:underline">
              Start searching for papers
            </Link>
          </div>
        ) : (
          <div>
            <div className="flex justify-between items-center mb-4">
              <p className="text-gray-600">
                Showing {favorites.length} {favorites.length === 1 ? 'paper' : 'papers'}
              </p>
              <div className="flex space-x-2">
                <button 
                  onClick={exportAsMarkdown}
                  className="text-sm bg-gray-200 hover:bg-gray-300 text-gray-800 px-3 py-1 rounded"
                >
                  Export Markdown
                </button>
                <button 
                  onClick={exportAsBibtex}
                  className="text-sm bg-gray-200 hover:bg-gray-300 text-gray-800 px-3 py-1 rounded"
                >
                  Export BibTeX
                </button>
                <button 
                  onClick={clearAll}
                  className="text-sm text-red-600 hover:text-red-800"
                >
                  Clear All
                </button>
              </div>
            </div>
            
            <div className="space-y-4">
              {favorites.map((paper) => (
                <PaperCard 
                  key={paper.id} 
                  paper={paper} 
                  onToggleFavorite={toggleFavorite}
                  isFavorite={isFavorite(paper)}
                />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}