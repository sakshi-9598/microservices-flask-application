FROM python:3.11-slim

WORKDIR /app

COPY product-service/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# 👇 Install shared library
COPY shared-lib /shared-lib
RUN pip install /shared-lib

COPY product-service/ .

EXPOSE 5002

CMD ["python", "app.py"]
