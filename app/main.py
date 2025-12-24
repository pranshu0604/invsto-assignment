from fastapi import FastAPI, HTTPException, status, Depends
from typing import List
from app.database import get_db, init_db, close_db
from app.models import TickerDataCreate, TickerDataResponse, StrategyPerformance
from app.strategy import MovingAverageCrossoverStrategy
from prisma import Prisma
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Trading Data API",
    description="API for managing ticker data and executing trading strategies",
    version="1.0.0"
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database connection on startup"""
    await init_db()
    logger.info("Database connected successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Close database connection on shutdown"""
    await close_db()
    logger.info("Database disconnected")

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint for health check"""
    return {
        "message": "Trading Data API is running",
        "version": "1.0.0",
        "endpoints": {
            "GET /data": "Fetch all records",
            "GET /data/{id}": "Fetch record by ID",
            "POST /data": "Add new records",
            "GET /strategy/performance": "Get strategy performance"
        }
    }

@app.get("/data", response_model=List[TickerDataResponse], tags=["Data"])
async def get_all_data(
    skip: int = 0,
    limit: int = 1000,
    db: Prisma = Depends(get_db)
):
    """
    Fetch all ticker data records from the database
    
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return
    """
    try:
        records = await db.tickerdata.find_many(
            skip=skip,
            take=limit,
            order={'datetime': 'asc'}
        )
        logger.info(f"Retrieved {len(records)} records from database")
        return records
    except Exception as e:
        logger.error(f"Error fetching data: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching data: {str(e)}"
        )

@app.post("/data", response_model=TickerDataResponse, status_code=status.HTTP_201_CREATED, tags=["Data"])
async def create_data(
    ticker_data: TickerDataCreate,
    db: Prisma = Depends(get_db)
):
    """
    Add a new ticker data record to the database
    
    The request body should contain:
    - **datetime**: Timestamp of the data point
    - **open**: Opening price (must be positive)
    - **high**: Highest price (must be >= open, low, close)
    - **low**: Lowest price (must be <= open, high, close)
    - **close**: Closing price (must be positive)
    - **volume**: Trading volume (must be non-negative integer)
    """
    try:
        # Check if record with this datetime already exists
        existing = await db.tickerdata.find_unique(
            where={'datetime': ticker_data.datetime}
        )
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Record with datetime {ticker_data.datetime} already exists"
            )
        
        # Create new record
        db_ticker_data = await db.tickerdata.create(
            data={
                'datetime': ticker_data.datetime,
                'open': float(ticker_data.open),
                'high': float(ticker_data.high),
                'low': float(ticker_data.low),
                'close': float(ticker_data.close),
                'volume': ticker_data.volume
            }
        )
        
        logger.info(f"Created new record for datetime: {ticker_data.datetime}")
        return db_ticker_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating data: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating data: {str(e)}"
        )


@app.get("/data/{id}", response_model=TickerDataResponse, tags=["Data"])
async def get_data_by_id(
    id: int,
    db: Prisma = Depends(get_db)
):
    """
    Fetch a single ticker data record by ID
    
    - **id**: The unique identifier of the record
    """
    try:
        record = await db.tickerdata.find_unique(
            where={'id': id}
        )
        
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Record with id {id} not found"
            )
        
        logger.info(f"Retrieved record with id: {id}")
        return record
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching data by id: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching data: {str(e)}"
        )


@app.get("/strategy/performance", response_model=StrategyPerformance, tags=["Strategy"])
async def get_strategy_performance(
    short_window: int = 50,
    long_window: int = 200,
    initial_capital: float = 100000,
    db: Prisma = Depends(get_db)
):
    """
    Calculate and return the performance of a Moving Average Crossover Strategy
    
    - **short_window**: Short-term moving average window (default: 50)
    - **long_window**: Long-term moving average window (default: 200)
    - **initial_capital**: Initial capital for backtesting (default: 100000)
    
    Returns:
    - Total number of buy/sell signals
    - Initial and final capital
    - Total return percentage
    - Number of trades and win rate
    - List of all signals with timestamps and prices
    """
    try:
        # Validate parameters
        if short_window >= long_window:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Short window must be less than long window"
            )
        
        if short_window < 1 or long_window < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Window sizes must be positive integers"
            )
        
        if initial_capital <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Initial capital must be positive"
            )
        
        # Fetch all data from database
        records = await db.tickerdata.find_many(
            order={'datetime': 'asc'}
        )
        
        if not records:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No data found in database. Please load data first."
            )
        
        if len(records) < long_window:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient data. Need at least {long_window} records, but only {len(records)} available."
            )
        
        # Convert Prisma objects to dictionaries
        data = [
            {
                'datetime': record.datetime,
                'open': float(record.open),
                'high': float(record.high),
                'low': float(record.low),
                'close': float(record.close),
                'volume': record.volume
            }
            for record in records
        ]
        
        # Initialize strategy and calculate performance
        strategy = MovingAverageCrossoverStrategy(
            short_window=short_window,
            long_window=long_window,
            initial_capital=initial_capital
        )
        
        performance = strategy.calculate_performance(data)
        
        logger.info(f"Strategy performance calculated: {performance['total_return_percentage']:.2f}% return")
        return performance
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating strategy performance: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating strategy performance: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
