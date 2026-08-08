# Text-to-SQL Workspace

This repository contains the backend and frontend for the Text-to-SQL system.

## Frontend

The frontend is a Next.js (TypeScript) application.

### Installation

1. Navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```

### Development

To run the frontend locally:
```bash
npm run dev
```
The application will be available at [http://localhost:3000](http://localhost:3000).

### Production Build

To build the frontend for production:
```bash
npm run build
npm start
```

## Backend API

A thin HTTP adapter has been added to expose the existing Text-to-SQL pipeline over an API.

### Environment Setup

Copy `.env.example` to `.env` and provide your credentials:
```bash
cp .env.example .env
```

### Starting the API

Ensure your Python virtual environment is activated, then run:

```bash
uvicorn api.app:app --host 127.0.0.1 --port 8000
```

The API will be available at [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Environment Variables

### Backend

Configure the required variables in `.env` based on `.env.example`:
- `DATABASE_URL`: PostgreSQL connection string.
- `MISTRAL_API_KEY`: API key for Mistral AI LLM service.

### Frontend

Create a `.env.local` in the `frontend` directory if the API runs on a different URL:
```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```
