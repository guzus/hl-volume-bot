import logging
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
    """Setup a logger with consistent formatting"""
    logger = logging.getLogger(name)

    if not logger.handlers:
        # Create console handler
        handler = logging.StreamHandler()
        handler.setLevel(getattr(logging, level.upper()))

        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)

        # Add handler to logger
        logger.addHandler(handler)
        logger.setLevel(getattr(logging, level.upper()))

    return logger

async def safe_execute(coro, timeout: float = 10.0, default=None):
    """Safely execute a coroutine with timeout"""
    try:
        return await asyncio.wait_for(coro, timeout=timeout)
    except asyncio.TimeoutError:
        logging.warning(f"Operation timed out after {timeout} seconds")
        return default
    except Exception as e:
        logging.error(f"Operation failed: {e}")
        return default

def format_price(price: float, decimals: int) -> str:
    """Format price with specified decimals"""
    return f"{price:.{decimals}f}"

def format_size(size: float, decimals: int) -> str:
    """Format size with specified decimals"""
    return f"{size:.{decimals}f}"

def calculate_spread_bps(bid_price: float, ask_price: float) -> float:
    """Calculate spread in basis points"""
    mid_price = (bid_price + ask_price) / 2
    spread = ask_price - bid_price
    return (spread / mid_price) * 10000

def is_market_open() -> bool:
    """Check if market is open (simplified - crypto markets are 24/7)"""
    # Crypto markets are always open, but you could add specific logic here
    return True

def get_timestamp() -> str:
    """Get current timestamp as string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

class RateLimiter:
    """Simple rate limiter"""

    def __init__(self, max_calls: int, time_window: float):
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls = []

    async def acquire(self):
        """Acquire a call slot"""
        now = asyncio.get_event_loop().time()

        # Remove old calls outside the time window
        self.calls = [call_time for call_time in self.calls if now - call_time < self.time_window]

        # Check if we can make a call
        if len(self.calls) >= self.max_calls:
            sleep_time = self.time_window - (now - self.calls[0])
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
                return await self.acquire()

        self.calls.append(now)

def calculate_position_size_risk(
    account_value: float,
    current_position: float,
    max_position_size: float,
    risk_per_trade: float = 0.02
) -> float:
    """Calculate position size based on risk management"""

    # Use 2% of account value per trade as default
    max_risk_amount = account_value * risk_per_trade

    # Limit by configured maximum position size
    max_size = min(max_risk_amount, max_position_size)

    # Account for current position
    available_size = max_size - abs(current_position)

    return max(0, available_size)