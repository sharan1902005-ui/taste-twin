# Training

Training scripts and generated ML artifacts currently live under `backend/training/` so FastAPI can load them with simple relative paths during deployment.

Typical pipeline:

```powershell
python backend/training/run_preprocessing.py
python backend/training/scripts/train_svd.py
python backend/training/run_content_embeddings.py
python backend/training/run_taste_map.py
python backend/training/run_taste_twins.py
python backend/training/run_evaluation.py
```
