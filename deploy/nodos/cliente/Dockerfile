# syntax=docker/dockerfile:1
# Node 1 (cliente): the real ILIA web app. Build context is apps/mobile (see compose.yml).
# Stage 1 exports the static web bundle; stage 2 serves it with NGINX.

FROM node:22-slim AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .

# Empty API URL = same origin: the bundle calls /api/v1 on the host that served the
# page, so the session cookie (host-only) and the pages share one origin.
ARG EXPO_PUBLIC_API_URL=""
ARG EXPO_PUBLIC_WEB_URL=""
# Optional code-delivery module (empty = feature off, no button rendered).
ARG EXPO_PUBLIC_CODE_MODULE_URL=""
ARG EXPO_PUBLIC_CODE_MODULE_AUTH_MODE=""
ENV EXPO_PUBLIC_API_URL=${EXPO_PUBLIC_API_URL} \
    EXPO_PUBLIC_WEB_URL=${EXPO_PUBLIC_WEB_URL} \
    EXPO_PUBLIC_CODE_MODULE_URL=${EXPO_PUBLIC_CODE_MODULE_URL} \
    EXPO_PUBLIC_CODE_MODULE_AUTH_MODE=${EXPO_PUBLIC_CODE_MODULE_AUTH_MODE}
RUN npx expo export --platform web --output-dir dist

FROM nginx:1.27-alpine AS runtime
COPY --from=builder /app/dist /usr/share/nginx/html
COPY security-headers.conf /etc/nginx/security-headers.conf
# The server config is rendered from /etc/nginx/templates (mounted by compose.yml).
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD wget -q --spider http://127.0.0.1/ || exit 1
