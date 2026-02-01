# Playto Community Feed

A robust community feed prototype featuring threaded comments (Reddit-style) and a dynamic "Last 24h" Leaderboard.

## Tech Stack
- **Backend**: Django & Django REST Framework
- **Frontend**: React + Tailwind CSS
- **Database**: SQLite (Default)
- **Key Features**: 
  - Optimized N+1 Query Handling for nested comments.
  - Race-condition proof "Like" system.
  - Efficient Leaderboard aggregation.

---

## 🚀 Quick Start (Docker - Recommended)

If you have Docker installed, you can spin up the entire stack with one command:

```bash
docker-compose up --build
```
- **Frontend**: [http://localhost:5173](http://localhost:5173)
- **Backend API**: [http://localhost:8000](http://localhost:8000)

---

## 🛠 Manual Setup

### 1. Backend

```bash
# Navigate to project root
cd playto

# Create virtual env
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Seed Data (Creates users alice/bob/charlie... and sample posts)
python manage.py seed
# Or just create a superuser manually
python manage.py createsuperuser

# Run Server
python manage.py runserver
```

### 2. Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run Dev Server
npm run dev
```

---

## 🧪 Testing

We have a robust test suite ensuring the Leaderboard logic acts securely and accurately.

```bash
python manage.py test feed
```

## 📖 Architecture Notes

See [EXPLAINER.md](EXPLAINER.md) for details on:
- How we solved the N+1 problem for comments.
- How the Leaderboard aggregation works efficiently.
- Why we chose this specific data model.
