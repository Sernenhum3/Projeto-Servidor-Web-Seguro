FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /workspace

COPY app/ /workspace/app/

RUN pip install --no-cache-dir \
    -r /workspace/app/requirements-docker.txt

RUN mkdir -p /workspace/app/instance

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "--error-logfile", "-", "app.run:app"]