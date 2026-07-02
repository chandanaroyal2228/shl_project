from fastapi import FastAPI
from pydantic import BaseModel
import json

app = FastAPI()

with open("data.json") as f:
    catalog = json.load(f)

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: list[Message]

@app.get("/health")
def health():
    return {"status": "ok"}

def recommend_tests(user_text):
    results = []
    for test in catalog:
        if "java" in user_text.lower() and test["type"] == "Technical":
            results.append(test)
        if "personality" in user_text.lower() and test["type"] == "Personality":
            results.append(test)
    if not results:
        results = catalog[:2]
    return results[:5]

@app.post("/chat")
def chat(req: ChatRequest):
    last_user_msg = req.messages[-1].content.lower()

    if "assessment" in last_user_msg and len(req.messages) < 2:
        return {
            "reply": "Can you specify role and experience level?",
            "recommendations": [],
            "end_of_conversation": False
        }

    recs = recommend_tests(last_user_msg)

    recommendations = []
    for r in recs:
        recommendations.append({
            "name": r["name"],
            "url": r["url"],
            "test_type": r["type"][0]
        })

    return {
        "reply": "Here are some recommended assessments.",
        "recommendations": recommendations,
        "end_of_conversation": True
    }