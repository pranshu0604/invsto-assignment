import pandas as pd
import asyncio
from prisma import Prisma
from datetime import datetime

async def load_excel_data(file_path: str = "HINDALCO_1D.xlsx"):
    """Load data from Excel file and insert into database using Prisma"""
    
    # Read Excel file
    df = pd.read_excel(file_path)
    
    # Print column names to understand the structure
    print(f"Column names: {df.columns.tolist()}")
    print(f"First few rows:\n{df.head()}")
    
    # Standardize column names (remove extra spaces, convert to lowercase)
    df.columns = df.columns.str.strip().str.lower()
    
    # Create Prisma client
    db = Prisma()
    await db.connect()
    
    try:
        # Clear existing data (optional)
        deleted = await db.tickerdata.delete_many()
        print(f"Deleted {deleted} existing records")
        
        records_inserted = 0
        
        for index, row in df.iterrows():
            # Parse datetime - adjust this based on actual format in Excel
            if isinstance(row['datetime'], str):
                dt = pd.to_datetime(row['datetime'])
            else:
                dt = row['datetime']
            
            await db.tickerdata.create(
                data={
                    'datetime': dt,
                    'open': float(row['open']),
                    'high': float(row['high']),
                    'low': float(row['low']),
                    'close': float(row['close']),
                    'volume': int(row['volume'])
                }
            )
            
            records_inserted += 1
        
        print(f"Successfully inserted {records_inserted} records into the database")
        
    except Exception as e:
        print(f"Error loading data: {e}")
        raise
    finally:
        await db.disconnect()

if __name__ == "__main__":
    asyncio.run(load_excel_data())
