# 🎮 CodeQuest AI

> An AI-powered coding game platform that teaches programming through interactive gameplay, adaptive challenges, AI tutoring, and real-time competitions.

## 🚀 Features

- **6 Game Modes**: Code Maze, Bug Hunter, Algo Rush, Syntax Clash, Build & Run, AI Duel
- **AI Tutor Engine**: Real-time code analysis, personalized feedback, adaptive difficulty
- **Gamification**: XP, levels, badges, leaderboards, achievements
- **Learning Paths**: Personalized curriculum based on skill assessment
- **Real-time Battles**: Player vs player coding competitions

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│              React + Tailwind + Three.js                     │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                     API Gateway                              │
│                    FastAPI + WebSocket                       │
└───────┬─────────────┬─────────────┬─────────────┬───────────┘
        │             │             │             │
        ▼             ▼             ▼             ▼
┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐
│   Auth    │ │   Game    │ │    AI     │ │  Learning │
│  Service  │ │  Engine   │ │   Tutor   │ │   Path    │
└───────────┘ └───────────┘ └───────────┘ └───────────┘
        │             │             │             │
        └─────────────┴─────────────┴─────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              MongoDB Atlas/Compass + Redis (Optional)        │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
codequests/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/            # API Routes
│   │   ├── core/           # Core configs (MongoDB, Redis, Security)
│   │   ├── models/         # Beanie ODM documents
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utilities
│   ├── ai_engine/          # AI Tutor Engine
│   │   ├── analyzer/       # Code analysis
│   │   ├── feedback/       # Feedback generation
│   │   └── difficulty/     # Adaptive difficulty
│   └── game_engine/        # Game Systems
│       ├── modes/          # Game modes
│       ├── scoring/        # XP & rewards
│       └── challenges/     # Challenge generator
├── frontend/               # React Frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── pages/          # Page components
│   │   ├── hooks/          # Custom hooks
│   │   ├── services/       # API services
│   │   └── store/          # State management
│   └── public/
└── docker/                 # Docker configs
```

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, Tailwind CSS, Three.js, Zustand |
| Backend | Python 3.11, FastAPI, Beanie ODM, Motor |
| AI Engine | OpenAI GPT-4, AST Analysis, Custom Models |
| Database | MongoDB Atlas/Compass (NoSQL - No SQL databases used) |
| Caching | Redis (Optional) |
| Real-time | WebSockets |

## 🚀 Quick Start (Local Development - No Docker)

### Prerequisites
- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **MongoDB** - Choose one:
  - **MongoDB Atlas (Recommended)** - [Free Tier](https://www.mongodb.com/cloud/atlas/register)
  - **MongoDB Compass (Local)** - [Download](https://www.mongodb.com/try/download/compass)
- **Redis (Optional)** - [Download](https://redis.io/download/) or skip for now

### Step 1: MongoDB Setup

#### Option A: MongoDB Atlas (Recommended - Cloud)

1. **Create a free account** at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register)

2. **Create a cluster**:
   - Choose the free M0 tier
   - Select your preferred region
   - Name your cluster (e.g., `codequest-cluster`)

3. **Create database user**:
   - Go to Database Access
   - Add new database user
   - Choose password authentication
   - Save username and password

4. **Configure network access**:
   - Go to Network Access
   - Add IP Address
   - For development, click "Allow Access from Anywhere" (0.0.0.0/0)
   - In production, restrict to specific IPs

5. **Get connection string**:
   - Click "Connect" on your cluster
   - Choose "Connect your application"
   - Copy the connection string
   - Replace `<password>` with your database user password
   - Replace `<database>` with `codequest`

#### Option B: Local MongoDB with Compass

1. **Download and install** [MongoDB Community Server](https://www.mongodb.com/try/download/community)

2. **Download and install** [MongoDB Compass](https://www.mongodb.com/try/download/compass)

3. **Start MongoDB**:
   - Windows: MongoDB usually runs as a service automatically
   - Or run: `mongod --dbpath="C:\data\db"`

4. **Connect with Compass**:
   - Open MongoDB Compass 
   - Connect to: `mongodb://localhost:27017`
   - Create database: `codequest`

### Step 2: Backend Setup

```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
copy .env.example .env

# Edit .env file with your MongoDB connection string
notepad .env
```

**Important**: Update the `.env` file with your MongoDB connection string:

For MongoDB Atlas:
```env
MONGODB_URL=mongodb+srv://your-username:your-password@cluster0.xxxxx.mongodb.net/codequest?retryWrites=true&w=majority
```

