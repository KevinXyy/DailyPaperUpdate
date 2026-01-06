# Paper Collection Website

An automated paper collection website that fetches AI and 3DCG papers from arXiv daily and displays them in a modern waterfall layout with calendar navigation.

## Features

- **Daily Automatic Collection**: Automatically fetches new papers from arXiv every day at 2 AM UTC
- **Smart Categories**: Collects papers from AI, Machine Learning, Computer Vision, Graphics, and related fields
- **Waterfall Layout**: Modern masonry-style layout using Masonic library
- **Calendar Navigation**: Browse past collections using an interactive calendar
- **Dark Mode**: Built-in dark/light theme support
- **Responsive Design**: Works beautifully on desktop, tablet, and mobile
- **Search**: Full-text search across paper titles and abstracts
- **Category Filtering**: Filter papers by arXiv categories

## Tech Stack

### Backend
- **FastAPI**: Modern, fast Python web framework
- **PostgreSQL**: Reliable database for paper storage
- **SQLAlchemy**: Async ORM for database operations
- **APScheduler**: Background task scheduling
- **arXiv API**: Paper source

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Masonic**: Masonry/waterfall layout
- **React DatePicker**: Calendar component
- **Lucide React**: Icon library
- **next-themes**: Dark mode support

## Project Structure

```
paper-collection-website/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   ├── db/             # Database configuration
│   │   └── main.py         # FastAPI app
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # Next.js App Router pages
│   │   ├── components/    # React components
│   │   ├── lib/           # Utilities and API client
│   │   └── hooks/         # Custom React hooks
│   ├── package.json
│   └── .env.local.example
│
└── docker/                # Docker configuration
    ├── docker-compose.yml
    ├── Dockerfile.backend
    └── Dockerfile.frontend
```

## Setup Instructions

### Option 1: Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   cd paper-collection-website
   ```

2. **Configure environment variables**

   Backend:
   ```bash
   cp backend/.env.example backend/.env
   # Edit backend/.env with your database credentials
   ```

   Frontend:
   ```bash
   cp frontend/.env.local.example frontend/.env.local
   ```

3. **Start all services**
   ```bash
   cd docker
   docker-compose up --build
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Option 2: Manual Setup

#### Backend Setup

1. **Install Python dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Set up PostgreSQL**
   ```bash
   # Create database
   createdb paper_collection

   # Or using psql
   psql -c "CREATE DATABASE paper_collection;"
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database URL
   ```

4. **Run the backend**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

#### Frontend Setup

1. **Install Node.js dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Configure environment**
   ```bash
   cp .env.local.example .env.local
   # Edit .env.local with your backend URL
   ```

3. **Run the frontend**
   ```bash
   npm run dev
   ```

4. **Access the application**
   - Open http://localhost:3000

## Manual Paper Collection

To manually trigger paper collection (instead of waiting for the scheduler):

```bash
cd backend

# Run the manual collection script
python -c "
import asyncio
from datetime import date
from app.services.arxiv_collector import ArXivCollector
from app.db import async_session_maker

async def collect():
    collector = ArXivCollector()
    async with async_session_maker() as db:
        papers = await collector.fetch_papers_by_date(date.today())
        count = await collector.save_papers(db, papers)
        print(f'Collected {count} papers')
    await collector.close()

asyncio.run(collect())
"
```

## API Endpoints

### Papers
- `GET /api/papers/latest` - Get latest papers
- `GET /api/papers/?date=YYYY-MM-DD` - Get papers by date
- `GET /api/papers/search?query=...` - Search papers
- `GET /api/papers/{arxiv_id}` - Get paper details

### Dates
- `GET /api/dates/` - Get available collection dates
- `GET /api/dates/range` - Get date range

### Health
- `GET /health` - Health check
- `GET /docs` - API documentation (Swagger UI)

## arXiv Categories Collected

The system collects papers from the following arXiv categories:

- `cs.AI` - Artificial Intelligence
- `cs.LG` - Machine Learning
- `cs.CV` - Computer Vision
- `cs.GR` - Graphics
- `cs.CL` - Computation and Language
- `cs.NE` - Neural and Evolutionary Computing
- `cs.RO` - Robotics
- `cs.SY` - Systems and Control

## Deployment

### Backend Deployment Options

1. **Railway** (Recommended)
   - Easy setup with built-in PostgreSQL
   - Automatic GitHub deployments
   - Free tier available

2. **Render**
   - Good free tier
   - Background worker support

3. **AWS/Google Cloud**
   - More control
   - Scalable

### Frontend Deployment Options

1. **Vercel** (Highly Recommended)
   - Best Next.js support
   - Automatic previews
   - Edge network
   - Generous free tier

2. **Netlify**
   - Easy setup
   - Good free tier

### Environment Variables for Production

**Backend:**
```bash
DATABASE_URL=postgresql+asyncpg://...
API_CORS_ORIGINS=https://yourdomain.com
SCHEDULER_ENABLED=true
```

**Frontend:**
```bash
NEXT_PUBLIC_API_URL=https://your-backend-api.com
```

## Development

### Running Tests

Backend:
```bash
cd backend
pytest
```

Frontend:
```bash
cd frontend
npm test
```

### Database Migrations

If you need to modify the database schema:

```bash
cd backend

# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Troubleshooting

### Papers not appearing

1. Check the scheduler is running:
   ```bash
   curl http://localhost:8000/health
   ```

2. Check collection logs in the database:
   ```sql
   SELECT * FROM collection_logs ORDER BY started_at DESC LIMIT 10;
   ```

3. Manually trigger collection to see errors:
   ```bash
   # See manual collection section above
   ```

### Frontend can't connect to backend

1. Verify backend is running:
   ```bash
   curl http://localhost:8000/api/papers/latest
   ```

2. Check CORS settings in backend `.env`

3. Verify `NEXT_PUBLIC_API_URL` in frontend `.env.local`

## Performance Optimization

- Database indexes are automatically created on `published_date` and `categories`
- Frontend uses virtualization via Masonic for smooth scrolling
- Images are lazy-loaded
- API responses are paginated (default 20 papers per page)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - feel free to use this project for your own purposes.

## Acknowledgments

- [arXiv](https://arxiv.org/) for providing the API
- [Masonic](https://github.com/jaredLunde/masonic) for the excellent masonry layout
- [Next.js](https://nextjs.org/) for the amazing React framework
