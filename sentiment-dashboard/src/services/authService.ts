import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_AUTH_SERVICE_URL || 'http://localhost:8080'

interface LoginResponse {
  token: string
  user: {
    username: string
    email: string
  }
}

export const authService = {
  async login(username: string, password: string): Promise<LoginResponse> {
    try {
      const response = await axios.post<LoginResponse>(
        `${API_BASE_URL}/api/auth/login`,
        { username, password },
        {
          headers: {
            'Content-Type': 'application/json',
          },
        }
      )
      return response.data
    } catch (error: any) {
      if (error.response) {
        throw new Error(error.response.data.message || 'Login failed')
      }
      throw new Error('Network error. Please check if authservice is running.')
    }
  },

  async register(username: string, email: string, password: string): Promise<void> {
    try {
      await axios.post(
        `${API_BASE_URL}/api/auth/register`,
        { username, email, password },
        {
          headers: {
            'Content-Type': 'application/json',
          },
        }
      )
    } catch (error: any) {
      if (error.response) {
        throw new Error(error.response.data.message || 'Registration failed')
      }
      throw new Error('Network error. Please check if authservice is running.')
    }
  },
}

