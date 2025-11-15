import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_SENTIMENT_SERVICE_URL || 'http://localhost:8082'

export interface SentimentData {
  id: number
  text: string
  sentiment: 'positive' | 'negative' | 'neutral'
  confidence: number
  createdAt: string
  source?: string
}

export interface SentimentStatistics {
  totalRecords: number
  positiveCount: number
  negativeCount: number
  neutralCount: number
  positivePercentage: number
  negativePercentage: number
  neutralPercentage: number
}

export interface SentimentQuery {
  sentiment?: 'positive' | 'negative' | 'neutral'
  startDate?: string
  endDate?: string
  limit?: number
  offset?: number
}

const getAuthToken = (): string | null => {
  return localStorage.getItem('token')
}

const getAuthHeaders = () => {
  const token = getAuthToken()
  return {
    'Content-Type': 'application/json',
    ...(token && { Authorization: `Bearer ${token}` }),
  }
}

export const sentimentService = {
  async getSentiments(query?: SentimentQuery): Promise<SentimentData[]> {
    try {
      const params = new URLSearchParams()
      if (query?.sentiment) {
        // Convert lowercase to uppercase for backend
        const sentimentLabel = query.sentiment.toUpperCase()
        params.append('sentimentLabel', sentimentLabel)
      }
      if (query?.limit) params.append('size', query.limit.toString())
      if (query?.offset) params.append('page', Math.floor((query.offset || 0) / (query.limit || 20)).toString())

      const response = await axios.get<any>(
        `${API_BASE_URL}/api/pipeline/sentiments?${params.toString()}`,
        {
          headers: getAuthHeaders(),
        }
      )
      
      // Backend returns paginated response, extract content array
      const sentiments = response.data.content || response.data
      
      // Map backend format to frontend format
      return Array.isArray(sentiments) ? sentiments.map((item: any) => ({
        id: item.id,
        text: item.text,
        sentiment: item.sentimentLabel?.toLowerCase() || 'neutral',
        confidence: Math.abs(item.sentimentScore || 0),
        createdAt: item.createdAt || item.date,
        source: item.source,
      })) : []
    } catch (error: any) {
      if (error.response?.status === 401) {
        throw new Error('Authentication required. Please login again.')
      }
      if (error.response) {
        throw new Error(error.response.data.message || 'Failed to fetch sentiments')
      }
      throw new Error('Network error. Please check if sentiment-data-service is running.')
    }
  },

  async getStatistics(): Promise<SentimentStatistics> {
    try {
      const response = await axios.get<SentimentStatistics>(
        `${API_BASE_URL}/api/pipeline/statistics`,
        {
          headers: getAuthHeaders(),
        }
      )
      return response.data
    } catch (error: any) {
      if (error.response?.status === 401) {
        throw new Error('Authentication required. Please login again.')
      }
      if (error.response) {
        throw new Error(error.response.data.message || 'Failed to fetch statistics')
      }
      throw new Error('Network error. Please check if sentiment-data-service is running.')
    }
  },

  async getSentimentTrends(startDate?: string, endDate?: string): Promise<any[]> {
    try {
      const params = new URLSearchParams()
      if (startDate) params.append('startDate', startDate)
      if (endDate) params.append('endDate', endDate)

      const response = await axios.get<any[]>(
        `${API_BASE_URL}/api/pipeline/trends?${params.toString()}`,
        {
          headers: getAuthHeaders(),
        }
      )
      return response.data
    } catch (error: any) {
      if (error.response?.status === 401) {
        throw new Error('Authentication required. Please login again.')
      }
      // If trends endpoint doesn't exist, return empty array
      if (error.response?.status === 404) {
        return []
      }
      throw new Error('Failed to fetch trends')
    }
  },
}

