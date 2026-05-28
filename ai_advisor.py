import google.generativeai as genai
from typing import List, Dict, Any

def format_portfolio_for_ai(portfolio: List[Dict[str, Any]]) -> str:
    """
    Converts the raw portfolio transaction data into a clean, readable Markdown table
    for the Gemini AI model to consume as context.
    """
    if not portfolio:
        return "The user's stock portfolio is currently empty. No transactions have been recorded yet."

    markdown_lines = [
        "| No. | Sector | Stock/Ticker | Buy Price | Quantity | Total Investment | Purchase Date |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |"
    ]
    
    for idx, tx in enumerate(portfolio, 1):
        sector = tx.get("sector", "N/A")
        stock = tx.get("stock_name", "N/A")
        price = tx.get("price", 0.0)
        qty = tx.get("quantity", 0.0)
        total = tx.get("total_investment", 0.0)
        date = tx.get("date", "N/A")
        
        markdown_lines.append(
            f"| {idx} | {sector} | {stock} | ₩{price:,.0f} | {qty:,.0f} | ₩{total:,.0f} | {date} |"
        )
        
    return "\n".join(markdown_lines)

def get_chat_response(
    api_key: str,
    model_name: str,
    portfolio: List[Dict[str, Any]],
    user_message: str,
    history: List[Dict[str, str]]
) -> str:
    """
    Initializes the Gemini model using the provided API Key, formats the user's stock
    portfolio as context, sets the advisor's system instructions, and returns the response
    for the new message based on the chat history.
    """
    # Configure the Gemini API client
    genai.configure(api_key=api_key)
    
    # Format current portfolio data to supply as system context
    portfolio_md = format_portfolio_for_ai(portfolio)
    
    system_instruction = (
        "You are a professional financial advisor. You analyze the user's current stock portfolio "
        "and answer their questions professionally. Be concise, insightful, and clear.\n\n"
        "Here is the user's current stock portfolio data:\n"
        f"{portfolio_md}\n\n"
        "Use this portfolio data to answer any questions the user asks. If the portfolio is empty, "
        "politely mention that they have no stocks recorded yet, but you are ready to offer general investment advice. "
        "Always respond in clean, well-formatted Markdown."
    )
    
    # Create the model with system instruction
    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=system_instruction
    )
    
    # Convert history format to Gemini's expected format
    # Gemini API expects: [{'role': 'user'|'model', 'parts': [text]}]
    gemini_history = []
    for chat in history:
        role = chat.get("role")
        content = chat.get("content", "")
        # Map assistant role to model role
        api_role = "model" if role == "assistant" else "user"
        gemini_history.append({
            "role": api_role,
            "parts": [content]
        })
        
    # Start chat session with formatted history
    chat_session = model.start_chat(history=gemini_history)
    
    # Send user message and get response
    response = chat_session.send_message(user_message)
    return response.text
