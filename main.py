from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse, JSONResponse
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
import os
import uvicorn
from datetime import datetime
from typing import Dict, Optional
import secrets

app = FastAPI(
    title="Google OAuth Token Proxy",
    description="Simple OAuth proxy to get Google Workspace tokens",
    version="1.0.0"
)

# Configuration
CLIENT_ID = os.getenv('GOOGLE_OAUTH_CLIENT_ID')
CLIENT_SECRET = os.getenv('GOOGLE_OAUTH_CLIENT_SECRET')
REDIRECT_URI = os.getenv('REDIRECT_URI', 'http://localhost:8080/callback')

# Scopes for Google Workspace APIs
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/drive',
    'https://www.googleapis.com/auth/drive.file',
    'https://www.googleapis.com/auth/documents',
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/presentations',
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/tasks',
    'https://www.googleapis.com/auth/forms.body',
    'https://www.googleapis.com/auth/forms.responses.readonly',
    'openid',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile',
]

# In-memory storage (use Redis/Firestore for production)
tokens: Dict[str, dict] = {}
states: Dict[str, str] = {}

def create_flow(state: Optional[str] = None):
    """Create OAuth flow"""
    client_config = {
        "web": {
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [REDIRECT_URI]
        }
    }
    
    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI,
        state=state
    )
    return flow

@app.get("/", response_class=HTMLResponse)
async def home():
    """Home page with authentication button"""
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Google OAuth Proxy</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }}
            .container {{
                background: white;
                padding: 50px;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                max-width: 800px;
                width: 100%;
            }}
            h1 {{ color: #667eea; margin-bottom: 20px; font-size: 2.5em; }}
            .btn {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 18px 40px;
                text-decoration: none;
                border-radius: 50px;
                display: inline-block;
                font-size: 18px;
                font-weight: 600;
                margin: 20px 0;
                transition: transform 0.2s;
            }}
            .btn:hover {{ transform: translateY(-2px); }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔐 Google OAuth Token Proxy</h1>
            <p>Get your Google Workspace API tokens in seconds</p>
            <div style="text-align: center; margin-top: 30px;">
                <a href="/auth" class="btn">🚀 Authenticate with Google</a>
            </div>
        </div>
    </body>
    </html>
    '''
    return HTMLResponse(content=html)

@app.get("/auth")
async def auth():
    """Start OAuth flow"""
    state = secrets.token_urlsafe(32)
    states[state] = datetime.utcnow().isoformat()
    
    flow = create_flow(state=state)
    authorization_url, _ = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent'
    )
    
    return RedirectResponse(url=authorization_url)

@app.get("/callback")
async def callback(request: Request, code: str, state: str):
    """OAuth callback handler"""
    if state not in states:
        raise HTTPException(status_code=400, detail="Invalid state parameter")
    
    del states[state]
    
    flow = create_flow(state=state)
    flow.fetch_token(code=code)
    credentials = flow.credentials
    
    # Get user email
    user_email = "unknown@example.com"
    try:
        id_info = id_token.verify_oauth2_token(
            credentials.id_token,
            google_requests.Request(),
            CLIENT_ID
        )
        user_email = id_info.get('email', user_email)
    except:
        pass
    
    # Store tokens
    tokens[user_email] = {
        'access_token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': list(credentials.scopes),
        'expiry': credentials.expiry.isoformat() if credentials.expiry else None,
        'created_at': datetime.utcnow().isoformat()
    }
    
    return HTMLResponse(content=f'''
    <html>
    <head><title>Success</title></head>
    <body style="font-family: Arial; padding: 50px; text-align: center;">
        <h1 style="color: green;">✅ Authentication Successful!</h1>
        <p><strong>Email:</strong> {user_email}</p>
        <p><strong>Access Token:</strong></p>
        <textarea style="width: 80%; height: 100px; font-family: monospace;">{credentials.token}</textarea>
        <p><strong>Refresh Token:</strong> {credentials.refresh_token or 'N/A'}</p>
        <p><a href="/">← Back to Home</a></p>
    </body>
    </html>
    ''')

@app.get("/token/{user_email}")
async def get_token(user_email: str):
    """Get stored token"""
    if user_email not in tokens:
        raise HTTPException(status_code=404, detail="Token not found")
    return {"user_email": user_email, "token_data": tokens[user_email]}

@app.post("/refresh")
async def refresh_token(request: dict):
    """Refresh token"""
    user_email = request.get('user_email')
    if not user_email or user_email not in tokens:
        raise HTTPException(status_code=404, detail="Token not found")
    
    token_data = tokens[user_email]
    if not token_data.get('refresh_token'):
        raise HTTPException(status_code=400, detail="No refresh token")
    
    credentials = Credentials(
        token=token_data['access_token'],
        refresh_token=token_data['refresh_token'],
        token_uri=token_data['token_uri'],
        client_id=token_data['client_id'],
        client_secret=token_data['client_secret'],
        scopes=token_data['scopes']
    )
    
    credentials.refresh(GoogleRequest())
    
    token_data['access_token'] = credentials.token
    token_data['expiry'] = credentials.expiry.isoformat() if credentials.expiry else None
    tokens[user_email] = token_data
    
    return {"message": "Token refreshed", "access_token": credentials.token}

@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "service": "google-oauth-proxy",
        "version": "1.0.0",
        "tokens_stored": len(tokens)
    }

if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    uvicorn.run(app, host='0.0.0.0', port=port)