For local MongoDB:
```env
MONGODB_URL=mongodb://localhost:27017/codequest
```

**Optional OpenAI Setup** (for AI features):
- Get API key from [OpenAI Platform](https://platform.openai.com/api-keys)
- Add to `.env`: `OPENAI_API_KEY=sk-your-key-here`

```powershell
# Run the backend server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use the provided script:
```powershell
.\run.ps1
```

The backend will be available at: http://localhost:8000

API Documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Step 3: Frontend Setup

Open a new terminal:

```powershell
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create .env file from example
copy .env.example .env

# Start development server
npm run dev
```

Or use the provided script:
```powershell
.\run.ps1
```

The frontend will be available at: http://localhost:5173

### Step 4: Verify Setup

1. **Check backend health**: http://localhost:8000/api/health
2. **Check API docs**: http://localhost:8000/docs
3. **Open frontend**: http://localhost:5173

## 📖 API Documentation

Once running, access:
- **Swagger UI**: http://localhost:8000/docs (Interactive API testing)
- **ReDoc**: http://localhost:8000/redoc (Clean documentation)

## 🎮 Game Modes

| Mode | Description | Skills |
|------|-------------|--------|
| Code Maze | Navigate through logic puzzles | Loops, Conditionals |
| Bug Hunter | Find and fix bugs in code | Debugging |
| Algo Rush | Solve algorithm challenges | DSA, Problem Solving |
| Syntax Clash | Fix syntax errors quickly | Language Syntax |
| Build & Run | Complete mini projects | Full-stack Development |
| AI Duel | Real-time PvP battles | Speed, Accuracy |

## 🔧 Development Scripts

### Backend

```powershell
# Run server
python -m uvicorn app.main:app --reload

# Run tests
pytest

# Format code
black app/

# Lint
pylint app/

# Type check
mypy app/
```

### Frontend

```powershell
# Development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint
npm run lint
```

## 🗄️ Database Management

### MongoDB Compass

1. **Connect to your database**:
   - Open MongoDB Compass
   - Use your connection string

2. **Browse collections**:
   - View users, challenges, submissions, etc.
   - Use the GUI to query and modify data

3. **Create indexes** (for better performance):
   - The app will create them automatically on startup
   - Or create manually in Compass

### Seed Data

To populate your database with initial data:

```powershell
cd backend
python -m app.scripts.seed_data
```

## 🐛 Troubleshooting

### Backend Issues

**Issue**: `ModuleNotFoundError: No module named 'app'`
```powershell
# Make sure you're in the backend directory
cd backend
# Activate virtual environment
.\venv\Scripts\Activate.ps1
```

**Issue**: `MongoDB connection failed`
- Check your `MONGODB_URL` in `.env`
- Verify MongoDB is running (local) or accessible (Atlas)
- Check network access settings in MongoDB Atlas
- Ensure password doesn't contain special characters (URL encode if needed)

**Issue**: `Redis connection failed`
- Redis is optional - the app will work without it
- Comment out or remove `REDIS_URL` from `.env` if not using Redis

### Frontend Issues

**Issue**: `Cannot connect to backend`
- Ensure backend is running on port 8000
- Check `VITE_API_URL` in frontend `.env`
- Check CORS settings in backend `.env`

**Issue**: `npm install` fails
```powershell
# Clear npm cache
npm cache clean --force
# Delete node_modules and package-lock.json
rm -r node_modules, package-lock.json
# Reinstall
npm install
```

## 🚀 Production Deployment

### Backend

1. **Set production environment variables**
2. **Update SECRET_KEY and JWT_SECRET_KEY** with secure random strings
3. **Use MongoDB Atlas** for production database
4. **Enable Redis** for caching (recommended)
5. **Set DEBUG=false**
6. **Configure proper CORS_ORIGINS**

Run with:
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend

```powershell
npm run build
```

Deploy the `dist` folder to:
- Vercel
- Netlify
- AWS S3 + CloudFront
- Any static hosting service

## 🔒 Security

- Always use strong passwords for MongoDB
- Keep API keys secure (never commit to git)
- Use environment variables for sensitive data
- Enable MongoDB authentication in production
- Use HTTPS in production
- Regularly update dependencies

## 📄 License

MIT License - see [LICENSE](LICENSE)

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📮 Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review API docs at `/docs`

---

Made with ❤️ for students learning to code
