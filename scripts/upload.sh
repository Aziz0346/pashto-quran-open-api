#!/usr/bin/env bash
# Upload this folder to an R2 bucket with rclone (S3-compatible).
# Configure an rclone remote named r2 for your Cloudflare account first:
#   rclone config  (type: s3, provider: Cloudflare, endpoint: https://<account-id>.r2.cloudflarestorage.com)
set -euo pipefail
BUCKET="${1:?usage: ./upload.sh <bucket-name>}"
rclone copy . "r2:${BUCKET}" --exclude "upload.sh" --exclude "cors.json" \
  --s3-no-check-bucket --transfers 32 --progress
echo "Done. Set bucket CORS from cors.json and connect your custom domain."
