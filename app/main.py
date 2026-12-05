import uuid
from pathlib import Path
from fastapi import FastAPI, UploadFile, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.core.security import hash_password, verify_password, create_access_token
from app.deps import USERS, get_current_user
from app.schemas import UserCreate, Token, ChatRequest, ChatResponse

app = FastAPI(title="DocMind", version="0.1.0")
UPLOAD_DIR = Path("data/uploads")

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/auth/register", status_code=201)
async def register(user: UserCreate):
    if user.email in USERS:
        raise HTTPException(400, "Email already registered")
    USERS[user.email] = hash_password(user.password)
    return {"email": user.email}

@app.post("/auth/login", response_model=Token)
async def login(form: OAuth2PasswordRequestForm = Depends()):
    hashed = USERS.get(form.username)
    if not hashed or not verify_password(form.password, hashed):
        raise HTTPException(401, "Wrong email or password")
    return Token(access_token=create_access_token(form.username))

@app.post("/upload")
async def upload(file: UploadFile, user: str = Depends(get_current_user)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    doc_id = str(uuid.uuid4())
    (UPLOAD_DIR / f"{doc_id}.pdf").write_bytes(await file.read())
    return {"document_id": doc_id, "filename": file.filename, "owner": user}

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, user: str = Depends(get_current_user)):
    # Fake answer for now. Real RAG arrives on Day 7.
    return ChatResponse(answer=f"(stub) You asked: {req.question}")