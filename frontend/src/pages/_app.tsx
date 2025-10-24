import '../styles/globals.css'
import type { AppProps } from 'next/app'
import Link from 'next/link'
import { useState, useEffect } from 'react'

function MyApp({ Component, pageProps }: AppProps) {
  const [favoritesCount, setFavoritesCount] = useState(0)

  // Update favorites count when component mounts and when storage changes
  useEffect(() => {
    const updateFavoritesCount = () => {
      const savedFavorites = localStorage.getItem('favorites')
      if (savedFavorites) {
        try {
          const favorites = JSON.parse(savedFavorites)
          setFavoritesCount(favorites.length)
        } catch (e) {
          console.error('Failed to parse favorites', e)
        }
      } else {
        setFavoritesCount(0)
      }
    }

    // Initial count
    updateFavoritesCount()

    // Listen for changes in localStorage
    const handleStorageChange = (e: StorageEvent) => {
      if (e.key === 'favorites') {
        updateFavoritesCount()
      }
    }

    window.addEventListener('storage', handleStorageChange)
    return () => {
      window.removeEventListener('storage', handleStorageChange)
    }
  }, [])

  return (
    <div>
      <nav className="bg-white shadow-sm">
        <div className="max-w-3xl mx-auto px-4">
          <div className="flex justify-between h-16">
            <div className="flex">
              <Link href="/" className="flex items-center text-lg font-semibold text-gray-800 hover:text-gray-600">
                PaperFinder
              </Link>
            </div>
            <div className="flex items-center space-x-4">
              <Link href="/" className="text-gray-600 hover:text-gray-900">
                Search
              </Link>
              <Link href="/favorites" className="text-gray-600 hover:text-gray-900 flex items-center">
                Favorites
                {favoritesCount > 0 && (
                  <span className="ml-1 bg-blue-100 text-blue-800 text-xs font-medium px-2 py-0.5 rounded-full">
                    {favoritesCount}
                  </span>
                )}
              </Link>
            </div>
          </div>
        </div>
      </nav>
      <main>
        <Component {...pageProps} />
      </main>
    </div>
  )
}

export default MyApp