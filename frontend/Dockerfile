# ---------------------------------------------------------------------------
# Stage 1: builder - install dependencies into a virtualenv
# Alpine base = far fewer packages = far fewer CVEs, and much smaller.
# ---------------------------------------------------------------------------
FROM python:3.14-alpine AS builder

WORKDIR /app

# Build tools only exist in this stage, never in the final image.
# Needed because some Python deps (e.g. pillow, pandas) may compile from
# source on musl/Alpine if a prebuilt wheel isn't available for this arch.
RUN apk add --no-cache build-base musl-dev libffi-dev

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ---------------------------------------------------------------------------
# Stage 2: final - slim Alpine runtime, only the venv + app code
# ---------------------------------------------------------------------------
# FROM python:3.14-alpine AS final
FROM python:3.14-alpine AS final

WORKDIR /app

# Non-root user for security
RUN addgroup -S appuser && adduser -S appuser -G appuser

# Bring in only the built virtualenv, no compilers, no build cache
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY app.py .

RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8501

ENV BACKEND_URL=http://backend:8000
ENV STREAMLIT_SERVER_HEADLESS=true
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
ENV STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')" || exit 1

ENTRYPOINT ["streamlit", "run", "app.py"]








# # ---------- Stage 1: Build ----------
# FROM python:3.12-alpine AS builder

# WORKDIR /app

# COPY requirements.txt .

# RUN pip install --no-cache-dir -r requirements.txt

# COPY . .


# # ---------- Stage 2: Runtime ----------
# FROM python:3.12-alpine

# WORKDIR /app

# COPY --from=builder /usr/local /usr/local
# COPY --from=builder /app /app

# EXPOSE 8000

# CMD ["python", "app.py"]