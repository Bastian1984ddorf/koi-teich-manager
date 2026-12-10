FROM python:3.12-alpine
WORKDIR /app
COPY server.py index.html /app/
ENV PYTHONUNBUFFERED=1 KOI_ADDON=1
EXPOSE 8099
CMD ["python", "/app/server.py"]
