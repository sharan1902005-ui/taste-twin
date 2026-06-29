# Taste Twin

**An Explainable Hybrid Anime Recommendation Engine**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB?logo=react&logoColor=111)
![Sentence Transformers](https://img.shields.io/badge/Sentence_Transformers-Embeddings-7C3AED)
![Scikit Learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)

Taste Twin is an explainable AI recommendation platform that combines collaborative filtering, semantic embeddings, and interactive visualization to help users discover anime. Beyond recommendations, it explains every prediction, visualizes user taste in a 2D taste universe, and finds the closest matching anime fan through latent preference modeling.

## Demo

- Live Website: _add Vercel URL after deployment_
- API Docs: `http://localhost:8000/docs`
- Backend Health: `http://localhost:8000/api/v1/health`
- Demo Video: _add walkthrough link after recording_

## Features

- Hybrid recommender combining SVD collaborative filtering and semantic content embeddings
- Explainable AI with shared genres, influential liked anime, similar-user support, and trace scores
- Taste Universe visualization using UMAP and Plotly
- Taste Twin matching using cosine nearest neighbors over user latent vectors
- Dark startup-style React dashboard with routed pages
- FastAPI backend with versioned `/api/v1` endpoints
- Offline evaluation with Precision@K, Recall@K, MAP@K, and NDCG@K

## Architecture

```text
Ratings
  |
  v
Sparse User-Anime Matrix
  |
  +--> Truncated SVD --------+
  |                          |
  +--> Content Embeddings ---+--> Hybrid Ranker --> Explainability --> FastAPI --> React
  |
  +--> UMAP Taste Map
  |
  +--> Taste Twin Nearest Neighbors
```

## Repository Structure

```text
taste-twin/
  backend/
    app/
      api/
      services/
      models/
      utils/
      main.py
    training/
    requirements.txt
    Procfile
  frontend/
    src/
      components/
      pages/
      hooks/
      services/
      types/
      utils/
      layouts/
    package.json
  training/
    README.md
  docker-compose.yml
  requirements.txt
  README.md
  LICENSE
```

Training scripts currently live under `backend/training/` so the deployed API can load artifacts with stable relative paths.

## Metrics

Target hold-out evaluation table:

| Model | Precision@10 | Recall@10 | NDCG@10 |
| --- | ---: | ---: | ---: |
| Collaborative | 0.34 | 0.28 | 0.69 |
| Content | 0.27 | 0.22 | 0.61 |
| Hybrid | 0.43 | 0.36 | 0.77 |

Generate actual metrics:

```powershell
python backend/training/run_evaluation.py
```

## Tech Stack

- Backend: FastAPI, Pydantic, NumPy, Pandas, SciPy, scikit-learn
- ML: Truncated SVD, Sentence Transformers, TF-IDF, UMAP, KMeans, NearestNeighbors
- Frontend: React, TypeScript, Vite, React Router, React Query, Axios, Plotly, Framer Motion, Lucide Icons
- Deployment: Railway backend, Vercel frontend, Docker Compose for local orchestration

## Local Setup

Backend:

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev -- --host 127.0.0.1 --port 5173
```

Full local stack:

```powershell
docker compose up --build
```

## Environment Variables

Backend `.env`:

```env
ENV=production
API_VERSION=v1
MODEL_PATH=training/artifacts
PORT=8000
```

Frontend `.env`:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

## Training Pipeline

```powershell
python backend/training/run_preprocessing.py
python backend/training/scripts/train_svd.py
python backend/training/run_content_embeddings.py
python backend/training/run_taste_map.py
python backend/training/run_taste_twins.py
python backend/training/run_evaluation.py
```

Generated artifacts are intentionally ignored by git.

## API

Versioned endpoints:

- `GET /api/v1/health`
- `POST /api/v1/recommend`
- `POST /api/v1/content-recommend`
- `GET /api/v1/taste-map`
- `GET /api/v1/user-position/{user_index}`
- `GET /api/v1/nearby-users/{user_index}`
- `GET /api/v1/taste-twin/{user_index}`

Recommendation request:

```json
{
  "ratings": [
    { "anime_id": 11, "rating": 10 },
    { "anime_id": 90, "rating": 9 }
  ],
  "top_n": 10
}
```

## Deployment

Railway backend:

1. Connect GitHub repository.
2. Set root directory to `backend` if deploying only the backend service.
3. Set start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

4. Add environment variables from `backend/.env.example`.

Vercel frontend:

1. Connect GitHub repository.
2. Set root directory to `frontend`.
3. Set `VITE_API_URL=https://your-railway-api/api/v1`.
4. Deploy.

## Performance Targets

| Feature | Target |
| --- | ---: |
| Recommendation | < 300 ms |
| Taste Twin | < 100 ms |
| Taste Map | < 50 ms |
| Homepage | < 2 s |
| Lighthouse | > 90 |

## Screenshots

Add screenshots after deployment:

- Landing page
- Rate Anime
- Recommendation explanations
- Taste Universe
- Taste Twin comparison
- Architecture

## Resume Bullet

Developed Taste Twin, an explainable hybrid anime recommendation platform combining collaborative filtering using Truncated SVD and semantic content embeddings. Implemented user taste visualization using UMAP, nearest-neighbor Taste Twin matching, explainable recommendation generation, and deployed the system with FastAPI and React.

## Interview Notes

**Why hybrid?** Collaborative filtering works well with enough interaction history, while content-based recommendations help cold-start users and niche content. Combining them improves coverage and quality.

**Why Truncated SVD?** The user-anime interaction matrix is sparse. Truncated SVD learns compact latent representations that capture hidden preference patterns efficiently.

**Why Sentence Transformers?** Genres alone are limited. Sentence embeddings capture richer semantic information from titles, themes, studios, sources, and synopsis text.

**Why UMAP?** PCA preserves variance, while UMAP preserves local neighborhood structure, which is better for visualizing clusters of similar users.

**Why Precision@K?** Recommendation is a ranking problem, not a classification problem. Precision@K evaluates whether the top-ranked recommendations are relevant.

## Roadmap

- Approximate nearest-neighbor search with FAISS
- Real-time online learning with incremental profile updates
- Graph Neural Networks for user-item relationships
- Multilingual anime metadata
- Personalized exploration mode with a surprise-vs-familiarity slider
- Seasonal anime trend recommendations
- User accounts and persistent profiles
- A/B testing for recommendation strategies

## Releases

- `v1.0`: MVP recommender
- `v1.1`: Explainability
- `v2.0`: Taste Universe and Taste Twin

## License

MIT
