from fastapi import FastAPI, Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt, JWTError
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Secure SaaS Gateway API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
API_AUDIENCE = os.getenv("AUTH0_API_AUDIENCE")
ALGORITHMS = ["RS256"]

security = HTTPBearer()
jwks_url = f"https://{AUTH0_DOMAIN}/.well-known/jwks.json"
jwks = httpx.get(jwks_url).json()

# --- Core JWT Verifier ---
def verify_jwt(credentials: HTTPAuthorizationCredentials = Security(security)):
    token = credentials.credentials
    try:
        unverified_header = jwt.get_unverified_header(token)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token header")

    rsa_key = {}
    for key in jwks["keys"]:
        if key["kid"] == unverified_header.get("kid"):
            rsa_key = {
                "kty": key["kty"], "kid": key["kid"], "use": key["use"], "n": key["n"], "e": key["e"]
            }
            break
    
    if rsa_key:
        try:
            payload = jwt.decode(
                token, rsa_key, algorithms=ALGORITHMS, audience=API_AUDIENCE, issuer=f"https://{AUTH0_DOMAIN}/"
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is expired")
        except jwt.JWTClaimsError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid claims")
        except Exception:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unable to parse token")
    
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unable to find appropriate key")

# --- RBAC Admin Verifier ---
def verify_admin(payload: dict = Depends(verify_jwt)):
    namespace = "https://securesaas.com/roles"
    roles = payload.get(namespace, [])
    
    if "Admin" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access Denied: Requires Admin Privileges"
        )
    return payload


# --- API Endpoints ---
@app.get("/api/public")
def public_endpoint():
    return {"message": "Public endpoint. No token needed."}

@app.get("/api/private")
def private_endpoint(payload: dict = Depends(verify_jwt)):
    return {"message": "Success! You accessed a general protected endpoint."}

@app.get("/api/admin")
def admin_endpoint(payload: dict = Depends(verify_admin)):
    return {"message": "TOP SECRET! Welcome, Admin."}