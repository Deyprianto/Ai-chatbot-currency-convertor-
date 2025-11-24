# chatbot.py
import os
import re
import requests
from typing import TypedDict, Sequence
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, BaseMessage
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY missing in .env")

# Works 100% in Nov 2025
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=api_key,
    temperature=0.3,
    max_tokens=500
)

# Currency aliases
ALIASES = {
    "dollar": "USD", "dollars": "USD", "usd": "USD",
    "euro": "EUR", "euros": "EUR", "eur": "EUR",
    "pound": "GBP", "pounds": "GBP", "gbp": "GBP",
    "yen": "JPY", "jpy": "JPY",
    "taka": "BDT", "takas": "BDT", "bdt": "BDT",
    "rupee": "INR", "rupees": "INR", "inr": "INR",
    "franc": "CHF", "chf": "CHF",
    "yuan": "CNY", "cny": "CNY", "rmb": "CNY",
    "cad": "CAD", "aud": "AUD", "dirham": "AED", "aed": "AED"
}

def get_rates(base="USD"):
    try:
        url = f"https://api.exchangerate-api.com/v4/latest/{base}"
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        return r.json()
    except:
        return {"error": "Rate API down"}

def convert(amount: float, fr: str, to: str):
    fr = ALIASES.get(fr.lower(), fr.upper())
    to = ALIASES.get(to.lower(), to.upper())
    data = get_rates(fr)
    if "error" in data or to not in data["rates"]:
        return None
    rate = data["rates"][to]
    return {
        "from": fr, "to": to,
        "amount": amount,
        "result": round(amount * rate, 2),
        "rate": round(rate, 6),
        "date": data.get("date", "Today")
    }

class State(TypedDict):
    messages: Sequence[BaseMessage]

def router(state: State):
    text = state["messages"][-1].content.lower()
    if any(k in text for k in ["convert", "usd", "eur", "bdt", "taka", "rate", "to ", "in "]):
        return "convert"
    return "chat"

def converter(state: State):
    match = re.search(r"([\d,.\s]+)\s*([a-zA-Z]+)\s*(?:to|in)\s*([a-zA-Z]+)", state["messages"][-1].content, re.I)
    if match:
        try:
            amt = float(re.sub(r"[,\s]", "", match.group(1)))
            fr, to = match.group(2), match.group(3)
            res = convert(amt, fr, to)
            if res:
                msg = f"**{amt:,.2f} {res['from']} = {res['result']:,.2f} {res['to']}**\n\nRate: 1 {res['from']} = {res['rate']:,} {res['to']}\nUpdated: {res['date']}"
                state["messages"].append(AIMessage(content=msg))
                return state
        except:
            pass
    # Fall to AI
    try:
        resp = llm.invoke([SystemMessage(content="You are a currency converter. Be short and accurate.")] + state["messages"][-5:])
        state["messages"].append(AIMessage(content=resp.content))
    except:
        state["messages"].append(AIMessage(content="Try: 100 USD to BDT"))
    return state

graph = StateGraph(State)
graph.add_node("convert", converter)
graph.add_node("chat", converter)
graph.set_conditional_entry_point(router, {"convert": "convert", "chat": "chat"})
graph.add_edge("convert", END)
graph.add_edge("chat", END)
app = graph.compile()

class CurrencyConverterBot:
    def __init__(self):
        self.state = {"messages": []}
        print("CurrencyConverterBot Ready")

    def reply(self, msg: str) -> str:
        self.state["messages"].append(HumanMessage(content=msg))
        result = app.invoke(self.state)
        self.state = result
        for m in reversed(result["messages"]):
            if isinstance(m, AIMessage):
                return m.content
        return "Ask me anything about currency!"