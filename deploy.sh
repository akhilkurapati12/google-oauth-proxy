#!/bin/bash
set -e

echo "Google OAuth Proxy - Cloud Run Deployment"
echo "=========================================="

# Get credentials
read -p "Client ID: " CLIENT_ID
read -sp "Client Secret: " CLIENT_SECRET
echo ""

SERVICE_NAME="google-oauth-proxy"
REGION="us-central1"

# Deploy
gcloud run deploy "$SERVICE_NAME" \
  --source . \
  --region "$REGION" \
  --allow-unauthenticated \
  --set-env-vars="GOOGLE_OAUTH_CLIENT_ID=${CLIENT_ID},GOOGLE_OAUTH_CLIENT_SECRET=${CLIENT_SECRET}"

# Get URL
SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" --region "$REGION" --format='value(status.url)')

# Update redirect URI
gcloud run services update "$SERVICE_NAME" \
  --region "$REGION" \
  --set-env-vars="GOOGLE_OAUTH_CLIENT_ID=${CLIENT_ID},GOOGLE_OAUTH_CLIENT_SECRET=${CLIENT_SECRET},REDIRECT_URI=${SERVICE_URL}/callback"

echo ""
echo "Deployment complete!"
echo "Service URL: $SERVICE_URL"
echo ""
echo "Add this redirect URI to Google Console:"
echo "${SERVICE_URL}/callback"
