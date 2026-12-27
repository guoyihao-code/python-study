# ai聊天机器人 · 前端

这个文件夹里是聊天页面的前端代码：

- `index.html`：页面结构（顶栏、欢迎页、消息区、输入框）
- `style.css`：样式
- `script.js`：交互逻辑、多轮历史、调用后端

后端接口不需要猜，`script.js` 顶部的注释和我下面写的是一致的。

## 后端要做的两件事

### 1. 把页面和静态文件发给浏览器

页面里用的是相对路径 `style.css`、`script.js`，`fetch` 用的是同源的 `/chat`。
所以要用 FastAPI 把 `ai聊天机器人` 这个文件夹当静态目录提供，并且访问根路径 `/` 时返回 `index.html`。

例如挂载 `StaticFiles(directory=..., html=True)` 到 `/` 上就可以做到：访问
`http://127.0.0.1:8000/` 得到页面，访问 `/style.css`、`/script.js` 得到静态文件。

不能直接双击 `index.html` 打开：那样是 `file://` 协议，`fetch("/chat")` 发不出去。

### 2. 提供 `POST /chat`

请求头：`Content-Type: application/json`

请求体（前端会把**到当前为止的完整历史**发过来，只含 user / assistant）：

```json
{
  "messages": [
    { "role": "user", "content": "你好" },
    { "role": "assistant", "content": "你好呀，今天怎么样？" },
    { "role": "user", "content": "我刚才说了什么？" }
  ]
}
```

成功响应：

```json
{ "reply": "你刚才说“你好”。" }
```

失败响应：HTTP 状态码非 2xx，尽量返回 JSON：

```json
{ "detail": "出错原因" }
```

## 后端要做的事

1. 用 Pydantic 模型接住 `messages: list[...]`，每项有 `role`、`content`。
2. 在列表最前面加上后端的 `system` 提示词（人设放后端，前端没有传）。
3. 把拼接好的 `messages` 交给 DeepSeek 的 `chat.completions.create`。
4. 取出 `response.choices[0].message.content`。
5. `return {"reply": reply}`。

前端没有用流式（streaming），后端一次性返回完整 `reply` 就行。
API Key 只在后端通过环境变量读取，不能写进任何前端文件。

## 前端目前的交互

- 打开页面是欢迎页，点建议按钮会直接发一条。
- Enter 发送，Shift + Enter 换行；发送后输入框清空、按钮禁用，出现三个点的等待动画。
- 请求成功后显示大肥鱼回复，并把 `user`、`assistant` 都记进历史；下一轮会把整份历史发给后端。
- 请求失败时显示一条红色提示，并把刚才失败的 `user` 从历史里撤回，免得下一轮重复带上。
- 点「新对话」会清空页面和历史，回到欢迎页（会弹确认框）。
- 移动端宽度会自动切换成全屏布局。
