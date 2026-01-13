FROM python:3.11-slim

WORKDIR /app

# Install service dependencies
COPY api-gateway/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 👇 Install shared library
COPY shared-lib /shared-lib
RUN pip install /shared-lib

# Copy service code
COPY api-gateway/ .

EXPOSE 5000
CMD ["python", "app.py"]
