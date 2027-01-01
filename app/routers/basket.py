from datetime import date
from pathlib import Path
from typing import Annotated
import joblib
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.dependencies import get_current_user
from ai.planner import plan

router = APIRouter(prefix='/api/v1/ai', tags=['Basket planning'])
model = joblib.load(Path(__file__).resolve().parents[2]/'ai/models/basket.joblib')
Count = Annotated[int,Field(ge=0,le=10000,strict=True)]

class Basket(BaseModel):
    day: date
    sold: tuple[Count,Count,Count]
    stock: Count
    minimum: int = Field(ge=1,le=10000,strict=True)

@router.post('/basket')
def estimate(data: Basket, user=Depends(get_current_user)):
    if user.role!='donor':
        raise HTTPException(403,'Donor account required')
    return plan(model, **data.model_dump())
