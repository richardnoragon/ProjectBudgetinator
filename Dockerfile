# ProjectBudgetinator — Ph0 Docker baseline
# Python 3.8-slim: EOL since October 2024. Migrate to python:3.12-slim at Ph1.
# See docs/OPEN_ITEMS.md "Python EOL Migration (Q4.1/Q7.1)" and DEV-016.
FROM python:3.8-slim

# Base image must be pinned by SHA-256 digest at Ph1 per §7.2:
# FROM python:3.8-slim@sha256:<digest>

WORKDIR /app

# appuser: non-root user required by §7.1.
# UID/GID must NOT be hardcoded here; set via docker-compose.yml "user:" field.
RUN adduser --disabled-password --gecos "" appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY config/ ./config/

# VNC INTEGRATION POINT: install and configure VNC server here (§7.1).
# Decision on specific VNC stack (TigerVNC / x11vnc / Xvfb+x11vnc) is deferred.
# See docs/OPEN_ITEMS.md "VNC Implementation Stack (Q7.1)".

# BUILD-TIME CHECKSUM VALIDATION (§7.2) — Ph1 deliverable.
# At Ph1: pass SRC_ARCHIVE_SHA256 via --build-arg and verify here.
# ARG SRC_ARCHIVE_SHA256
# RUN echo "${SRC_ARCHIVE_SHA256}  src.tar.gz" | sha256sum -c -

USER appuser

CMD ["python", "src/main.py"]
