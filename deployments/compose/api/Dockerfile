# Etapa 1: builder
FROM python:3.12-slim AS builder

WORKDIR /app

# Instala dependencias del sistema necesarias para Poetry y compilación
RUN apt-get update && apt-get install -y curl build-essential libpq-dev

# Instala Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/root/.local/bin:$PATH"

# Configura Poetry para instalar en entorno global
RUN poetry config virtualenvs.create false

# Copia archivos de dependencias
COPY ../../pyproject.toml ../../poetry.lock ./

# Instala dependencias (incluye uvicorn)
RUN poetry install --no-root --no-interaction --no-ansi

# Etapa 2: runtime
FROM python:3.12-slim

WORKDIR /app

# Instala dependencias del sistema necesarias para runtime
RUN apt-get update && apt-get install -y libpq-dev

# Copia dependencias instaladas desde builder
COPY --from=builder /usr/local/lib/python3.12 /usr/local/lib/python3.12
COPY --from=builder /usr/local/bin /usr/local/bin
COPY --from=builder /root/.local /root/.local
ENV PATH="/root/.local/bin:$PATH"

# Copia el código fuente
COPY . .

# Expone el puerto de Uvicorn
EXPOSE 8000

# Comando de arranque
CMD ["poetry", "run", "uvicorn", "apps.api.v1.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]
