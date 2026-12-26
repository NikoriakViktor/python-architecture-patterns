FROM python:3.14-slim

WORKDIR /srv
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

USER nobody
CMD ["fastapi", "run", "app/main.py", "--port", "8000"]
