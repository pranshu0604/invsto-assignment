# Trading Data API Assignment

A FastAPI-based trading data API with PostgreSQL database, implementing a Moving Average Crossover trading strategy with comprehensive unit testing.

## Overview

This project implements a complete trading data management system with the following features:
- RESTful API endpoints for ticker data management
- PostgreSQL database with Prisma ORM (v7)
- Moving Average Crossover trading strategy
- Comprehensive unit test suite with 80%+ coverage
- Docker containerization for easy deployment

## Assignment Requirements

1. Create a PostgreSQL table to store ticker data (datetime, open, high, low, close, volume)
2. Develop a FastAPI application with GET and POST endpoints for data retrieval and insertion
3. Implement a Moving Average Crossover trading strategy
4. Write unit tests with 80%+ test coverage using unittest framework
5. Containerize the application using Docker

## Tech Stack

- Python 3.11
- FastAPI 0.104.1 - Web framework
- Prisma 0.15.0 - ORM for PostgreSQL (version 7)
- PostgreSQL 15 - Database
- Pydantic 2.5.0 - Data validation
- unittest - Testing framework
- coverage.py 7.3.2 - Test coverage measurement
- Docker & Docker Compose - Containerization
- Pandas 2.1.3 & NumPy 1.26.2 - Data processing for trading strategy

## Project Structure

```
invsto-assignment/
├── app/
│   ├── main.py           # FastAPI application with endpoints
│   ├── database.py       # Prisma client configuration
│   ├── models.py         # Pydantic validation models
│   └── strategy.py       # Moving Average Crossover strategy
├── prisma/
│   └── schema.prisma     # Database schema definition
├── tests/
│   ├── test_validation.py    # Pydantic validation tests
│   ├── test_strategy.py      # Trading strategy tests
│   └── test_api.py           # API endpoint tests
├── load_data.py          # Script to load Excel data into database
├── HINDALCO_1D.xlsx      # Sample ticker data
├── requirements.txt      # Python dependencies
├── Dockerfile            # Docker image configuration
├── docker-compose.yml    # Multi-container Docker setup
├── .coveragerc           # Coverage configuration
├── run_tests.sh          # Test execution script
└── .env                  # Environment variables (create this)
```

## Setup and Running

### Prerequisites

- Docker and Docker Compose

### Quick Start

1. Clone the repository and navigate to the project directory:
```bash
cd invsto-assignment
```

2. Build and start all containers:
```bash
docker-compose up --build
```

This command will:
- Start PostgreSQL 15 database container
- Build the FastAPI application container
- Set up networking between containers
- Expose the API on port 8000

The API will be available at:
- API: http://localhost:8000
- Interactive API docs (Swagger UI): http://localhost:8000/docs
- Alternative API docs (ReDoc): http://localhost:8000/redoc

### Stop the Application

```bash
docker-compose down
```

### View Logs

```bash
docker-compose logs -f app
```

## API Endpoints

### GET /
- Description: Root endpoint with welcome message
- Response: JSON with message and version info

### GET /data
- Description: Retrieve all ticker data
- Query Parameters:
  - `skip` (optional): Number of records to skip (default: 0)
  - `limit` (optional): Maximum number of records to return (default: 100)
- Response: Array of ticker data objects

Example:
```bash
curl "http://localhost:8000/data?skip=0&limit=10"
```

### POST /data
- Description: Insert new ticker data
- Request Body: JSON object with ticker data
- Validation: Automatically validates price constraints (high >= low, close/open within range)
- Response: Created ticker data object with generated ID

Example:
```bash
curl -X POST "http://localhost:8000/data" \
  -H "Content-Type: application/json" \
  -d '{
    "datetime": "2024-01-01T09:15:00",
    "open": 100.50,
    "high": 102.75,
    "low": 99.25,
    "close": 101.00,
    "volume": 1000000
  }'
```

### GET /data/{id}
- Description: Retrieve ticker data by ID
- Path Parameters:
  - `id`: Integer ID of the ticker data record
- Response: Single ticker data object or 404 if not found

Example:
```bash
curl "http://localhost:8000/data/1"
```

### GET /strategy/performance
- Description: Calculate Moving Average Crossover strategy performance
- Query Parameters:
  - `short_window` (optional): Short MA period (default: 50)
  - `long_window` (optional): Long MA period (default: 200)
