FROM python:3.12-slim
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --create-home app
WORKDIR /app
COPY . /app/mock_service
USER 10001:10001
EXPOSE 8081
HEALTHCHECK --interval=10s --timeout=2s --retries=5 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8081/healthz', timeout=1)"
CMD ["python", "-m", "mock_service.app"]
