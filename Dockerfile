FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src PORT=10000
COPY src/coderelay/__init__.py src/coderelay/models_catalog.py src/coderelay/preview.py /app/src/coderelay/
COPY src/coderelay/preview_assets/ /app/src/coderelay/preview_assets/
USER 65532:65532
EXPOSE 10000
CMD ["python", "-m", "coderelay.preview"]
