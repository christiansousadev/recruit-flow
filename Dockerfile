FROM python:3.12-slim-trixie
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1 DJANGO_SETTINGS_MODULE=config.settings
CMD ["sh","-c","python manage.py migrate && python manage.py carregar_demo && exec python manage.py runserver 0.0.0.0:8122 --noreload"]
