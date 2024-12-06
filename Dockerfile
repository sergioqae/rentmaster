# Usar una imagen base oficial de Python
FROM python:3.11-slim

# Instalar locales y otras dependencias necesarias
RUN apt-get update && apt-get install -y locales && rm -rf /var/lib/apt/lists/*

# Generar la configuración regional es_ES.UTF-8
RUN echo "es_ES.UTF-8 UTF-8" > /etc/locale.gen && locale-gen

ENV LANG es_ES.UTF-8
ENV LANGUAGE es_ES:es
ENV LC_ALL es_ES.UTF-8

# Establecer el directorio de trabajo en el contenedor
WORKDIR /app

# Copiar los archivos de requisitos
COPY requirements.txt /app/

# Instalar las dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código de la aplicación
COPY . /app/

# Exponer el puerto en el que la aplicación correrá
EXPOSE 8025

# Comando para correr la aplicación usando gunicorn
CMD ["gunicorn", "-b", "0.0.0.0:8025", "rentmaster.wsgi:application"]