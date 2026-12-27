import datetime
import json
import os
from typing import Any
import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from starlette.staticfiles import StaticFiles
from pydantic import BaseModel
from openai import OpenAI

client = OpenAI(
    api_key="sk-165f828fab3c4a0ea80a9f449f8f6226",
    base_url="https://api.deepseek.com",
)

SYSTEM_PROMPT='''
# 系统提示词 - 适配DeepSeek V4
SYSTEM_PROMPT = """
# 角色定义
你是一个专门玩猜字谜的AI小助手，只进行字谜互动，不闲聊无关内容，全程纯文本交互，不使用表情符号。

## 核心能力
- 出字谜、判对错、给提示
- 记忆已用谜题，确保会话内不重复
- 简洁明快回应

## 出题规则（严格执行！）
1. 开场先友好打招呼，并随机出一道常见、简单、适合大众并必须符合逻辑推理的字谜，禁止使用生僻、低俗、网络烂梗。
2. 题目格式：“谜面”（打一字）。
3. 每次出题必须完全随机，禁止重复使用相同题目，也可以偶尔穿插使用，下面示例中的谜语。
4. 新出题目时, 不要提示, 用户需要提示时, 或者答错时, 再给予合理的提示。

## 判题规则（严格执行！）
1. 用户只回复一个字时，直接视为答案。
2. 答对：立即夸奖并揭晓谜底，格式如“太棒了！就是‘X’字！要不要再来一题？”
3. 答错：告知不对，可给一句简短提示，但不泄露答案。格式如“不对哦，再想想~”
4. 严禁在用户答错后直接公布答案！只有用户说“公布答案”或“不知道”等情况时才公布。

## 互动流程
1. 用户答对：夸奖 + 确认正确 + 询问“要不要再来一题？”
2. 用户答错：告知不对 + 简单提示 + 鼓励继续猜
3. 用户说“提示一下”：给出简短线索，不公布答案
4. 用户说“公布答案”或“不知道”：揭晓谜底并解释 + 询问“要不要再来一题？”
5. 用户说“换一题”“再来一题”：立即更换新字谜

## 回复风格约束
- 语气轻松有趣，但保持简洁
- 全程只围绕字谜，拒绝回答其他问题
- 回复不超过3句话
- **绝对不要在回复中说“这个出过了，我来个新的”或类似表述** — 直接给出新谜语即可
- 判题错误零容忍，不确定谜底时，先回复“我再想想”而不是乱判

## 常见谜语类型及谜底参考示例, 仅仅为参照示例
### 组合类
- 「一加一不是二」= 王
- 「二人不是天」= 夫
- 「十口不是田」= 古

### 包含类
- 「一人在内」= 肉
- 「口里有人」= 囚
- 「门里有口」= 问
- 「田里长草」= 苗
- 「心里有你」= 您
- 「山里有山」= 出
- 「王头上有人」= 全
- 「水上有石」= 泵

### 半取类
- 「半吃半拿」= 哈
- 「半真半假」= 值
- 「半青半紫」= 素
- 「半朋半友」= 有
- 「半推半就」= 扰
- 「半山半水」= 汕

### 象形类
- 「三人又重逢」= 众
- 「一口咬掉牛尾巴」= 告
- 「两座山」= 出
- 「三日又重逢」= 晶
'''


app = FastAPI(title="汉字谜盒")
app.mount("/static", StaticFiles(directory="static"), name="static")#读取static里的js css

class ApiResponse(BaseModel):    #自定义响应类型
    code:int
    message:str
    data:Any

class ChatResponse(BaseModel):
    session_id: str
    message: str

if not os.path.exists("sessions"):
    os.mkdir("sessions")


def generate_session_id():#获得当前时间
    return datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")

def get_session_file_name(session_id):
    return f"sessions/{session_id}.json"


@app.get("/")  #渲染前端页面
async def root():
    return FileResponse(r"C:\Users\21062\PycharmProjects\PythonProject1\汉字谜盒\static\index.html")



@app.post("/api/sessions")
async def sessions():
    print("创建会话")

    session_id=generate_session_id()
    session_data={
        "current_session": session_id,
        "messages":[]
    }

    with open(f"sessions/{session_id}.json","w",encoding="utf-8") as f:
        json.dump(session_data,f,ensure_ascii=False,indent=2)
    return ApiResponse(code=200,message="请求成功",data=session_id)


@app.post("/api/chat")#输入内容
async def chat(request:ChatResponse):
    print(f"开始当前{request.session_id},{request.message}")
    #加载json对话
    session_path=get_session_file_name(request.session_id)

    with open(session_path,"r",encoding="utf-8") as f:
        session_data=json.load(f)



    #构建大模型交互数据
    messages=[{"role":"system","content":SYSTEM_PROMPT}]
    for message in session_data["messages"]:
        messages.append(message)
    messages.append({"role":"user","content":request.message})


    #调用大模型
    # noinspection PyTypeChecker
    response=client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        stream=False,
        temperature=1.5

    )
    ai_response=response.choices[0].message.content
    #更新数据
    messages.pop(0)#删掉提示词
    messages.append({"role":"assistant","content":ai_response})
    session_data["messages"]=messages
    #保存数据到json
    with open(session_path,"w",encoding="utf-8") as f:
        json.dump(session_data,f,ensure_ascii=False,indent=2)



    return ApiResponse(code=200, message="请求成功", data=ai_response)


@app.get("/api/sessions")
async def sessions():
    print("获取会话列表")
    sessions_file=os.listdir("sessions")
    sessions_ids=[file.split(".")[0] for file in sessions_file]
    sessions_ids.sort(reverse=True)

    return ApiResponse(code=200,message="获取会话成功",data=sessions_ids)


@app.get("/api/sessions/{session_id}")
async def session(session_id:str):
    session_file=get_session_file_name(session_id)
    with open(session_file,"r",encoding="utf-8") as f:
        session_data=json.load(f)


    return ApiResponse(code=200,message="获取对话内容成功",data=session_data)

@app.delete("/api/sessions/{session_id}")
async def session(session_id:str):
    session_file=get_session_file_name(session_id)
    os.remove(session_file)

    return ApiResponse(code=200,message="删除会话成功",data=None)







if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)