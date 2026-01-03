from pydantic import BaseModel, Field
from typing import List, Optional

class UserProfile(BaseModel):
    age: int
    monthly_income: float
    monthly_expenses: float
    financial_goals: str
    risk_appetite: str 
    investment_horizon: str

class FinancialResponse(BaseModel):
    snapshot: str = Field(description="Brief summary of current financial status")
    insights: List[str] = Field(description="List of key financial findings")
    recommendations: List[str] = Field(description="List of actionable steps")
    risks: List[str] = Field(description="List of potential downsides")
    disclaimer: str = Field(description="Standard financial advisory disclaimer")

class User(BaseModel):
    username: str
    password: Optional[str] = None

class UserInDB(User):
    hashed_password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
