import os
import asyncio
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from dotenv import load_dotenv

import hyperliquid
from config import TradingConfig
from utils import setup_logger, safe_execute, calculate_position_size_risk

load_dotenv()


class VolumeBot:
    def __init__(self, config: TradingConfig):
        self.config = config
        self.exchange = None
        self.running = False
        self.daily_pnl = 0.0
        self.last_reset = datetime.now().date()
        self.positions = {}
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        return setup_logger("VolumeBot")

    async def initialize(self):
        """Initialize the exchange connection"""
        try:
            if not self.config.dry_run:
                # Initialize Hyperliquid client
                config = {
                    'apiKey': self.config.private_key,
                    'sandbox': True,  # Use testnet by default
                    'enableRateLimit': True,
                }
                self.exchange = hyperliquid.HyperliquidAsync(config)

                # Test connection
                balance = await self.exchange.fetch_balance()
                account_value = balance['USDT']['total'] if 'USDT' in balance else 0
                self.logger.info(f"Connected successfully. Account balance: {account_value}")

                if account_value < self.config.min_account_balance:
                    self.logger.warning(f"Account balance ({account_value}) below minimum ({self.config.min_account_balance})")
            else:
                self.logger.info("Running in DRY RUN mode - no real trades will be executed")

        except Exception as e:
            self.logger.error(f"Failed to initialize: {e}")
            raise

    async def get_market_data(self, symbol: str) -> Optional[Dict]:
        """Get current market data for a symbol"""
        try:
            if not self.exchange:
                # In dry run mode, simulate market data
                simulated_prices = {
                    'ETH': 3000.0,
                    'BTC': 60000.0,
                    'SOL': 150.0
                }
                base_price = simulated_prices.get(symbol, 1000.0)
                # Add some random variation
                import random
                variation = random.uniform(-0.01, 0.01)
                current_price = base_price * (1 + variation)

                return {
                    'symbol': symbol,
                    'price': current_price,
                    'priceDecimals': 2 if symbol == 'BTC' else 1,
                    'szDecimals': 6 if symbol == 'BTC' else 3
                }
            else:
                # Get real market data
                ticker = await self.exchange.fetch_ticker(f"{symbol}/USDT")
                return {
                    'symbol': symbol,
                    'price': ticker['last'],
                    'priceDecimals': self._get_price_decimals(symbol),
                    'szDecimals': self._get_size_decimals(symbol)
                }
        except Exception as e:
            self.logger.error(f"Error getting market data for {symbol}: {e}")
            return None

    async def get_orderbook(self, symbol: str) -> Optional[Tuple[List, List]]:
        """Get orderbook for a symbol (bids, asks)"""
        try:
            market_data = await self.get_market_data(symbol)
            if not market_data:
                return None

            mid_price = market_data['price']

            # In dry run mode, simulate orderbook
            if not self.exchange:
                spread = self.config.min_spread_bps / 10000 * mid_price
                bids = [[mid_price - spread, 1000]]
                asks = [[mid_price + spread, 1000]]
                return bids, asks
            else:
                # Get real orderbook
                orderbook = await self.exchange.fetch_order_book(f"{symbol}/USDT", limit=5)
                return orderbook['bids'], orderbook['asks']

        except Exception as e:
            self.logger.error(f"Error getting orderbook for {symbol}: {e}")
            return None

    def _get_price_decimals(self, symbol: str) -> int:
        """Get price decimals for symbol"""
        if symbol == 'BTC':
            return 2
        elif symbol == 'ETH':
            return 1
        else:
            return 3

    def _get_size_decimals(self, symbol: str) -> int:
        """Get size decimals for symbol"""
        if symbol == 'BTC':
            return 6
        elif symbol == 'ETH':
            return 3
        else:
            return 2

    async def calculate_position_size(self, symbol: str, price: float) -> float:
        """Calculate position size based on risk management"""
        # Simple position sizing based on config
        size_usd = min(self.config.order_size_usd, self.config.max_position_size)
        return size_usd / price

    async def place_orders(self, symbol: str):
        """Place buy and sell orders for volume generation"""
        try:
            market_data = await self.get_market_data(symbol)
            if not market_data:
                return

            orderbook = await self.get_orderbook(symbol)
            if not orderbook:
                return

            bids, asks = orderbook
            if not bids or not asks:
                return

            best_bid = bids[0][0]
            best_ask = asks[0][0]
            mid_price = (best_bid + best_ask) / 2

            # Calculate position size using risk management
            position_size = await self.calculate_position_size(symbol, mid_price)

            if position_size <= 0:
                self.logger.debug(f"No available position size for {symbol}")
                return

            # Place buy order slightly below mid price
            buy_price = mid_price * (1 - self.config.min_spread_bps / 20000)

            # Place sell order slightly above mid price
            sell_price = mid_price * (1 + self.config.min_spread_bps / 20000)

            # Round to appropriate precision
            sz_decimals = market_data.get('szDecimals', 6)
            price_decimals = market_data.get('priceDecimals', 6)
            position_size = round(position_size, sz_decimals)

            if position_size > 0:
                if self.config.dry_run:
                    self.logger.info(f"[DRY RUN] Would place orders for {symbol}: Buy @ {buy_price:.{price_decimals}f}, Sell @ {sell_price:.{price_decimals}f}, Size: {position_size}")
                    return {"status": "dry_run"}, {"status": "dry_run"}

                # Place buy order using CCXT interface
                buy_order = {
                    'symbol': f"{symbol}/USDT",
                    'type': 'limit',
                    'side': 'buy',
                    'amount': position_size,
                    'price': round(buy_price, price_decimals),
                }

                # Place sell order using CCXT interface
                sell_order = {
                    'symbol': f"{symbol}/USDT",
                    'type': 'limit',
                    'side': 'sell',
                    'amount': position_size,
                    'price': round(sell_price, price_decimals),
                }

                # Submit orders
                buy_result = await safe_execute(self.exchange.create_limit_buy_order(
                    buy_order['symbol'], buy_order['amount'], buy_order['price']
                ), timeout=5.0)
                sell_result = await safe_execute(self.exchange.create_limit_sell_order(
                    sell_order['symbol'], sell_order['amount'], sell_order['price']
                ), timeout=5.0)

                if buy_result and sell_result:
                    self.logger.info(f"Placed orders for {symbol}: Buy @ {buy_price:.{price_decimals}f}, Sell @ {sell_price:.{price_decimals}f}, Size: {position_size}")
                else:
                    self.logger.warning(f"Failed to place one or both orders for {symbol}")

                return buy_result, sell_result

        except Exception as e:
            self.logger.error(f"Error placing orders for {symbol}: {e}")
            return None

    async def check_risk_limits(self) -> bool:
        """Check if bot is within risk limits"""
        # Reset daily PnL if new day
        if datetime.now().date() > self.last_reset:
            self.daily_pnl = 0.0
            self.last_reset = datetime.now().date()

        # Check daily loss limit
        if self.daily_pnl < -self.config.max_daily_loss:
            self.logger.warning(f"Daily loss limit exceeded: {self.daily_pnl}")
            return False

        return True

    async def cancel_all_orders(self, symbol: str = None):
        """Cancel all open orders, optionally for a specific symbol"""
        try:
            if self.config.dry_run:
                if symbol:
                    self.logger.info(f"[DRY RUN] Would cancel all orders for {symbol}")
                else:
                    self.logger.info("[DRY RUN] Would cancel all orders")
                return

            if symbol:
                await safe_execute(self.exchange.cancel_all_orders(f"{symbol}/USDT"), timeout=5.0)
                self.logger.info(f"Cancelled all orders for {symbol}")
            else:
                for symbol in self.config.symbols:
                    await safe_execute(self.exchange.cancel_all_orders(f"{symbol}/USDT"), timeout=5.0)
                self.logger.info("Cancelled all orders")
        except Exception as e:
            self.logger.error(f"Error cancelling orders: {e}")

    async def run(self):
        """Main bot loop"""
        await self.initialize()
        self.running = True

        self.logger.info("Starting volume bot...")

        try:
            while self.running:
                # Check risk limits
                if not await self.check_risk_limits():
                    self.logger.warning("Risk limits exceeded, stopping bot")
                    break

                # Place orders for each symbol
                for symbol in self.config.symbols:
                    try:
                        await self.place_orders(symbol)
                    except Exception as e:
                        self.logger.error(f"Error processing {symbol}: {e}")

                # Wait before next iteration
                await asyncio.sleep(self.config.check_interval)

        except KeyboardInterrupt:
            self.logger.info("Bot stopped by user")
        except Exception as e:
            self.logger.error(f"Bot error: {e}")
        finally:
            self.running = False
            await self.cancel_all_orders()
            self.logger.info("Bot stopped")

    def stop(self):
        """Stop the bot"""
        self.running = False

