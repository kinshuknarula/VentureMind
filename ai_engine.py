import os
import streamlit as st
from analytics import business_metrics, menu_metrics, profitability_metrics, daily_sales

def build_context(prepared):
    df = prepared["df"]
    m = business_metrics(df)
    products = menu_metrics(df)
    profit = profitability_metrics(df, prepared["cost_available"])
    daily = daily_sales(df)
    lines = [
        f"Total revenue: ₹{m['revenue']:.2f}",
        f"Orders: {m['orders']}",
        f"Items sold: {m['items']:.0f}",
        f"Average order value: ₹{m['aov']:.2f}",
    ]
    if not products.empty:
        lines.append("Menu performance (top by revenue):")
        for _, row in products.head(10).iterrows():
            lines.append(f"- {row['item']}: revenue ₹{row['Revenue']:.2f}, quantity {row['Quantity_Sold']:.0f}, orders {row['Order_Count']}")
    if profit["available"] and not profit["products"].empty:
        lines.append(f"Matched gross profit: ₹{profit['gross_profit']:.2f}")
        lines.append(f"Matched ingredient cost: ₹{profit['cost']:.2f}")
        lines.append("Profitability is based only on supplied ingredient costs, not full operating expenses.")
    else:
        lines.append("No usable ingredient-cost file was supplied; do not state gross profit or margins.")
    if not daily.empty:
        lines.append(f"Best sales day: {daily.loc[daily['Revenue'].idxmax(), 'Date']} at ₹{daily['Revenue'].max():.2f}")
    return "\n".join(lines)

def answer_business_question(question, prepared):
    api_key = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
    if not api_key:
        return "AI analysis is not configured yet. Add GEMINI_API_KEY in Streamlit Secrets. Your existing dashboard and calculations work without the AI key."
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        context = build_context(prepared)
        prompt = f"""You are VENTUREMIND, a careful business intelligence analyst for a restaurant or cafe.
Answer using only the supplied business context. Do not invent missing figures or claim causation.
Clearly distinguish revenue, gross profit and net profit. Gross profit here uses ingredient costs only and is not net profit.
If cost information is missing, say profitability cannot be calculated.
Be concise, practical and explain uncertainty.

BUSINESS CONTEXT:
{context}

USER QUESTION:
{question}"""
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        return response.text or "The AI service returned an empty response. Please try again."
    except Exception as exc:
        return f"The AI service could not complete this request. Please try again later. (Technical detail: {type(exc).__name__})"
