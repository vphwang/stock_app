import json
import os
import uuid
from typing import List, Dict, Tuple, Any

def load_portfolio(file_path: str = "portfolio.json") -> List[Dict[str, Any]]:
    """
    Loads portfolio data from the local JSON file.
    If the file does not exist, returns an empty list.
    """
    if not os.path.exists(file_path):
        return []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, IOError):
        # Gracefully handle corrupted files or I/O errors
        return []

def save_portfolio(data: List[Dict[str, Any]], file_path: str = "portfolio.json") -> None:
    """
    Saves portfolio data to the local JSON file.
    """
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except IOError as e:
        print(f"Error saving portfolio data: {e}")

def add_transaction(
    sector: str,
    stock_name: str,
    date: str,
    price: float,
    quantity: float,
    file_path: str = "portfolio.json"
) -> None:
    """
    Adds a new transaction to the portfolio.
    """
    portfolio = load_portfolio(file_path)
    new_tx = {
        "id": str(uuid.uuid4()),
        "sector": sector.strip(),
        "stock_name": stock_name.strip().upper(),
        "date": date,
        "price": float(price),
        "quantity": float(quantity),
        "total_investment": round(float(price) * float(quantity), 2)
    }
    portfolio.append(new_tx)
    save_portfolio(portfolio, file_path)

def delete_transaction(tx_id: str, file_path: str = "portfolio.json") -> None:
    """
    Deletes a transaction from the portfolio using its unique ID.
    """
    portfolio = load_portfolio(file_path)
    updated_portfolio = [tx for tx in portfolio if tx.get("id") != tx_id]
    save_portfolio(updated_portfolio, file_path)

def clear_all_data(file_path: str = "portfolio.json") -> None:
    """
    Clears all transactions in the portfolio.
    """
    save_portfolio([], file_path)

def calculate_portfolio_metrics(data: List[Dict[str, Any]]) -> Tuple[float, Dict[str, float]]:
    """
    Calculates total portfolio investment and sector weights.
    Returns a tuple of (total_investment, sector_weights_dict).
    """
    total_investment = 0.0
    sector_totals: Dict[str, float] = {}

    for tx in data:
        cost = tx.get("total_investment", 0.0)
        total_investment += cost
        
        sector = tx.get("sector", "Unknown")
        sector_totals[sector] = sector_totals.get(sector, 0.0) + cost

    # Calculate percentages for sectors
    sector_weights: Dict[str, float] = {}
    if total_investment > 0:
        for sector, total in sector_totals.items():
            sector_weights[sector] = round((total / total_investment) * 100, 2)

    return round(total_investment, 2), sector_weights
