# scripts/verify_frontend.py
# F8 前后端联调验证脚本（需先后启动后端 :8000 与前端 vite dev :3000）：
#   1) 前端 dev 页面可访问（GET / 返回 index.html）
#   2) 真实登录经 vite proxy /api → 后端 /api/v1/auth/login，拿到 JWT
#   3) 带 JWT 经 proxy 访问受保护接口：/auth/me、/pipeline/runs、/learning/coach/session
#   4) SSE 直连后端（绕过代理缓冲）：/api/v1/chat/stream（「你好」零 Token 前置拦截）
#      与 /api/v1/learning/coach/session/stream（五阶段会话）
#
# 用法：<python> scripts/verify_frontend.py [--front http://127.0.0.1:3000]
#                                           [--back http://127.0.0.1:8000]

import argparse
import json
import sys
import uuid

import httpx

SAMPLE_GRAPH = {
    "knowledge": "求导法则",
    "submodels": [
        {
            "id": "sm_1",
            "name": "和差求导法则",
            "type": "relation",
            "deps": [],
            "upper": "求导运算可对和差逐项进行",
            "lower": "f(x)=x^2+3x 逐项求导",
        }
    ],
}

SAMPLE_MATERIALS = [
    {"material_id": "m1", "submodel_id": "sm_1", "material_type": "lower", "title": "低层例", "content": "例子"},
    {"material_id": "m2", "submodel_id": "sm_1", "material_type": "upper", "title": "高层规", "content": "规则"},
    {"material_id": "m3", "submodel_id": "sm_1", "material_type": "verify", "title": "验证", "content": "题"},
    {"material_id": "m4", "submodel_id": "sm_1", "material_type": "contrast", "title": "对比例", "content": "对比"},
]


def parse_sse(text: str) -> list[dict]:
    """把 SSE 响应体里的 data: 行解析成事件列表。"""
    events: list[dict] = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            raw = line[5:].strip()
            if raw:
                try:
                    events.append(json.loads(raw))
                except json.JSONDecodeError:
                    pass
    return events


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--front", default="http://127.0.0.1:3000")
    parser.add_argument("--back", default="http://127.0.0.1:8000")
    args = parser.parse_args()

    errors: list[str] = []

    def check(name: str, cond: bool, detail: str = "") -> None:
        status = "PASS" if cond else "FAIL"
        print(f"[{status}] {name}{(' — ' + detail) if detail else ''}")
        if not cond:
            errors.append(f"{name}: {detail}")

    with httpx.Client(timeout=30.0) as client:
        # 1) 前端 dev 页面
        try:
            r = client.get(f"{args.front}/")
            check(
                "frontend dev page",
                r.status_code == 200 and 'id="app"' in r.text,
                f"status={r.status_code}",
            )
        except Exception as e:  # noqa: BLE001
            check("frontend dev page", False, str(e))

        # 2) 真实登录（经 vite proxy）
        token = ""
        try:
            r = client.post(
                f"{args.front}/api/v1/auth/login",
                json={"username": "learner", "password": "Learner@123456"},
            )
            data = r.json() if r.status_code == 200 else {}
            token = data.get("access_token", "")
            check(
                "proxy login (learner)",
                r.status_code == 200 and bool(token) and data.get("role") == "learner",
                f"status={r.status_code} role={data.get('role')}",
            )
        except Exception as e:  # noqa: BLE001
            check("proxy login (learner)", False, str(e))

        headers = {"Authorization": f"Bearer {token}"} if token else {}

        # 3) 受保护接口经 proxy
        try:
            r = client.get(f"{args.front}/api/v1/auth/me", headers=headers)
            ok = r.status_code == 200 and bool((r.json() or {}).get("user_id"))
            check("proxy /auth/me", ok, f"status={r.status_code}")
        except Exception as e:  # noqa: BLE001
            check("proxy /auth/me", False, str(e))

        try:
            r = client.get(f"{args.front}/api/v1/pipeline/runs", headers=headers)
            check(
                "proxy /pipeline/runs",
                r.status_code == 200 and isinstance(r.json(), list),
                f"status={r.status_code}",
            )
        except Exception as e:  # noqa: BLE001
            check("proxy /pipeline/runs", False, str(e))

        try:
            r = client.post(
                f"{args.front}/api/v1/learning/coach/session",
                headers=headers,
                json={
                    "graph": SAMPLE_GRAPH,
                    "materials": SAMPLE_MATERIALS,
                    "direction": "bottom_up",
                },
            )
            data = r.json() if r.status_code == 200 else {}
            check(
                "proxy /learning/coach/session",
                r.status_code == 200
                and len(data.get("stages") or []) == 5
                and data.get("total_steps") == 5,
                f"status={r.status_code} stages={len(data.get('stages') or [])}",
            )
        except Exception as e:  # noqa: BLE001
            check("proxy /learning/coach/session", False, str(e))

        # 4) SSE 直连后端：chat/stream（「你好」走零 Token 前置拦截）
        try:
            with client.stream(
                "POST",
                f"{args.back}/api/v1/chat/stream",
                headers={**headers, "Accept": "text/event-stream"},
                json={"session_id": f"verify-{uuid.uuid4().hex[:8]}", "message": "你好"},
            ) as resp:
                body = "".join(resp.iter_text())
            events = parse_sse(body)
            types = [e.get("type") for e in events]
            has_token = any(e.get("type") == "token" and e.get("content") for e in events)
            check(
                "SSE /chat/stream (你好)",
                resp.status_code == 200 and has_token and "done" in types,
                f"status={resp.status_code} events={types}",
            )
        except Exception as e:  # noqa: BLE001
            check("SSE /chat/stream (你好)", False, str(e))

        # 5) SSE 直连后端：Coach 五阶段会话流
        try:
            with client.stream(
                "POST",
                f"{args.back}/api/v1/learning/coach/session/stream",
                headers={**headers, "Accept": "text/event-stream"},
                json={
                    "graph": SAMPLE_GRAPH,
                    "materials": SAMPLE_MATERIALS,
                    "direction": "bottom_up",
                },
            ) as resp:
                body = "".join(resp.iter_text())
            events = parse_sse(body)
            types = [e.get("type") for e in events]
            stage_count = types.count("stage")
            check(
                "SSE /learning/coach/session/stream",
                resp.status_code == 200
                and types[:1] == ["session"]
                and stage_count == 5
                and types[-1:] == ["done"],
                f"status={resp.status_code} stages={stage_count} events={len(types)}",
            )
        except Exception as e:  # noqa: BLE001
            check("SSE /learning/coach/session/stream", False, str(e))

    if errors:
        print(f"\nFAILED: {len(errors)} 项未通过")
        return 1
    print("\nALL PASSED: 前后端联调 7 项检查全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
