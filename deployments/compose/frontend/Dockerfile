# Etapa base
FROM node:20-alpine
RUN apk add --no-cache curl
WORKDIR /app

# Copia dependencias
COPY ./apps/frontend/package*.json ./

# Instala dependencias
RUN npm install

# Copia el resto del código
COPY ./apps/frontend .

# Expone el puerto de desarrollo de Vite/Vue
EXPOSE 5173

# Comando por defecto con entrypoint inline
CMD sh -c 'echo "VITE_API_BASE=${VITE_API_BASE:-http://api:8000}" > .env.local && echo "🔧 Starting Vite with API base: $VITE_API_BASE" && npm run dev'
