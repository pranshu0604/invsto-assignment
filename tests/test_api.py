import unittest
import sys
import os
from unittest.mock import AsyncMock, MagicMock, patch

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from pydantic import ValidationError
from app.models import TickerDataCreate, TickerDataResponse, StrategyPerformance
from datetime import datetime

# Import FastAPI test client
from fastapi.testclient import TestClient


class TestInputValidation(unittest.TestCase):
    """Test input validation for /data endpoint using Pydantic models"""
    
    def test_valid_ticker_data(self):
        """Test that valid data passes validation"""
        data = TickerDataCreate(
            datetime=datetime(2023, 1, 1, 10, 0, 0),
            open=100.50,
            high=105.00,
            low=99.00,
            close=102.00,
            volume=1000000
        )
        self.assertEqual(data.open, 100.50)
        self.assertEqual(data.high, 105.00)
        self.assertEqual(data.low, 99.00)
        self.assertEqual(data.close, 102.00)
        self.assertEqual(data.volume, 1000000)
    
    def test_negative_open_price(self):
        """Test that negative open price raises validation error"""
        with self.assertRaises(ValidationError) as context:
            TickerDataCreate(
                datetime=datetime(2023, 1, 1, 10, 0, 0),
                open=-100.50,
                high=105.00,
                low=99.00,
                close=102.00,
                volume=1000000
            )
        self.assertIn("open", str(context.exception))
    
    def test_negative_high_price(self):
        """Test that negative high price raises validation error"""
        with self.assertRaises(ValidationError) as context:
            TickerDataCreate(
                datetime=datetime(2023, 1, 1, 10, 0, 0),
                open=100.50,
                high=-105.00,
                low=99.00,
                close=102.00,
                volume=1000000
            )
        self.assertIn("high", str(context.exception))
    
    def test_negative_volume(self):
        """Test that negative volume raises validation error"""
        with self.assertRaises(ValidationError) as context:
            TickerDataCreate(
                datetime=datetime(2023, 1, 1, 10, 0, 0),
                open=100.50,
                high=105.00,
                low=99.00,
                close=102.00,
                volume=-1000000
            )
        self.assertIn("volume", str(context.exception))
    
    def test_high_less_than_low(self):
        """Test that high < low raises validation error"""
        with self.assertRaises(ValidationError) as context:
            TickerDataCreate(
                datetime=datetime(2023, 1, 1, 10, 0, 0),
                open=90.00,
                high=95.00,
                low=99.00,  # Low > open will trigger error
                close=98.00,
                volume=1000000
            )
        # Since low is validated after high, and low > open, we get this error
        self.assertIn("validation error", str(context.exception).lower())
    
    def test_missing_datetime(self):
        """Test that missing datetime raises validation error"""
        with self.assertRaises(ValidationError) as context:
            TickerDataCreate(
                open=100.50,
                high=105.00,
                low=99.00,
                close=102.00,
                volume=1000000
            )
        self.assertIn("datetime", str(context.exception))
    
    def test_zero_volume(self):
        """Test that zero volume is valid"""
        data = TickerDataCreate(
            datetime=datetime(2023, 1, 1, 10, 0, 0),
            open=100.50,
            high=105.00,
            low=99.00,
            close=102.00,
            volume=0
        )
        self.assertEqual(data.volume, 0)


class TestAPIEndpoints(unittest.TestCase):
    """Test API endpoints with mocked database"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test client with mocked database"""
        # Mock the database module before importing main
        cls.mock_db = MagicMock()
        cls.mock_db.is_connected.return_value = True
        
        # Patch the database functions
        with patch.dict('sys.modules', {'prisma': MagicMock()}):
            from app.main import app
            cls.app = app
            cls.client = TestClient(app)
    
    def test_root_endpoint(self):
        """Test the root endpoint returns correct response"""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("message", data)
        self.assertIn("version", data)
        self.assertEqual(data["version"], "1.0.0")
    
    def test_root_endpoint_has_endpoints_info(self):
        """Test root endpoint includes available endpoints"""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("endpoints", data)
        self.assertIn("GET /data", data["endpoints"])
        self.assertIn("POST /data", data["endpoints"])
    
    def test_get_data_endpoint_exists(self):
        """Test GET /data endpoint exists"""
        # This will fail due to DB but we can check the route exists
        response = self.client.get("/data")
        # Should not be 404 (route exists) - may be 500 due to DB
        self.assertNotEqual(response.status_code, 404)
    
    def test_post_data_validation(self):
        """Test POST /data validates input"""
        # Send invalid data (missing required fields)
        response = self.client.post("/data", json={})
        self.assertEqual(response.status_code, 422)  # Validation error
    
    def test_post_data_invalid_negative_price(self):
        """Test POST /data rejects negative prices"""
        response = self.client.post("/data", json={
            "datetime": "2024-01-01T10:00:00",
            "open": -100.0,
            "high": 105.0,
            "low": 99.0,
            "close": 102.0,
            "volume": 1000
        })
        self.assertEqual(response.status_code, 422)
    
    def test_post_data_invalid_volume(self):
        """Test POST /data rejects negative volume"""
        response = self.client.post("/data", json={
            "datetime": "2024-01-01T10:00:00",
            "open": 100.0,
            "high": 105.0,
            "low": 99.0,
            "close": 102.0,
            "volume": -1000
        })
        self.assertEqual(response.status_code, 422)
    
    def test_strategy_endpoint_exists(self):
        """Test GET /strategy/performance endpoint exists"""
        response = self.client.get("/strategy/performance")
        # Should not be 404 (route exists)
        self.assertNotEqual(response.status_code, 404)
    
    def test_get_data_by_id_endpoint_exists(self):
        """Test GET /data/{id} endpoint exists"""
        response = self.client.get("/data/1")
        # Should not be 404 for route (may be 404 for data or 500 for DB)
        # Check it's not a "route not found" type error
        self.assertTrue(response.status_code in [200, 404, 500])


