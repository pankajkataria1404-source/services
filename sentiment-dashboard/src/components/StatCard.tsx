import { SentimentStatistics } from '../services/sentimentService'

interface StatCardProps {
  title: string
  value: number
  percentage?: number
  icon: string
  color: 'blue' | 'green' | 'red' | 'yellow'
}

const colorClasses = {
  blue: 'bg-blue-500',
  green: 'bg-green-500',
  red: 'bg-red-500',
  yellow: 'bg-yellow-500',
}

const StatCard: React.FC<StatCardProps> = ({ title, value, percentage, icon, color }) => {
  return (
    <div className="bg-gray-800 rounded-lg p-6 border border-gray-700 hover:border-gray-600 transition-colors">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-gray-400 text-sm font-medium">{title}</p>
          <p className="text-3xl font-bold text-white mt-2">{value.toLocaleString()}</p>
          {percentage !== undefined && (
            <p className="text-sm text-gray-400 mt-1">{percentage.toFixed(1)}%</p>
          )}
        </div>
        <div className={`${colorClasses[color]} rounded-full p-4`}>
          <span className="text-3xl">{icon}</span>
        </div>
      </div>
    </div>
  )
}

export default StatCard

