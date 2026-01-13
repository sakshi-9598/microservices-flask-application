FROM python:3.11-slim

WORKDIR /app

COPY order-service/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# 👇 Install shared library
COPY shared-lib /shared-lib
RUN pip install /shared-lib

COPY order-service/ .

EXPOSE 5003

CMD ["python", "app.py"]
