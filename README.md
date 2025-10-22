# Hyperliquid Volume Bot

A simple volume trading bot for Hyperliquid designed to generate trading volume while minimizing losses through tight spread management and risk controls.

## Features

- **Volume Generation**: Places simultaneous buy and sell orders around the mid-price
- **Risk Management**: Built-in position sizing, daily loss limits, and account balance checks
- **Configurable**: Easily adjust trading parameters via environment variables
- **Dry Run Mode**: Test the bot without risking real money
- **Multi-Symbol Support**: Trade multiple symbols simultaneously
- **Logging**: Comprehensive logging for monitoring and debugging

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd hl-volume-bot
```

2. Install dependencies using UV:
```bash
uv sync
```

3. Copy the example environment file:
```bash
cp .env.example .env
```

4. Edit the `.env` file with your configuration.

## Configuration

Create a `.env` file with the following variables:

```bash
# Required: Your Hyperliquid private key
HYPERLIQUID_PRIVATE_KEY=your_private_key_here

# Trading Parameters
SYMBOLS=ETH,BTC
MAX_POSITION_SIZE=100.0
ORDER_SIZE_USD=10.0
MIN_SPREAD_BPS=5
MAX_SPREAD_BPS=50

# Risk Management
MAX_DAILY_LOSS=50.0
MAX_POSITIONS_PER_SYMBOL=1
MIN_ACCOUNT_BALANCE=1000.0
ENABLE_RISK_MANAGEMENT=true

# Operational Parameters
CHECK_INTERVAL=5
DRY_RUN=false
```

### Configuration Parameters

- `HYPERLIQUID_PRIVATE_KEY`: Your Hyperliquid API private key (required)
- `SYMBOLS`: Comma-separated list of symbols to trade (default: ETH,BTC)
- `MAX_POSITION_SIZE`: Maximum position size in USD (default: 100.0)
- `ORDER_SIZE_USD`: Size of each order in USD (default: 10.0)
- `MIN_SPREAD_BPS`: Minimum spread in basis points (default: 5)
- `MAX_SPREAD_BPS`: Maximum spread in basis points (default: 50)
- `MAX_DAILY_LOSS`: Maximum daily loss in USD (default: 50.0)
- `MAX_POSITIONS_PER_SYMBOL`: Maximum positions per symbol (default: 1)
- `MIN_ACCOUNT_BALANCE`: Minimum account balance to operate (default: 1000.0)
- `ENABLE_RISK_MANAGEMENT`: Enable/disable risk management (default: true)
- `CHECK_INTERVAL`: Seconds between trading iterations (default: 5)
- `DRY_RUN`: Run in simulation mode without real trades (default: false)

## Usage

### Basic Usage

```bash
# Run with default configuration from .env file
python main.py
```

### Command Line Options

```bash
# Run in dry run mode (no real trades)
python main.py --dry-run

# Override symbols
python main.py --symbols "ETH,SOL"

# Set log level
python main.py --log-level DEBUG

# Display help
python main.py --help
```

## Strategy

The bot operates by:

1. **Market Analysis**: Continuously monitors market prices for configured symbols
2. **Order Placement**: Places simultaneous buy and sell limit orders around the mid-price
3. **Spread Management**: Maintains tight spreads (configurable in basis points)
4. **Risk Controls**: Enforces position limits, daily loss limits, and account balance requirements
5. **Volume Generation**: Creates trading volume through frequent order placement and cancellation

## Risk Management

- **Position Sizing**: Limits position sizes based on account value and configured parameters
- **Daily Loss Limits**: Automatically stops trading if daily loss exceeds threshold
- **Account Balance Checks**: Verifies minimum account balance before trading
- **Order Size Limits**: Enforces maximum order sizes to control exposure
- **Timeout Protection**: Orders include timeout mechanisms to prevent stuck positions

## Monitoring

The bot provides comprehensive logging including:

- Order placement confirmations
- Account status updates
- Risk limit warnings
- Error messages and debug information

## Safety Features

- **Dry Run Mode**: Test strategy without risking capital
- **Emergency Stop**: Immediate cancellation of all orders on Ctrl+C
- **Error Handling**: Robust error handling with automatic recovery
- **Connection Validation**: Verifies exchange connection before trading
- **Configuration Validation**: Validates all parameters before starting

## Disclaimer

This bot is for educational and testing purposes. Trading cryptocurrencies involves significant risk. Use at your own risk and never trade with funds you cannot afford to lose. Always test thoroughly in dry run mode before using with real funds.

## Requirements

- Python 3.11+
- Hyperliquid account with API access
- Sufficient account balance to meet minimum requirements

## Support

For issues and questions, please create an issue in the repository or refer to the Hyperliquid API documentation.