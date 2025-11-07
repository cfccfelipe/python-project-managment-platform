FROM postgres:15

# No necesitas instalar postgresql-contrib: ya viene incluido en postgres:15

# Copia el script de inicialización al directorio especial
COPY init.sql /docker-entrypoint-initdb.d/init.sql