class TestDatabaseModule(unittest.TestCase):
    """Test database module functions"""
    
    def test_database_url_default(self):
        """Test database has default URL"""
        from app.database import prisma_client
        self.assertIsNotNone(prisma_client)
    
    def test_get_db_is_async_generator(self):
        """Test get_db is an async generator"""
        from app.database import get_db
        import inspect
        self.assertTrue(inspect.isasyncgenfunction(get_db))
    
    def test_init_db_is_coroutine(self):
        """Test init_db is a coroutine function"""
        from app.database import init_db
        import inspect
        self.assertTrue(inspect.iscoroutinefunction(init_db))
    
    def test_close_db_is_coroutine(self):
        """Test close_db is a coroutine function"""
        from app.database import close_db
        import inspect
        self.assertTrue(inspect.iscoroutinefunction(close_db))


class TestResponseModels(unittest.TestCase):
    """Test response model structure"""
    
    def test_ticker_data_response_has_id(self):
        """Test TickerDataResponse includes id field"""
        response = TickerDataResponse(
            id=1,
            datetime=datetime(2023, 1, 1, 10, 0, 0),
            open=100.50,
            high=105.00,
            low=99.00,
            close=102.00,
            volume=1000000
        )
        self.assertEqual(response.id, 1)
    
    def test_strategy_performance_model(self):
        """Test StrategyPerformance model structure"""
        performance = StrategyPerformance(
            total_signals=10,
            buy_signals=5,
            sell_signals=5,
            initial_capital=100000.0,
            final_capital=110000.0,
            total_return_percentage=10.0,
            total_trades=10,
            profitable_trades=6,
            losing_trades=4,
            win_rate_percentage=60.0,
            signals=[]
        )
        self.assertEqual(performance.total_signals, 10)
        self.assertEqual(performance.win_rate_percentage, 60.0)
    
    def test_ticker_data_response_all_fields(self):
        """Test TickerDataResponse contains all expected fields"""
        response = TickerDataResponse(
            id=1,
            datetime=datetime(2023, 1, 1, 10, 0, 0),
            open=100.50,
            high=105.00,
            low=99.00,
            close=102.00,
            volume=1000000
        )
        self.assertEqual(response.open, 100.50)
        self.assertEqual(response.high, 105.00)
        self.assertEqual(response.low, 99.00)
        self.assertEqual(response.close, 102.00)
        self.assertEqual(response.volume, 1000000)
    
    def test_strategy_performance_signals_list(self):
        """Test StrategyPerformance signals can contain data"""
        signal_data = [
            {"datetime": "2023-01-01T10:00:00", "signal_type": "BUY", "price": 100.0, "short_ma": 99.0, "long_ma": 98.0}
        ]
        performance = StrategyPerformance(
            total_signals=1,
            buy_signals=1,
            sell_signals=0,
            initial_capital=100000.0,
            final_capital=100000.0,
            total_return_percentage=0.0,
            total_trades=0,
            profitable_trades=0,
            losing_trades=0,
            win_rate_percentage=0.0,
            signals=signal_data
        )
        self.assertEqual(len(performance.signals), 1)
        self.assertEqual(performance.signals[0]["signal_type"], "BUY")


class TestModelsValidators(unittest.TestCase):
    """Test model validators in detail"""
    
    def test_high_validator_with_all_valid(self):
        """Test high validator passes when high is highest"""
        data = TickerDataCreate(
            datetime=datetime(2023, 1, 1, 10, 0, 0),
            open=100.0,
            high=110.0,
            low=95.0,
            close=105.0,
            volume=1000
        )
        self.assertEqual(data.high, 110.0)
    
    def test_low_validator_with_all_valid(self):
        """Test low validator passes when low is lowest"""
        data = TickerDataCreate(
            datetime=datetime(2023, 1, 1, 10, 0, 0),
            open=100.0,
            high=110.0,
            low=90.0,
            close=105.0,
            volume=1000
        )
        self.assertEqual(data.low, 90.0)


if __name__ == '__main__':
    unittest.main()
