# Usar una imagen base oficial de Python
FROM python:3.11-slim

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
CMD ["gunicorn", "-b", "192.168.1.55:8025", "rentmaster.wsgi:application"]