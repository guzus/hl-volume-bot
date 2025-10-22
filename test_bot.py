import asyncio
import sys
import os
from bot import VolumeBot
from config import TradingConfig
from utils import setup_logger
from dotenv import load_dotenv

load_dotenv()

async def test_bot():
    """Test bot functionality"""
    logger = setup_logger("TestBot")

    # Create test configuration
    config = TradingConfig(
        private_key="",  # Not needed for dry run
        symbols=["ETH"],
        max_position_size=100.0,
        order_size_usd=10.0,
        min_spread_bps=5,
        max_spread_bps=50,
        max_daily_loss=50.0,
        max_positions_per_symbol=1,
        min_account_balance=1000.0,
        check_interval=5,
        enable_risk_management=True,
        dry_run=True
    )

    bot = VolumeBot(config)

    try:
        logger.info("Testing bot initialization...")
        await bot.initialize()

        logger.info("Testing market data...")
        market_data = await bot.get_market_data("ETH")
        logger.info(f"Market data: {market_data}")

        logger.info("Testing orderbook...")
        orderbook = await bot.get_orderbook("ETH")
        logger.info(f"Orderbook bids: {orderbook[0][:2] if orderbook else None}")
        logger.info(f"Orderbook asks: {orderbook[1][:2] if orderbook else None}")

        logger.info("Testing order placement...")
        orders = await bot.place_orders("ETH")
        logger.info(f"Orders: {orders}")

        logger.info("Testing risk management...")
        risk_ok = await bot.check_risk_limits()
        logger.info(f"Risk limits OK: {risk_ok}")

        logger.info("All tests completed successfully!")

    except Exception as e:
        logger.error(f"Test failed: {e}")
        raise
    finally:
        if bot.running:
            bot.stop()

if __name__ == "__main__":
    asyncio.run(test_bot())