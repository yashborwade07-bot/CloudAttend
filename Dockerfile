FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py db.py ap-south-1-bundle.pem ./

EXPOSE 5000

CMD ["python", "app.py"]
