# GymnasticsJudge
Realtime judging for gymnastics.

https://zebcoding.github.io/GymnasticsJudge

## Backend

The Python API is split by responsibility:

- `backend/server.py` defines the FastAPI endpoints and starts the server.
- `backend/schemas.py` contains the API request and response models.
- `backend/gymnastics_judge.py` contains the routine judging engine.
- `backend/models.py` contains the routine state and deduction data classes.
- `backend/pose_utils.py` contains pose measurements and gesture detection.

To run the API locally:

```powershell
cd backend
python -m pip install -r requirements.txt
python server.py
```
