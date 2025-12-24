from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import List, Optional
from decimal import Decimal

class TickerDataBase(BaseModel):
    datetime: datetime
    open: float = Field(..., gt=0, description="Opening price must be positive")
    high: float = Field(..., gt=0, description="High price must be positive")
    low: float = Field(..., gt=0, description="Low price must be positive")
    close: float = Field(..., gt=0, description="Closing price must be positive")
    volume: int = Field(..., ge=0, description="Volume must be non-negative")

    @validator('high')
    def high_must_be_highest(cls, v, values):
        if 'low' in values and v < values['low']:
            raise ValueError('High must be greater than or equal to low')
        if 'open' in values and v < values['open']:
            raise ValueError('High must be greater than or equal to open')
        if 'close' in values and v < values['close']:
            raise ValueError('High must be greater than or equal to close')
        return v

    @validator('low')
    def low_must_be_lowest(cls, v, values):
        if 'open' in values and v > values['open']:
            raise ValueError('Low must be less than or equal to open')
        if 'close' in values and v > values['close']:
            raise ValueError('Low must be less than or equal to close')
        return v

    class Config:
        from_attributes = True

class TickerDataCreate(TickerDataBase):
    pass

class TickerDataResponse(TickerDataBase):
    id: int

    class Config:
        from_attributes = True

class StrategyPerformance(BaseModel):
    total_signals: int
    buy_signals: int
    sell_signals: int
    initial_capital: float
    final_capital: float
    total_return_percentage: float
    total_trades: int
    profitable_trades: int
    losing_trades: int
    win_rate_percentage: float
    signals: List[dict]
