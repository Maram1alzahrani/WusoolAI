# Wusool API + web app. The bundled processed outputs are copied into the image.
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY wusool ./wusool
COPY web ./web
COPY artifacts ./artifacts
COPY data/processed ./data/processed
RUN useradd -m app && chown -R app /app/artifacts
USER app
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')"
CMD ["uvicorn", "wusool.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
