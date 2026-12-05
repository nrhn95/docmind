from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException, UploadFile
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import create_access_token, hash_password, verify_password
from app.db import Base, engine, get_db
from app.deps import get_current_user
from app.models import Document, User
from app.schemas import ChatRequest, ChatResponse, Token, UserCreate

UPLOAD_DIR = Path("data/uploads")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Day 2: create tables on startup. (A migration tool like Alembic can replace this later.)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="DocMind", version="0.2.0", lifespan=lifespan)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/auth/register", status_code=201)
async def register(data: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == data.email))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Email already registered")
    db.add(User(email=data.email, password_hash=hash_password(data.password)))
    await db.commit()
    return {"email": data.email}

@app.post("/auth/login", response_model=Token)
async def login(form: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == form.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return Token(access_token=create_access_token(user.email))

@app.post("/upload")
async def upload(
    file: UploadFile,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    doc = Document(user_id=user.id, filename=file.filename)
    db.add(doc)
    await db.commit()
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIR / f"{doc.id}.pdf").write_bytes(await file.read())
    return {"document_id": doc.id, "filename": doc.filename, "owner": user.email}

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, user: User = Depends(get_current_user)):
    # Still a stub. Real RAG arrives on Day 7.
    return ChatResponse(answer=f"(stub) You asked: {req.question}")