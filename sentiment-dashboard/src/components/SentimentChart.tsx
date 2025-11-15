import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { SentimentStatistics } from '../services/sentimentService'

interface SentimentChartProps {
  statistics: SentimentStatistics
}

const SentimentChart: React.FC<SentimentChartProps> = ({ statistics }) => {
  const data = [
    {
      name: 'Sentiment',
      Positive: statistics.positiveCount,
      Negative: statistics.negativeCount,
      Neutral: statistics.neutralCount,
    },
  ]

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
        <XAxis dataKey="name" stroke="#9ca3af" />
        <YAxis stroke="#9ca3af" />
        <Tooltip
          contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #374151', borderRadius: '8px' }}
        />
        <Legend />
        <Bar dataKey="Positive" fill="#10b981" radius={[8, 8, 0, 0]} />
        <Bar dataKey="Negative" fill="#ef4444" radius={[8, 8, 0, 0]} />
        <Bar dataKey="Neutral" fill="#eab308" radius={[8, 8, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}

export default SentimentChart

