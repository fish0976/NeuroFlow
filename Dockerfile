FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/backend \
    _MNE_FAKE_HOME_DIR=/app/data/mne-config \
    MPLCONFIGDIR=/app/data/matplotlib-config

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY backend backend
COPY frontend frontend
COPY outputs/multi_subject_benchmark.json outputs/multi_subject_benchmark.json
RUN mkdir -p data/mne-config data/matplotlib-config

EXPOSE 8020
CMD ["python", "-m", "uvicorn", "app.fullstack_app:app", "--host", "0.0.0.0", "--port", "8020"]
