import { useQuery } from '@tanstack/react-query'
import { useAuth } from '../contexts/AuthContext'
import { sentimentService, SentimentStatistics } from '../services/sentimentService'
import SentimentChart from '../components/SentimentChart'
import SentimentPieChart from '../components/SentimentPieChart'
import SentimentTrends from '../components/SentimentTrends'
import SentimentTable from '../components/SentimentTable'
import StatCard from '../components/StatCard'
import toast from 'react-hot-toast'

const Dashboard = () => {
  const { user, logout } = useAuth()

  const { data: statistics, isLoading: statsLoading } = useQuery<SentimentStatistics>({
    queryKey: ['statistics'],
    queryFn: () => sentimentService.getStatistics(),
    refetchInterval: 30000, // Refetch every 30 seconds
    onError: (error: any) => {
      toast.error(error.message || 'Failed to load statistics')
    },
  })

  const { data: sentiments, isLoading: sentimentsLoading } = useQuery({
    queryKey: ['sentiments'],
    queryFn: () => sentimentService.getSentiments({ limit: 100 }),
    refetchInterval: 30000,
    onError: (error: any) => {
      toast.error(error.message || 'Failed to load sentiments')
    },
  })

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div>
              <h1 className="text-2xl font-bold text-white">Sentiment Analysis Dashboard</h1>
              <p className="text-sm text-gray-400">Welcome, {user?.username}</p>
            </div>
            <button
              onClick={logout}
              className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-md transition-colors"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Statistics Cards */}
        {statsLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="bg-gray-800 rounded-lg p-6 animate-pulse">
                <div className="h-4 bg-gray-700 rounded w-3/4 mb-4"></div>
                <div className="h-8 bg-gray-700 rounded w-1/2"></div>
              </div>
            ))}
          </div>
        ) : statistics ? (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <StatCard
              title="Total Records"
              value={statistics.totalRecords}
              icon="📊"
              color="blue"
            />
            <StatCard
              title="Positive"
              value={statistics.positiveCount}
              percentage={statistics.positivePercentage}
              icon="😊"
              color="green"
            />
            <StatCard
              title="Negative"
              value={statistics.negativeCount}
              percentage={statistics.negativePercentage}
              icon="😞"
              color="red"
            />
            <StatCard
              title="Neutral"
              value={statistics.neutralCount}
              percentage={statistics.neutralPercentage}
              icon="😐"
              color="yellow"
            />
          </div>
        ) : null}

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <div className="bg-gray-800 rounded-lg p-6">
            <h2 className="text-xl font-semibold text-white mb-4">Sentiment Distribution</h2>
            {statistics ? (
              <SentimentPieChart statistics={statistics} />
            ) : (
              <div className="h-64 flex items-center justify-center text-gray-400">
                Loading chart...
              </div>
            )}
          </div>

          <div className="bg-gray-800 rounded-lg p-6">
            <h2 className="text-xl font-semibold text-white mb-4">Sentiment Trends</h2>
            {sentiments ? (
              <SentimentTrends sentiments={sentiments} />
            ) : (
              <div className="h-64 flex items-center justify-center text-gray-400">
                Loading trends...
              </div>
            )}
          </div>
        </div>

        {/* Bar Chart */}
        <div className="bg-gray-800 rounded-lg p-6 mb-8">
          <h2 className="text-xl font-semibold text-white mb-4">Sentiment Comparison</h2>
          {statistics ? (
            <SentimentChart statistics={statistics} />
          ) : (
            <div className="h-64 flex items-center justify-center text-gray-400">
              Loading chart...
            </div>
          )}
        </div>

        {/* Sentiment Table */}
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-semibold text-white mb-4">Recent Sentiments</h2>
          {sentimentsLoading ? (
            <div className="flex items-center justify-center h-64 text-gray-400">
              Loading sentiments...
            </div>
          ) : sentiments && sentiments.length > 0 ? (
            <SentimentTable sentiments={sentiments} />
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-400">
              No sentiment data available
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

export default Dashboard

