FROM python:3.12-slim

# mysql | postgres | sqlite
ARG DB=mysql

WORKDIR /home
COPY . /home

RUN pip install --no-cache-dir ".[${DB}]"

ENV ENVIRONMENT=prod
EXPOSE 8000
CMD ["python", "main.py", "run"]
