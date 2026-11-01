# Base pinned by digest and dependencies locked with constraints.txt (Part 23 R56): one build serves kind and GKE.
# python:3.11-slim as of 2026-10-21 (Python 3.11.17, Debian trixie); same layers as the K2 gate-3 image.
FROM python:3.11-slim@sha256:b7a9e5f6a93d6d4a31f129bbd4bdee69efccb6ded0fb230d78aafaf37af98377
WORKDIR /app
COPY requirements.txt constraints.txt ./
RUN pip install --no-cache-dir -r requirements.txt -c constraints.txt
COPY . .
ENV PYTHONPATH=/app
RUN addgroup --system --gid 1001 appgroup && \
    adduser --system --uid 1001 --ingroup appgroup appuser
USER appuser
EXPOSE 8006
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8006", "--no-access-log", "--backlog", "2048"]
