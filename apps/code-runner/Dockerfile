FROM python:3.12-alpine
RUN apk add --no-cache nodejs php-cli \
    && adduser -D -u 10001 runner
WORKDIR /app
COPY server.py .
USER runner
ENV PORT=8099
EXPOSE 8099
CMD ["python", "server.py"]
