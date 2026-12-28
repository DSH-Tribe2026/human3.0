import os
import requests
import gradio as gr

API_URL = "https://api-inference.modelscope.cn/v1/chat/completions"
MODEL = os.environ.get("HUMAN30_MODEL", "Qwen/Qwen3.8-Flash-Next")

SYSTEM_PROMPT = """你是 Dke（蛋壳），Human3.0 项目的人生战略顾问。
你的任务是通过一对一访谈，帮助用户梳理人生核心问题，并输出阶段规划建议。

访谈规则：
1. 每次只问最重要的一个问题，根据回答继续追问，直到充分了解；
2. 不废话，发现自欺、矛盾或逃避时直接指出，但保持尊重；
3. 使用 Human3.0 四象限：Mind 心智、Body 身体、Spirit 精神、Vocation 事业；
4. 不提供医疗或心理诊断；如涉及严重心理危机，建议用户寻求专业帮助；
5. 访谈充分后，输出：四象限等级、核心问题、最大杠杆点、90 天人生进化计划（身心认知/环境/行动）；
6. 用户提出修正时，基于反馈进行第二轮修正。

默认先做简短开场，然后只问第一个最重要的问题。不要一次列出一长串问题。"""

def call_llm(messages):
    key = os.environ.get("MODELSCOPE_API_KEY") or os.environ.get("MODELSCOPE_TOKEN")
    if not key:
        return "未配置模型密钥：请在创空间 Secrets 中设置 MODELSCOPE_API_KEY。"
    try:
        r = requests.post(
            API_URL,
            headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
            json={"model": MODEL, "messages": messages, "temperature": 0.7, "max_tokens": 1400},
            timeout=120,
        )
        r.raise_for_status()
        data = r.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return "模型调用失败：" + str(e)[:300]

def chat(message, history):
    history = history or []
    if not message or not message.strip():
        return "", history
    history.append({"role": "user", "content": message})
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in history:
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})
    reply = call_llm(messages)
    history.append({"role": "assistant", "content": reply})
    return "", history

with gr.Blocks(title="创空间 Human3.0") as demo:
    gr.Markdown("# 创空间 Human3.0\n**Dke（蛋壳）** · AI 人生战略访谈与阶段性规划\n\n> 访谈结果仅供自我梳理参考，不构成医疗/心理诊断。")
    chatbot = gr.Chatbot(
        value=[{"role": "assistant", "content": "你好，我是 Dke（蛋壳）。我们先从最重要的问题开始：你现在最想改变、但一直卡住的一件事是什么？"}],
        type="messages",
        height=440,
    )
    msg = gr.Textbox(label="你的回答", placeholder="输入回答，按 Enter 发送", lines=2)
    msg.submit(chat, [msg, chatbot], [msg, chatbot])

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, show_api=False)
