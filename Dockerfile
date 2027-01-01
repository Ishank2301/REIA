FROM python:3.12-slim-bookworm AS builder
WORKDIR /src
COPY package_api.py package_api.py
COPY hosted/main.py hosted/main.py
COPY hosted/finance.py hosted/finance.py
COPY hosted/requirements.txt hosted/requirements.txt
COPY hosted/index.html hosted/index.html
COPY hosted/app.js hosted/app.js
COPY hosted/style.css hosted/style.css
COPY hosted/vercel.json hosted/vercel.json
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r hosted/requirements.txt uvicorn
RUN python package_api.py /release


FROM python:3.12-slim-bookworm AS api
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN --mount=type=bind,from=builder,source=/wheels,target=/wheels pip install --no-cache-dir --no-index /wheels/*.whl
COPY --from=builder /release/ ./

USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=4s --retries=15 CMD ["python","-c","from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/api/health',timeout=3).read()"]
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