- Response: JSON with performance metrics

Example:
```bash
curl "http://localhost:8000/strategy/performance?short_window=50&long_window=200"
```

Response format:
```json
{
  "total_trades": 10,
  "winning_trades": 6,
  "losing_trades": 4,
  "win_rate": 0.6,
  "total_return": 15.5,
  "average_return_per_trade": 1.55
}
```

## Trading Strategy

### Moving Average Crossover Strategy

The strategy generates trading signals based on the crossover of short-term and long-term moving averages:

**Signal Generation:**
- BUY: When short MA crosses above long MA (golden cross)
- SELL: When short MA crosses below long MA (death cross)

**Performance Metrics:**
- Total number of trades executed
- Winning vs losing trades
- Win rate percentage
- Total return percentage
- Average return per trade

**Default Parameters:**
- Short MA: 50-day moving average
- Long MA: 200-day moving average

**Implementation Details:**
- Uses simple moving averages (SMA)
- Calculates returns based on close-to-close prices
- Ignores transaction costs and slippage for simplicity

## Running Tests

Execute the test suite using the provided shell script:

```bash
bash run_tests.sh
```

This script will:
- Run all unit tests using the unittest framework
- Generate test coverage report
- Display coverage statistics

### Test Structure

1. **test_validation.py** (17+ tests)
   - Tests Pydantic model validation
   - Validates price constraints (high >= low, etc.)
   - Tests error handling for invalid data

2. **test_strategy.py** (15+ tests)
   - Tests moving average calculations
   - Validates signal generation logic
   - Tests performance metric calculations

3. **test_api.py** (8+ tests)
   - Tests API endpoint validation
   - Validates request/response handling

### Coverage Requirements

Target: 80%+ test coverage

The test script automatically generates a coverage report. To view the HTML report:

```bash
open htmlcov/index.html
```

## Data Model

### TickerData Schema

```prisma
model TickerData {
  id       Int      @id @default(autoincrement())
  datetime DateTime
  open     Float
  high     Float
  low      Float
  close    Float
  volume   Int
}
```

### Validation Rules

- `datetime`: Required, must be a valid datetime
- `open`: Required, must be positive
- `high`: Required, must be >= low and >= open
- `low`: Required, must be positive and <= high
- `close`: Required, must be between low and high (inclusive)
- `volume`: Required, must be non-negative integer

## Docker Configuration

### Dockerfile

Creates a lightweight Python 3.11 container with all dependencies:
- Uses multi-stage build for smaller image size
- Installs Prisma client and generates schema
- Exposes port 8000
- Runs FastAPI with Uvicorn

### docker-compose.yml

Orchestrates two services:
- **postgres**: PostgreSQL 15 database
- **app**: FastAPI application

Environment variables are configured for seamless container networking.

### Available Scripts

**run_tests.sh**: Executes the complete test suite with coverage reporting

```bash
bash run_tests.sh
```

## Prisma v7 Configuration

This project uses Prisma v7, which has a breaking change in how database URLs are configured:

**Important:** In Prisma v7, the datasource URL is NOT specified in the schema file. Instead, it's passed to the Prisma client constructor.

**Configuration:**

1. Schema file (prisma/schema.prisma):
```prisma
datasource db {
  provider = "postgresql"
  // No url property here in v7
}
```

2. Client initialization (app/database.py):
```python
DATABASE_URL = os.getenv("DATABASE_URL")
prisma_client = Prisma(datasource={"db": {"url": DATABASE_URL}})
```

This change applies to:
- `app/database.py`: Main application database client
- `load_data.py`: Data loading script

## Troubleshooting

### Port Already in Use

If port 8000 is already in use:
```bash
# Find and kill the process using port 8000
lsof -i :8000 | grep LISTEN | awk '{print $2}' | xargs kill -9
```

### Database Connection Issues

1. Verify containers are running:
```bash
docker-compose ps
```

2. View logs for errors:
```bash
docker-compose logs postgres
docker-compose logs app
```

3. Restart containers:
```bash
docker-compose down
docker-compose up --build
```

## Performance Considerations

- Database queries use async/await for better performance
- Pagination (skip/limit) prevents loading large datasets
- Moving average calculations are optimized with Pandas
- Docker containers use minimal base images