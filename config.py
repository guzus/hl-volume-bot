import os
from typing import List
from dataclasses import dataclass

@dataclass
class TradingConfig:
    """Configuration for the volume bot"""

    # API Configuration
    private_key: str

    # Trading Parameters
    symbols: List[str]
    max_position_size: float
    order_size_usd: float
    min_spread_bps: int
    max_spread_bps: int

    # Risk Management
    max_daily_loss: float
    max_positions_per_symbol: int
    min_account_balance: float

    # Operational Parameters
    check_interval: int
    enable_risk_management: bool
    dry_run: bool

    @classmethod
    def from_env(cls) -> 'TradingConfig':
        """Create configuration from environment variables"""

        private_key = os.getenv("HYPERLIQUID_PRIVATE_KEY")
        dry_run = os.getenv("DRY_RUN", "false").lower() == "true"

        if not private_key and not dry_run:
            raise ValueError("HYPERLIQUID_PRIVATE_KEY environment variable is required when not in dry run mode")

        symbols_str = os.getenv("SYMBOLS", "ETH,BTC")
        symbols = [s.strip() for s in symbols_str.split(",")]

        return cls(
            private_key=private_key or "",
            symbols=symbols,
            max_position_size=float(os.getenv("MAX_POSITION_SIZE", "100.0")),
            order_size_usd=float(os.getenv("ORDER_SIZE_USD", "10.0")),
            min_spread_bps=int(os.getenv("MIN_SPREAD_BPS", "5")),
            max_spread_bps=int(os.getenv("MAX_SPREAD_BPS", "50")),
            max_daily_loss=float(os.getenv("MAX_DAILY_LOSS", "50.0")),
            max_positions_per_symbol=int(os.getenv("MAX_POSITIONS_PER_SYMBOL", "1")),
            min_account_balance=float(os.getenv("MIN_ACCOUNT_BALANCE", "1000.0")),
            check_interval=int(os.getenv("CHECK_INTERVAL", "5")),
            enable_risk_management=os.getenv("ENABLE_RISK_MANAGEMENT", "true").lower() == "true",
            dry_run=dry_run,
        )

    def validate(self) -> bool:
        """Validate configuration parameters"""

        if self.order_size_usd <= 0:
            raise ValueError("ORDER_SIZE_USD must be positive")

        if self.max_position_size <= 0:
            raise ValueError("MAX_POSITION_SIZE must be positive")

        if self.min_spread_bps <= 0 or self.max_spread_bps <= 0:
            raise ValueError("Spread values must be positive")

        if self.min_spread_bps > self.max_spread_bps:
            raise ValueError("MIN_SPREAD_BPS cannot be greater than MAX_SPREAD_BPS")

        if self.check_interval <= 0:
            raise ValueError("CHECK_INTERVAL must be positive")

        if not self.symbols:
            raise ValueError("At least one symbol must be specified")

        return True