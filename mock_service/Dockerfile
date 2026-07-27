FROM python:3.12-alpine

RUN addgroup -S app && adduser -S -G app app
WORKDIR /app
COPY --chown=app:app __init__.py app.py ./
USER app
EXPOSE 8081
CMD ["python", "-m", "app"]
