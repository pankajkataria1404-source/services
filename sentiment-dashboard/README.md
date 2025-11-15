# Sentiment Analysis Dashboard

A modern React.js dashboard for visualizing sentiment analysis data from the sentiment-data-service.

## Features

- 🔐 **Authentication** - Integrated with authservice for secure login
- 📊 **Real-time Statistics** - View sentiment counts and percentages
- 📈 **Interactive Charts** - Pie charts, bar charts, and trend lines
- 📋 **Data Table** - Browse recent sentiment data
- 🎨 **Modern UI** - Beautiful dark theme with Tailwind CSS
- ⚡ **Fast** - Built with Vite and React 18

## Prerequisites

- Node.js 18+ and npm
- Running authservice (default: http://localhost:8080)
- Running sentiment-data-service (default: http://localhost:8082)

## Installation

1. Install dependencies:
```bash
npm install
```

2. Create `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

3. Update `.env` with your service URLs if different from defaults:
```env
VITE_AUTH_SERVICE_URL=http://localhost:8080
VITE_SENTIMENT_SERVICE_URL=http://localhost:8082
```

## Development

Start the development server:
```bash
npm run dev
```

The dashboard will be available at `http://localhost:3000`

## Build

Build for production:
```bash
npm run build
```

The production build will be in the `dist` directory.

## Usage

1. **Login**: Use your authservice credentials to login
2. **Dashboard**: View sentiment statistics and charts
3. **Data**: Browse recent sentiment data in the table

## API Integration

### Auth Service
- Login: `POST /api/auth/login`
- Register: `POST /api/auth/register`

### Sentiment Data Service
- Get Sentiments: `GET /api/pipeline/sentiments`
- Get Statistics: `GET /api/pipeline/statistics`
- All endpoints require JWT authentication

## Project Structure

```
sentiment-dashboard/
├── src/
│   ├── components/      # React components
│   ├── contexts/         # React contexts (Auth)
│   ├── pages/           # Page components
│   ├── services/        # API service layer
│   └── App.tsx          # Main app component
├── public/              # Static assets
└── package.json         # Dependencies
```

## Technologies

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Recharts** - Chart library
- **React Router** - Routing
- **TanStack Query** - Data fetching
- **Axios** - HTTP client

## License

MIT

