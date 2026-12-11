# GymnasticsJudge
Realtime judging for gymnastics.

https://zebcoding.github.io/GymnasticsJudge

## GitHub Pages app

`index.html` is the browser-only judge served by GitHub Pages. It performs judging in the browser and needs camera permission.

Allow camera access, click **Ready for Routine**, then raise one arm straight overhead and hold briefly to begin the routine.

The circle counter tracks full rotations of the gymnast's legs around the mushroom; side-to-side swings alone do not count.

`index_backend.html` is the alternate frontend that sends pose data to the local Python API at `http://localhost:8000/api`.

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
