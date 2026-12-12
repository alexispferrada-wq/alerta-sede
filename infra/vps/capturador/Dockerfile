FROM python:3.12-alpine

WORKDIR /app
RUN pip install --no-cache-dir "psycopg[binary]" tzdata

COPY capturar_clima_pg.py capturar_noticias.py capturar_oficiales.py ./

CMD ["python", "-u", "capturar_clima_pg.py"]
