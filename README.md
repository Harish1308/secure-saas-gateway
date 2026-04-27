# 🔐 Secure SaaS Gateway

An enterprise-grade Identity and Access Management (IAM) implementation demonstrating secure authentication, authorization, and session management between a Single Page Application (SPA) and a protected Python backend.

## 🏗️ Tech Stack
* **Identity Provider:** Auth0
* **Frontend:** Vanilla JavaScript (Vite)
* **Backend API:** Python (FastAPI)
* **Cryptography:** `python-jose` (RSA Signature Validation)

## 🛡️ Architecture & Security Features

This project was built strictly adhering to modern security best practices, explicitly avoiding legacy vulnerabilities like the Implicit Flow and `localStorage` token theft.

### 1. Authentication: Authorization Code Flow with PKCE
* **Why:** Replaces the deprecated Implicit Flow. By using a dynamically generated Code Challenge and Verifier (PKCE), we ensure that even if a malicious actor intercepts the authorization code, they cannot exchange it for an Access Token.
* **Storage:** Tokens are strictly held in **application memory**, completely eliminating the risk of Cross-Site Scripting (XSS) attacks extracting tokens from `localStorage`.

### 2. Authorization: Cryptographic Identity Verification
* **Stateless Validation:** The FastAPI backend does not need to call Auth0 to verify every request. It fetches the Auth0 tenant's JSON Web Key Set (JWKS) on startup and cryptographically verifies the RS256 signature of the incoming JWT.
* **Claim Validation:** The backend rigorously checks the `iss` (Issuer), `aud` (Audience), and `exp` (Expiration) claims before granting access.

### 3. Role-Based Access Control (RBAC)
* Custom Auth0 Actions are used to inject user roles into the JWT payload as custom claims.
* The backend utilizes FastAPI Dependency Injection to strictly enforce RBAC, automatically returning `403 Forbidden` if a user attempts to access the `/api/admin` endpoint without the `Admin` role.

### 4. Advanced Session Management
* **Refresh Token Rotation:** Access Tokens are granted short lifespans. The frontend utilizes Refresh Tokens to request new Access Tokens silently in the background, ensuring a seamless user experience.
* **Breach Detection:** If Auth0 detects a Refresh Token is used more than once (indicating it was stolen and cloned), the entire token family is instantly revoked, neutralizing the threat.

## 🚀 How to Run Locally

### Prerequisites
* Python 3.10+
* Node.js v18+
* An Auth0 Tenant

### 1. Start the Backend
\`\`\`bash
cd backend
python -m venv venv
source venv/bin/activate # (Or venv\Scripts\activate on Windows)
pip install -r requirements.txt
uvicorn main:app --reload
\`\`\`

### 2. Start the Frontend
\`\`\`bash
cd frontend
npm install
npm run dev
\`\`\`
*(Ensure you have configured the `.env` files in both directories with your specific Auth0 Domain and Client IDs).*