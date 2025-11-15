import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts'
import { SentimentStatistics } from '../services/sentimentService'

interface SentimentPieChartProps {
  statistics: SentimentStatistics
}

const COLORS = {
  positive: '#10b981', // green
  negative: '#ef4444', // red
  neutral: '#eab308', // yellow
}

const SentimentPieChart: React.FC<SentimentPieChartProps> = ({ statistics }) => {
  const data = [
    { name: 'Positive', value: statistics.positiveCount, color: COLORS.positive },
    { name: 'Negative', value: statistics.negativeCount, color: COLORS.negative },
    { name: 'Neutral', value: statistics.neutralCount, color: COLORS.neutral },
  ].filter((item) => item.value > 0)

  return (
    <ResponsiveContainer width="100%" height={300}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          labelLine={false}
          label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
          outerRadius={100}
          fill="#8884d8"
          dataKey="value"
        >
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={entry.color} />
          ))}
        </Pie>
        <Tooltip />
        <Legend />
      </PieChart>
    </ResponsiveContainer>
  )
}

export default SentimentPieChart

