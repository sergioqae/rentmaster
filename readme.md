# LEVANTAR SERVIDOR DEV:
workin rentmaster
export ENVIRONMENT='DEV'         
python manage.py runserver 192.168.1.79:8025

# LEVANTAR SERVIDOR PRO:
gunicorn -b 192.168.1.79:8025 rentmaster.wsgi:application

# NOTA:
Prueba de commit en repositorio publico.