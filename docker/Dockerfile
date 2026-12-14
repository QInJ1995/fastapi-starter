FROM python:3.12-slim

# mysql | postgres | sqlite，必须传入，没有默认驱动
ARG DB

WORKDIR /home
COPY . /home

RUN test -n "$DB" || { echo "需要 --build-arg DB=mysql|postgres|sqlite"; exit 1; } \
 && pip install --no-cache-dir ".[${DB}]"

ENV ENVIRONMENT=prod
EXPOSE 8000
CMD ["python", "main.py", "run"]
