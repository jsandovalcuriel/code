FROM python:3.9-slim-buster

# 1. Copiamos y preinstalamos dependencias
COPY requirements.txt /tmp
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# 2. Creamos carpeta de trabajo
WORKDIR /code

# 3. Copiamos todos los archivos .py
COPY *.py .

# 4. Variables de entorno
ENV FLASK_APP=entrypoints/flask_app:app \
    FLASK_ENV=development \
    PYTHONUNBUFFERED=1

# 5. Comando de ejecución (modo debug explícito)
CMD ["flask", "run", "--host=0.0.0.0", "--port=80", "--debug"]