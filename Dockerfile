FROM python:3.12.10-slim

WORKDIR /app

COPY src/requirements/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "-m", "src.clients.tg_bot.main"]
