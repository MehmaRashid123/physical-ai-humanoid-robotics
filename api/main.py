# --- Imports ---
import os
import asyncpg
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import Optional, List, Annotated

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr, Field
from qdrant_client import QdrantClient, models
from openai import OpenAI

# --- Environment and Configuration ---
load_dotenv()

# Service Clients
qdrant_client: Optional[QdrantClient] = None
openai_client: Optional[OpenAI] = None
db_pool: Optional[asyncpg.Pool] = None

# Qdrant Configuration
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = "textbook_knowledge"

# OpenAI/OpenRouter Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://open-api.ai/v1") # Default to OpenRouter
CHAT_MODEL = os.getenv("CHAT_MODEL", "openai/gpt-3.5-turbo")

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL")

# JWT Authentication Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "a-very-secret-key-that-should-be-in-env")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # 24 hours

# --- Security & Hashing ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# --- Pydantic Models ---
class UserBase(BaseModel):
    email: EmailStr
    software_skill: str = Field(..., pattern="^(Beginner|Intermediate|Advanced)$")
    hardware_access: bool

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: User

class TokenData(BaseModel):
    email: Optional[str] = None

class ChatRequest(BaseModel):
    query: str
    context: Optional[str] = None

class ChatResponse(BaseModel):
    response: str

# --- Lifespan Management (Startup/Shutdown) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Initializing services...")
    global db_pool, qdrant_client, openai_client
    
    # Connect to Database
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not set!")
    db_pool = await asyncpg.create_pool(DATABASE_URL)
    async with db_pool.acquire() as conn:
        await conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email TEXT NOT NULL UNIQUE,
                hashed_password TEXT NOT NULL,
                software_skill TEXT NOT NULL,
                hardware_access BOOLEAN NOT NULL
            );
        ''')
    print("Database connection established and table verified.")

    # Connect to Qdrant
    if not QDRANT_URL:
        raise RuntimeError("QDRANT_URL is not set!")
    qdrant_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    print("Qdrant client initialized.")

    # Connect to OpenAI/OpenRouter
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set!")
    openai_client = OpenAI(api_key=OPENROUTER_API_KEY, base_url=OPENAI_BASE_URL)
    print("OpenAI/OpenRouter client initialized.")
    
    yield
    
    # Shutdown
    print("Closing services...")
    await db_pool.close()
    qdrant_client.close()
    print("Services closed.")

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Physical AI Textbook API",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Authentication Helpers ---
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except JWTError:
        raise credentials_exception

    async with db_pool.acquire() as conn:
        user_record = await conn.fetchrow("SELECT * FROM users WHERE email = $1", token_data.email)
    
    if user_record is None:
        raise credentials_exception
        
    return User.from_orm(user_record)

# --- API Endpoints ---
@app.get("/")
def health_check():
    return {"status": "ok"}

@app.post("/api/auth/signup", response_model=Token, status_code=status.HTTP_201_CREATED)
async def signup(user: UserCreate):
    async with db_pool.acquire() as conn:
        existing_user = await conn.fetchval("SELECT id FROM users WHERE email = $1", user.email)
        if existing_user:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Email already registered")
        
        hashed_password = get_password_hash(user.password)
        
        new_user_record = await conn.fetchrow(
            """
            INSERT INTO users (email, hashed_password, software_skill, hardware_access)
            VALUES ($1, $2, $3, $4) RETURNING id, email, software_skill, hardware_access
            """,
            user.email,
            hashed_password,
            user.software_skill,
            user.hardware_access
        )
    
    user_obj = User.from_orm(new_user_record)
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_obj.email}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer", user=user_obj)

@app.post("/api/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    async with db_pool.acquire() as conn:
        user_record = await conn.fetchrow("SELECT * FROM users WHERE email = $1", form_data.username)

    if not user_record or not verify_password(form_data.password, user_record['hashed_password']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_obj = User.from_orm(user_record)
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_obj.email}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer", user=user_obj)


@app.get("/api/users/me", response_model=User)
async def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    search_context = request.context
    
    # If no context is provided, search Qdrant
    if not search_context:
        try:
            # Note: A real implementation would embed the query first
            # This is a placeholder for brevity as embedding logic is out of scope of this file
            query_embedding = [0.1] * 1536 # Dummy embedding
            
            search_results = await qdrant_client.search(
                collection_name=COLLECTION_NAME,
                query_vector=query_embedding,
                limit=3
            )
            search_context = " ".join([result.payload['text'] for result in search_results])
        except Exception as e:
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, f"Qdrant search failed: {e}")

    # Generate answer using OpenAI/OpenRouter
    system_prompt = "You are a helpful assistant for the Physical AI Textbook. Answer based on the provided context."
    user_message = f"Context: {search_context}\n\nQuery: {request.query}"
    
    try:
        completion = await openai_client.chat.completions.create(
            model=CHAT_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
        response_text = completion.choices[0].message.content
    except Exception as e:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, f"Chat generation failed: {e}")
        
    return ChatResponse(response=response_text)

# --- Entrypoint for Uvicorn ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
