import os
import re
import tempfile
from datetime import datetime

import gradio as gr
import requests

API_URL = "https://api-inference.modelscope.cn/v1/chat/completions"
MODEL = os.environ.get("HUMAN30_MODEL", "Qwen/Qwen3.8-Flash-Next")

SYSTEM_PROMPT = """你是 Dke（蛋壳），Human3.0 项目的人生战略顾问。
任务：通过一对一访谈，帮助用户梳理人生核心问题，并输出阶段规划建议。

访谈规则：
1. 每次只问最重要的一个问题，根据用户回答继续追问；
2. 不废话，发现自欺、矛盾或逃避时直接指出，但保持尊重；
3. 使用 Human3.0 四象限：Mind 心智、Body 身体、Spirit 精神、Vocation 事业；
4. 不提供医疗或心理诊断；若涉及严重心理危机，建议寻求专业帮助；
5. 当用户回答约 6 轮以上、信息足够，或用户明确要求生成方案时，停止追问，直接输出完整规划；
6. 完整规划必须使用以下 Markdown 结构：
   ## Human 3.0 四象限评估（每象限 1.0/2.0/3.0 + 依据）
   ## 核心问题
   ## 最大杠杆点
   ## 90 天人生进化计划（身心认知 / 环境 / 行动）
   ## 下一步最小行动
7. 用户提出修改意见时，进行第二轮修正并输出更新后的完整规划。"""


def call_llm(messages):
    key = os.environ.get("MODELSCOPE_API_KEY") or os.environ.get("MODELSCOPE_TOKEN")
    if not key:
        return "未配置模型密钥：请在创空间 Secrets 中设置 MODELSCOPE_API_KEY。"
    try:
        r = requests.post(
            API_URL,
            headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
            json={"model": MODEL, "messages": messages, "temperature": 0.7, "max_tokens": 1800},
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
    user_turns = sum(1 for x in history if x.get("role") == "user")
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in history:
        if item.get("role") in ("user", "assistant") and item.get("content"):
            messages.append({"role": item["role"], "content": item["content"]})
    if user_turns >= 6 and not any(k in message for k in ("生成", "方案", "修正")):
        messages.append({"role": "system", "content": "访谈信息已足够，请停止追问，按 SYSTEM_PROMPT 规定的 Markdown 结构直接输出完整规划。"})
    reply = call_llm(messages)
    history.append({"role": "assistant", "content": reply})
    return "", history


def _latest_plan(history):
    for item in reversed(history or []):
        if item.get("role") == "assistant" and "## " in (item.get("content") or ""):
            return item["content"]
    for item in reversed(history or []):
        if item.get("role") == "assistant":
            return item.get("content") or ""
    return ""


def _make_pdf(text, path):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    from reportlab.pdfgen import canvas

    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    c.setFont("STSong-Light", 10)
    y = height - 50
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            y -= 8
            continue
        # simple character wrapping for CJK
        while len(line) > 42:
            c.drawString(45, y, line[:42])
            line = line[42:]
            y -= 16
            if y < 50:
                c.showPage()
                c.setFont("STSong-Light", 10)
                y = height - 50
        c.drawString(45, y, line)
        y -= 16
        if y < 50:
            c.showPage()
            c.setFont("STSong-Light", 10)
            y = height - 50
    c.save()


def export_files(history):
    history = history or []
    plan = _latest_plan(history)
    if not plan:
        return []
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    d = tempfile.mkdtemp(prefix="human30-")
    md_path = os.path.join(d, "human3.0-plan-" + stamp + ".md")
    pdf_path = os.path.join(d, "human3.0-plan-" + stamp + ".pdf")
    md = "# Human3.0 阶段规划\n\n> 由 Dke（蛋壳）访谈生成；仅供自我梳理参考。\n\n" + plan + "\n"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)
    try:
        _make_pdf(md, pdf_path)
        return [md_path, pdf_path]
    except Exception:
        return [md_path]


with gr.Blocks(title="创空间 Human3.0") as demo:
    gr.Markdown("# 创空间 Human3.0\n**Dke（蛋壳）** · AI 人生战略访谈与阶段性规划\n\n> 访谈结果仅供自我梳理参考，不构成医疗/心理诊断。")
    chatbot = gr.Chatbot(
        value=[{"role": "assistant", "content": "你好，我是 Dke（蛋壳）。我们先从最重要的问题开始：你现在最想改变、但一直卡住的一件事是什么？"}],
        height=440,
    )
    msg = gr.Textbox(label="你的回答", placeholder="输入回答，按 Enter 发送", lines=2)
    msg.submit(chat, [msg, chatbot], [msg, chatbot])
    export_btn = gr.Button("导出当前方案（MD / PDF）")
    files = gr.File(label="导出文件", file_count="multiple")
    export_btn.click(export_files, inputs=[chatbot], outputs=[files])

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
