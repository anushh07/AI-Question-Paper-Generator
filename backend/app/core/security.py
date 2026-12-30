import hashlib, hmac, os, secrets, time, jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer

SECRET = os.getenv("SECRET_KEY") or secrets.token_hex(32)

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + "$" + hashlib.scrypt(password.encode(), salt=salt.encode(), n=2**14, r=8, p=1).hex()

def verify_password(password, stored):
    return hmac.compare_digest(hash_password(password, stored.split("$")[0]), stored)

def make_token(u):
    return jwt.encode({"id": u.id, "name": u.name, "role": u.role, "exp": int(time.time()) + 28800}, SECRET, algorithm="HS256")

bearer = HTTPBearer(auto_error=False)

def guard(request: Request, cred=Depends(bearer)):
    if request.url.path in ("/api/auth/register", "/api/auth/login"): return
    try: request.state.user = jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])
    except (AttributeError, jwt.PyJWTError): raise HTTPException(401, "Please log in.")
