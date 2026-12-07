import datetime
from datetime import datetime
from sqlalchemy import String, Integer, Text, DateTime
from sqlalchemy.orm import mapped_column, Mapped

from db.database import Base


class LLMPredict(Base):
    __tablename__ = 'llm_phone'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    phone_desc: Mapped[str] = mapped_column(String(200), nullable=False, comment="⼿机型号描述")
    price_label: Mapped[str] = mapped_column(String(50), nullable=False, comment="预测价格档位")
    reason: Mapped[str] = mapped_column(Text, nullable=False, comment="⼤模型估价理由")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="提交⽇期")
    predict_money_sub:Mapped[str] = mapped_column(String(255),comment='预测差值')
