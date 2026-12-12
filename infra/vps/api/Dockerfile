FROM python:3.12-alpine

WORKDIR /app
RUN pip install --no-cache-dir "psycopg[binary]" pillow

COPY api_semaforo.py ./

CMD ["python", "-u", "api_semaforo.py"]
