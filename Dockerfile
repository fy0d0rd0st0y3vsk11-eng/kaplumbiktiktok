FROM mcr.microsoft.com/playwright/python:v1.42.0-jammy

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Playwright tarayıcılarını ve sistem bağımlılıklarını kur
RUN playwright install chromium
RUN playwright install-deps chromium

COPY . .

# Bot arka planda çalışacağı için CMD ile başlatıyoruz
CMD ["python", "main.py"]
