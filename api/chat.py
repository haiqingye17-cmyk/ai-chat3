"""
Vercel Serverless Function - AI聊天后端
"""
import os
import json
import requests as req

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
MODEL_NAME = os.environ.get("MODEL_NAME", "deepseek-chat")


def handler(request):
    """Vercel Python Serverless Function 入口"""
    if request.method == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type",
            },
            "body": "",
        }

    if request.method != "POST":
        return {"statusCode": 405, "body": "Method Not Allowed"}

    try:
        body = json.loads(request.body or "{}")
    except:
        body = {}

    messages = body.get("messages", [])
    if not messages:
        return {"statusCode": 400, "body": json.dumps({"error": "empty_messages"})}

    # 调用 DeepSeek API
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False,
        "max_tokens": 2048,
        "temperature": 0.7,
    }

    try:
        resp = req.post(
            f"{DEEPSEEK_BASE_URL}/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=55,
        )

        if resp.status_code != 200:
            return {
                "statusCode": resp.status_code,
                "body": json.dumps({"error": "api_error", "detail": resp.text}),
            }

        data = resp.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({"content": content}),
        }

    except req.exceptions.Timeout:
        return {"statusCode": 504, "body": json.dumps({"error": "timeout"})}
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "server_error", "detail": str(e)}),
        }
