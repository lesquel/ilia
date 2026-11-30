#!/bin/sh
# Create the private bucket and the CORS policy used by signed browser uploads.
set -eu

endpoint="${S3_ENDPOINT:-http://rustfs:9000}"
bucket="${ILIA_STORAGE_BUCKET:-ilia}"

i=0
until aws --endpoint-url "$endpoint" s3api list-buckets >/dev/null 2>&1; do
  i=$((i + 1))
  if [ "$i" -gt 30 ]; then
    echo "S3-compatible storage never became ready at $endpoint" >&2
    exit 1
  fi
  sleep 1
done

if ! aws --endpoint-url "$endpoint" s3api head-bucket --bucket "$bucket" >/dev/null 2>&1; then
  aws --endpoint-url "$endpoint" s3api create-bucket --bucket "$bucket" >/dev/null
fi

aws --endpoint-url "$endpoint" s3api put-bucket-cors \
  --bucket "$bucket" \
  --cors-configuration '{"CORSRules":[{"AllowedOrigins":["*"],"AllowedMethods":["GET","PUT","HEAD"],"AllowedHeaders":["*"],"ExposeHeaders":["ETag","Content-Length"],"MaxAgeSeconds":3600}]}' \
  >/dev/null

echo "Private S3 bucket ready: ${bucket}"
