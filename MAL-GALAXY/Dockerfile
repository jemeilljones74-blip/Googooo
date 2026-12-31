FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY control-plane ./control-plane
ENV PORT=8000
EXPOSE 8000
CMD ["sh","-c","uvicorn control-plane.main:app --host 0.0.0.0 --port ${PORT}"]
