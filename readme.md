# LEVANTAR SERVIDOR DEV:
workin rentmaster
export ENVIRONMENT='DEV'         
python manage.py runserver 192.168.1.79:8017

# LEVANTAR SERVIDOR PRO:
gunicorn -b 192.168.1.79:8017 rentmaster.wsgi:application