# Google OAuth Token Proxy

A simple, production-ready FastAPI application that handles Google OAuth 2.0/2.1 authentication and provides access tokens for Google Workspace APIs.

## 🚀 Features

- ✅ Complete OAuth 2.0/2.1 flow with CSRF protection
- ✅ Support for all Google Workspace APIs (Gmail, Drive, Docs, Sheets, Calendar, Slides, Tasks, Forms)
- ✅ Modern, responsive web UI
- ✅ RESTful API endpoints for token management
- ✅ Token storage and automatic refresh
- ✅ Interactive API documentation at `/docs`
- ✅ Docker and Google Cloud Run ready
- ✅ Automated deployment script

## 📋 Prerequisites

1. **Google Cloud Project** with OAuth 2.0 credentials
2. **Python 3.11+** (for local development)
3. **Docker** (optional, for containerized deployment)
4. **gcloud CLI** (for Cloud Run deployment)

## 🔧 Setup

### Step 1: Google OAuth Configuration

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Navigate to **APIs & Services** → **Credentials**
4. Click **Create Credentials** → **OAuth Client ID**
5. Choose **Web application**
6. Add authorized redirect URIs:
   - For local: `http://localhost:8080/callback`
   - For Cloud Run: `https://your-service-url.run.app/callback`
7. Note your **Client ID** and **Client Secret**

### Step 2: Enable Required Google APIs

Enable these APIs in your Google Cloud Project:

- [Gmail API](https://console.cloud.google.com/flows/enableapi?apiid=gmail.googleapis.com)
- [Google Drive API](https://console.cloud.google.com/flows/enableapi?apiid=drive.googleapis.com)
- [Google Docs API](https://console.cloud.google.com/flows/enableapi?apiid=docs.googleapis.com)
- [Google Sheets API](https://console.cloud.google.com/flows/enableapi?apiid=sheets.googleapis.com)
- [Google Slides API](https://console.cloud.google.com/flows/enableapi?apiid=slides.googleapis.com)
- [Google Calendar API](https://console.cloud.google.com/flows/enableapi?apiid=calendar-json.googleapis.com)
- [Google Tasks API](https://console.cloud.google.com/flows/enableapi?apiid=tasks.googleapis.com)
- [Google Forms API](https://console.cloud.google.com/flows/enableapi?apiid=forms.googleapis.com)

### Step 3: Environment Configuration

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```bash
GOOGLE_OAUTH_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_OAUTH_CLIENT_SECRET=your-client-secret
REDIRECT_URI=http://localhost:8080/callback
```

## 🏃 Running Locally

### Option 1: Direct Python

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
python main.py
```

Visit: **http://localhost:8080**

### Option 2: Docker

```bash
# Build the image
docker build -t google-oauth-proxy .

# Run the container
docker run -p 8080:8080 \
  -e GOOGLE_OAUTH_CLIENT_ID="your-client-id" \
  -e GOOGLE_OAUTH_CLIENT_SECRET="your-secret" \
  -e REDIRECT_URI="http://localhost:8080/callback" \
  google-oauth-proxy
```

Visit: **http://localhost:8080**

## ☁️ Deploy to Google Cloud Run

### Quick Deployment (Recommended)

Use the automated deployment script:

```bash
chmod +x deploy.sh
./deploy.sh
```

The script will:
1. Prompt for your OAuth credentials
2. Deploy to Cloud Run
3. Configure the redirect URI automatically
4. Display your service URL

### Manual Deployment

```bash
# Set your project
gcloud config set project YOUR_PROJECT_ID

# Deploy
gcloud run deploy google-oauth-proxy \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="GOOGLE_OAUTH_CLIENT_ID=your-client-id,GOOGLE_OAUTH_CLIENT_SECRET=your-secret"

# Get the service URL
SERVICE_URL=$(gcloud run services describe google-oauth-proxy --region us-central1 --format='value(status.url)')
echo "Service URL: $SERVICE_URL"

# Update with correct redirect URI
gcloud run services update google-oauth-proxy \
  --region us-central1 \
  --set-env-vars="GOOGLE_OAUTH_CLIENT_ID=your-client-id,GOOGLE_OAUTH_CLIENT_SECRET=your-secret,REDIRECT_URI=${SERVICE_URL}/callback"
```

**Important:** Add `${SERVICE_URL}/callback` to your authorized redirect URIs in Google Cloud Console.

## 📚 API Endpoints

### Web UI
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Home page with authentication button |

### OAuth Flow
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth` | GET | Start OAuth authentication flow |
| `/callback` | GET | OAuth callback handler (automatic) |

### Token Management
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/token/{user_email}` | GET | Retrieve stored token for a user |
| `/refresh` | POST | Refresh an expired token |
| `/tokens` | GET | List all stored tokens |

### System
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check endpoint |
| `/docs` | GET | Interactive API documentation |

## 💡 Usage Examples

### 1. Authenticate via Web UI

1. Visit your deployed URL or `http://localhost:8080`
2. Click **"Authenticate with Google"**
3. Sign in with your Google account
4. Grant the requested permissions
5. Copy your **access token** and **refresh token**

### 2. Use Tokens with Google APIs

#### Gmail - List Messages
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  https://www.googleapis.com/gmail/v1/users/me/messages
```

#### Drive - List Files
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  https://www.googleapis.com/drive/v3/files
```

#### Docs - Get Document
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  https://docs.googleapis.com/v1/documents/DOCUMENT_ID
```

#### Sheets - Get Spreadsheet
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  https://sheets.googleapis.com/v4/spreadsheets/SPREADSHEET_ID
```

#### Calendar - List Events
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  https://www.googleapis.com/calendar/v3/calendars/primary/events
```

### 3. Retrieve Token via API

```bash
curl https://your-service-url/token/your.email@gmail.com
```

### 4. Refresh Expired Token

```bash
curl -X POST https://your-service-url/refresh \
  -H "Content-Type: application/json" \
  -d '{"user_email": "your.email@gmail.com"}'
```

### 5. Python Example

```python
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Create credentials
credentials = Credentials(
    token='YOUR_ACCESS_TOKEN',
    refresh_token='YOUR_REFRESH_TOKEN',
    token_uri='https://oauth2.googleapis.com/token',
    client_id='YOUR_CLIENT_ID',
    client_secret='YOUR_CLIENT_SECRET'
)

# Use with Gmail API
gmail = build('gmail', 'v1', credentials=credentials)
messages = gmail.users().messages().list(userId='me').execute()
print(f"Found {len(messages.get('messages', []))} messages")

# Use with Drive API
drive = build('drive', 'v3', credentials=credentials)
files = drive.files().list(pageSize=10).execute()
print(f"Found {len(files.get('files', []))} files")

# Use with Docs API
docs = build('docs', 'v1', credentials=credentials)
document = docs.documents().get(documentId='DOCUMENT_ID').execute()
print(f"Document title: {document.get('title')}")

# Use with Sheets API
sheets = build('sheets', 'v4', credentials=credentials)
spreadsheet = sheets.spreadsheets().get(spreadsheetId='SPREADSHEET_ID').execute()
print(f"Spreadsheet title: {spreadsheet.get('properties', {}).get('title')}")
```

## 🔒 Security

### Token Storage
- Tokens are stored **in-memory** by default (ephemeral, container-safe)
- For production with multiple instances, integrate **Redis** or **Firestore**

### CSRF Protection
- State parameter validation prevents CSRF attacks
- Each OAuth flow uses a unique, cryptographically secure state token

### Best Practices
- ✅ Never commit credentials to source control
- ✅ Use environment variables for configuration
- ✅ Always use HTTPS in production (Cloud Run provides this automatically)
- ✅ Rotate OAuth credentials periodically
- ✅ Monitor access logs for suspicious activity

## 🐛 Troubleshooting

### "Invalid redirect URI" Error

**Cause:** The redirect URI doesn't match what's configured in Google Cloud Console.

**Solution:**
1. Check your `.env` file has the correct `REDIRECT_URI`
2. Verify the redirect URI in [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
3. Make sure they match exactly (including http/https)

### "Token not found" Error

**Cause:** Tokens are stored in memory and cleared when the server restarts.

**Solution:** Users need to re-authenticate after server restarts. For persistent storage, integrate Redis or Firestore.

### "Failed to refresh token" Error

**Cause:** Refresh token expired, revoked, or not provided.

**Solution:** 
1. Check if the refresh token exists in the stored token data
2. Re-authenticate to get a new refresh token
3. Make sure `prompt=consent` is used in the OAuth flow

### Port 8080 Already in Use

**Solution:**
```bash
# Change the PORT environment variable
export PORT=8081
python main.py
```

Or kill the process using port 8080:
```bash
# Find process
lsof -ti:8080

# Kill process
kill -9 $(lsof -ti:8080)
```

### OAuth Consent Screen Warning

**Cause:** Your app is not verified by Google.

**Solution:**
1. For testing: Click "Advanced" → "Go to [App Name] (unsafe)"
2. For production: Submit your app for [OAuth verification](https://support.google.com/cloud/answer/9110914)

## 📦 Project Structure

```
google-oauth-proxy/
├── main.py              # FastAPI application
├── requirements.txt     # Python dependencies
├── Dockerfile          # Container configuration
├── .dockerignore       # Docker build exclusions
├── .env.example        # Environment variable template
├── deploy.sh          # Automated deployment script
├── LICENSE            # MIT License
└── README.md          # This file
```

## 🛠️ Development

### Run with Auto-Reload

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

### Run Tests

```bash
pytest
```

### Code Formatting

```bash
black main.py
```

### Type Checking

```bash
mypy main.py
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- OAuth implementation using [google-auth-oauthlib](https://google-auth-oauthlib.readthedocs.io/)
- Deployed on [Google Cloud Run](https://cloud.google.com/run)

## 📞 Support

For issues and questions:
- 🐛 [Create an issue](https://github.com/akhilkurapati12/google-oauth-proxy/issues)
- �� [FastAPI Documentation](https://fastapi.tiangolo.com/)
- 📖 [Google OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)

## 🗺️ Roadmap

- [ ] Add Redis support for persistent token storage
- [ ] Implement token encryption at rest
- [ ] Add rate limiting
- [ ] Create admin dashboard
- [ ] Add webhook support for token expiry notifications
- [ ] Support for additional OAuth providers
- [ ] Automated testing suite
- [ ] Monitoring and logging integration

---

**Built with ❤️ using FastAPI** | Created: 2025-11-02 | Author: [@akhilkurapati12](https://github.com/akhilkurapati12)
