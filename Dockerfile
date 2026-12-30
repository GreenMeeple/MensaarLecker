FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Europe/Berlin

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mensaar/ ./mensaar/
COPY data/ ./data/
COPY Mensaar_scraper.py bot_src.py telegram_bot.py ./

CMD ["python", "telegram_bot.py"]
