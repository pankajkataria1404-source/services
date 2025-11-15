import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { SentimentData } from '../services/sentimentService'
import { format, parseISO } from 'date-fns'

interface SentimentTrendsProps {
  sentiments: SentimentData[]
}

const SentimentTrends: React.FC<SentimentTrendsProps> = ({ sentiments }) => {
  // Group sentiments by date
  const trends = sentiments.reduce((acc, sentiment) => {
    const date = format(parseISO(sentiment.createdAt), 'yyyy-MM-dd')
    if (!acc[date]) {
      acc[date] = { date, positive: 0, negative: 0, neutral: 0 }
    }
    acc[date][sentiment.sentiment] = (acc[date][sentiment.sentiment] || 0) + 1
    return acc
  }, {} as Record<string, { date: string; positive: number; negative: number; neutral: number }>)

  const data = Object.values(trends).sort((a, b) => a.date.localeCompare(b.date))

  if (data.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center text-gray-400">
        No trend data available
      </div>
    )
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
        <XAxis
          dataKey="date"
          stroke="#9ca3af"
          tickFormatter={(value) => format(parseISO(value), 'MMM dd')}
        />
        <YAxis stroke="#9ca3af" />
        <Tooltip
          contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #374151', borderRadius: '8px' }}
          labelFormatter={(value) => format(parseISO(value), 'MMM dd, yyyy')}
        />
        <Legend />
        <Line type="monotone" dataKey="positive" stroke="#10b981" strokeWidth={2} name="Positive" />
        <Line type="monotone" dataKey="negative" stroke="#ef4444" strokeWidth={2} name="Negative" />
        <Line type="monotone" dataKey="neutral" stroke="#eab308" strokeWidth={2} name="Neutral" />
      </LineChart>
    </ResponsiveContainer>
  )
}

export default SentimentTrends

