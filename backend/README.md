# AgriSmart Backend - Local Development

## Quick Start

1. **Start Backend Server:**
   ```bash
   cd backend
   run.bat
   ```

2. **Start Frontend:**
   ```bash
   cd "agrismartfinal _frontend/agrismart[1]/agrismart"
   npm start
   ```

## API Endpoints

- **Backend:** http://localhost:8000
- **Frontend:** http://localhost:3000
- **API Docs:** http://localhost:8000/docs

## Demo Login Credentials

- **Email:** farmer@agrismart.com
- **Password:** harvest2024

## Available Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `GET /api/auth/me` - Get current user info

### Dashboard
- `GET /api/dashboard/stats` - Dashboard statistics
- `GET /api/dashboard/analytics` - Crop analytics
- `GET /api/dashboard/overview` - Dashboard overview

### Predictions
- `POST /api/predictions/yield` - Crop yield prediction
- `POST /api/predictions/pest` - Pest detection

### Health Check
- `GET /api/health` - Server health status

## Features

✅ CORS enabled for localhost:3000
✅ JWT authentication
✅ Mock ML predictions
✅ Dashboard analytics
✅ User management
✅ Auto-reload development server
