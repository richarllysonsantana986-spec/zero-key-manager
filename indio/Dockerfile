FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py ./main.py
RUN mkdir -p app && cp main.py app/main.py && touch app/__init__.py
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port $PORT"]
