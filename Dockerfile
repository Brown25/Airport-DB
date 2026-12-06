FROM python:3.12-slim

RUN apt-get update && apt-get install -y unixodbc odbc-postgresql && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Listen on all interfaces so the published port works; never run the debugger in a container.
ENV APP_HOST=0.0.0.0 \
    APP_PORT=5001 \
    APP_DEBUG=0

EXPOSE 5001

CMD ["python", "manager_app.py"]
