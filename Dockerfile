FROM node:22-alpine AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY --from=frontend /build/dist /app/frontend/dist
ENV EVENTFLOW_DB=/data/eventflow.sqlite3
RUN mkdir /data && chown -R 10001:10001 /data /app
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:from_env", "--factory", "--host", "0.0.0.0", "--port", "8000"]
