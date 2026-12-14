FROM python:3.12-slim-bookworm

WORKDIR /app
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    MYPY_CACHE_DIR=/tmp/mypy-cache \
    PYTEST_ADDOPTS="-p no:cacheprovider"
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir ".[dev]" \
    && python -m playwright install --with-deps --only-shell chromium \
    && useradd --create-home appuser
COPY tests ./tests

USER appuser
ENTRYPOINT ["python", "-m", "course_booking"]
CMD ["demo"]
