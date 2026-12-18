FROM python:3.15-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
# Verfügbare Sicherheitsupdates des Basis-Images einspielen
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*
RUN useradd --system --uid 10001 --no-create-home appuser
WORKDIR /srv
COPY requirements.txt .
# pip wird zur Laufzeit nicht gebraucht und vergrößert nur die Angriffsfläche
RUN pip install --no-cache-dir -r requirements.txt && pip uninstall -y pip
COPY app ./app
USER 10001
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/healthz')"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
