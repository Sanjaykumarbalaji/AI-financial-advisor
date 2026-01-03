from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import os
from typing import Dict
from backend.models import UserProfile, FinancialResponse, User, UserInDB, Token, ChatRequest
from backend.engine import FinancialAdvisorEngine
from backend.auth import verify_password, get_password_hash, create_access_token
from langchain_core.messages import HumanMessage, AIMessage
import uvicorn

app = FastAPI(title="AI Financial Advisor API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory User DB for demo
users_db: Dict[str, UserInDB] = {}
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/login")

# Initialize the Engine
try:
    advisor_engine = FinancialAdvisorEngine()
except Exception as e:
    print(f"Error initializing engine: {e}")
    advisor_engine = None

async def get_current_user(token: str = Depends(oauth2_scheme)):
    # In a real app, you'd decode JWT and check DB
    # Simplified for this implementation
    return "guest"

@app.post("/api/signup")
async def signup(user: User):
    if user.username in users_db:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_pwd = get_password_hash(user.password)
    users_db[user.username] = UserInDB(username=user.username, hashed_password=hashed_pwd)
    return {"message": "User created successfully"}

@app.post("/api/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/analyze", response_model=FinancialResponse)
def analyze_finances(profile: UserProfile, token: str = Depends(oauth2_scheme)):
    if not advisor_engine:
        raise HTTPException(status_code=500, detail="Financial Engine not initialized.")
    try:
        advice = advisor_engine.generate_advice(profile, session_id=token[:10])
        return advice
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
def chat_with_advisor(request: ChatRequest, token: str = Depends(oauth2_scheme)):
    if not advisor_engine:
        raise HTTPException(status_code=500, detail="Financial Engine not initialized.")
    try:
        response = advisor_engine.chat(request.message, session_id=token[:10])
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/history")
def get_chat_history(token: str = Depends(oauth2_scheme)):
    if not advisor_engine:
        raise HTTPException(status_code=500, detail="Financial Engine not initialized.")
    
    history = advisor_engine.session_history.get(token[:10], [])
    # Convert LangChain messages to a simple JSON-compatible list
    formatted_history = []
    for msg in history:
        role = "user" if isinstance(msg, HumanMessage) else "ai"
        formatted_history.append({"role": role, "content": msg.content})
    
    return {"history": formatted_history}

# Static File Serving
frontend_path = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "frontend"))

@app.get("/")
async def read_index():
    return FileResponse(os.path.join(frontend_path, "index.html"))

# This should be LAST to avoid shadowing API routes if something weird happens
app.mount("/", StaticFiles(directory=frontend_path), name="frontend")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
