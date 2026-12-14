# Etapas separadas: desarrollo (Vite con recarga en caliente) y producción
# (build estático servido por Nginx). docker compose elige la etapa con
# "build.target"; por defecto se usa "desarrollo" desde compose.yaml.

# ---------- Desarrollo ----------
FROM node:22-alpine AS desarrollo
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# ---------- Compilación del bundle ----------
FROM node:22-alpine AS compilacion
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# ---------- Producción ----------
FROM nginx:1.27-alpine AS produccion
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=compilacion /app/dist /usr/share/nginx/html
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
