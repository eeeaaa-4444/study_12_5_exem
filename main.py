from pathlib import Path
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.params import Depends
from sqlalchemy import desc
from sqlalchemy.orm import DeclarativeBase, Session
from sympy.codegen.ast import Raise

from api_key.api import DeepSeek_api
from db.database import engine, Base, get_db
from db.models import LLMPredict
from model.model_predictor import csv_path, DeepSeekPredictor
from schemas.phone import  DeepSeekResponse, PhoneFeatures, DeepSeekRecordOut

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / 'data' / '手机价格预测.csv'
llm_service = {}

@asynccontextmanager
async def lifespan(app:FastAPI):
    Base.metadata.create_all(bind=engine)

    if not CSV_PATH.exists():
        raise FileNotFoundError(f'not found file,please check {CSV_PATH}')

    api_key, _ = DeepSeek_api()
    llm_service['predictor'] = DeepSeekPredictor(
        csv_path=str(CSV_PATH),
        api_key=api_key,
    )

    yield
    llm_service.clear()
app = FastAPI(
    title="⼆⼿⼿机价格区间预测 API (DeepSeek LLM 版)",
    description="基于通⽤⼤语⾔模型 Few-Shot 提示词⼯程与 MySQL 历史存储的推理服务",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health",summary='查询服务')
def health_check():
    return {"status": "ok", "llm_ready": "predictor" in llm_service}

@app.post("/predict",response_model = DeepSeekResponse,summary="deepseek单台手机预测")
def predict_single(phone:PhoneFeatures,db:Session = Depends(get_db)):
    try:
        hardware_features = phone.model_dump(exclude={"phone_desc"})
        result = llm_service['predictor'].predict_one(hardware_features)
        price_value = int(result["price_label"].rsplit("-", 1)[1])
        result["sub"] = str(phone.battery_power - price_value)

        record = LLMPredict(
            phone_desc=phone.phone_desc,
            price_label=result['price_label'],
            reason=result['reason'],
            predict_money_sub=result["sub"],
        )
        db.add(record)
        db.commit()
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=f"大模型推理或入库失败：{str(e)}")

@app.get("/api/get_record",summary="查询已存在数据")
def get_predict_record(limit:int=20,db:Session=Depends(get_db)):
    records = (
        db.query(LLMPredict).order_by(desc(LLMPredict.created_at)).limit(limit).all()
    )
    return records

if __name__ == '__main__':
    uvicorn.run("main:app", host="0.0.0.0", port=8000,reload=True)