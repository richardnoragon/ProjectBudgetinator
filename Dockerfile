# ProjectBudgetinator — Ph1 Docker baseline
# Python 3.12-slim pinned by SHA-256 digest per §7.2 (M1.4).
# Digest obtained 2026-03-24: docker pull python:3.12-slim && docker images --digests python
FROM python:3.12-slim@sha256:3d5ed973e45820f5ba5e46bd065bd88b3a504ff0724d85980dcd05eab361fcf4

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
