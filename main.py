import asyncio
import sys
import os
import argparse
from bot import VolumeBot
from config import TradingConfig
from utils import setup_logger
from dotenv import load_dotenv

load_dotenv()

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description="Hyperliquid Volume Bot")
    parser.add_argument("--dry-run", action="store_true", help="Run in simulation mode without real trades")
    parser.add_argument("--symbols", type=str, help="Comma-separated list of symbols to trade")
    parser.add_argument("--config", type=str, help="Path to configuration file")
    parser.add_argument("--log-level", type=str, default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return parser.parse_args()

async def main():
    """Main entry point"""
    try:
        # Parse command line arguments
        args = parse_arguments()

        # Setup logging
        logger = setup_logger("Main", args.log_level)
        logger.info("Starting Hyperliquid Volume Bot")

        # Load configuration
        try:
            config = TradingConfig.from_env()
            if args.symbols:
                config.symbols = [s.strip() for s in args.symbols.split(",")]
            if args.dry_run:
                config.dry_run = True

            config.validate()
            logger.info("Configuration loaded and validated")

        except Exception as e:
            logger.error(f"Configuration error: {e}")
            sys.exit(1)

        # Create and run bot
        bot = VolumeBot(config)
        await bot.run()

    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
