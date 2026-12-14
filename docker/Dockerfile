FROM python:3.12-slim

# mysql | postgres | sqlite
ARG DB=mysql

WORKDIR /home
COPY . /home

RUN if [ "$DB" = "mysql" ]; then \
      pip install --no-cache-dir . ; \
    else \
      pip install --no-cache-dir ".[${DB}]" ; \
    fi

ENV ENVIRONMENT=prod
EXPOSE 8000
CMD ["python", "main.py", "run"]
