from typing import List

from openai import OpenAI
import os
from pydantic import BaseModel
import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
class AiResponse(BaseModel):
    messages:List[dict]
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com",
)

app = FastAPI(title="AI聊天机器人")
@app.get("/")
async def root():
    return FileResponse(r"C:\Users\21062\PycharmProjects\PythonProject1\ai聊天机器人\index.html")


@app.post("/chat")
async def chat(request:AiResponse):
    messages=[{"role":"system","content":"You are a helpful assistant"}]+request.messages
    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=messages,
        stream=False,
    )
    reply = response.choices[0].message.content
    return {"reply": reply}



app.mount("/", StaticFiles(directory=r"C:\Users\21062\PycharmProjects\PythonProject1\ai聊天机器人",html=True), name="frontend")







if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)