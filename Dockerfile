FROM python:3.12-slim

RUN apt-get update && apt-get install -y unixodbc odbc-postgresql && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 2000

CMD ["python", "manager_app.py"]
