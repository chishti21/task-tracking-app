FROM python:3.12-alpine AS builder

WORKDIR /app

RUN apk add --no-cache build-base musl-dev libffi-dev

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt


from python:3.12-alpine AS final
WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY app ./app

RUN addgroup -S appuser && adduser -S appuser -G appuser
RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8502
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8502"]