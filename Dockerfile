FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip python3-venv colmap openscad libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt pyproject.toml README.md ./
COPY src ./src
COPY docker-entrypoint.sh /usr/local/bin/lumencad-entrypoint
RUN chmod 0755 /usr/local/bin/lumencad-entrypoint
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt \
    && /opt/venv/bin/pip install --no-cache-dir --no-deps .

ENV PATH="/opt/venv/bin:${PATH}"
# Cloud Run injects PORT (default 8080). Local Docker uses the same default.
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD python -c "import os,urllib.request; p=os.environ.get('PORT','8080'); urllib.request.urlopen(f'http://127.0.0.1:{p}/_stcore/health', timeout=3)" || exit 1
ENTRYPOINT ["/usr/local/bin/lumencad-entrypoint"]
CMD ["sh", "-c", "streamlit run src/lumencad/app.py --server.address=0.0.0.0 --server.port=${PORT:-8080} --server.headless=true"]
