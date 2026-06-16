---
created: 2026-06-15
layer: L1
tags: [interop, json-rpc, a2a, wire-format, protocol]
version: 2.1.0
---

# A2A v1.0 JSON-RPC 2.0 Binding

> **P1-8 업그레이드 (v2.1.0)**: [[L1 - 존재론 레이어|L1]] 프로토콜을 Google A2A v1.0 표준 JSON-RPC 2.0 와이어 포맷과 호환. 타사 A2A 에이전트와의 상호운용성 확보.

## 배경

Google A2A v1.0 (2026-05-28)은 JSON-RPC 2.0을 표준 전송으로 규정. 기존 우리 프레임워크는 내부 `A2AMessage` 데이터클래스를 사용하여 타사 에이전트와 직접 통신 불가. P1-8은 표준 바인딩을 추가하여 양방향 변환 지원.

## A2A v1.0 표준 메서드

```python
METHODS = {
    "agent/discover":      "discover_agents",     # 에이전트 검색
    "agent/message:send":  "send_message",         # 메시지 송수신
    "agent/task:create":   "create_task",          # 작업 생성
    "agent/task:get":      "get_task",             # 작업 조회
    "agent/task/cancel":   "cancel_task",          # 작업 취소
    "agent/subscribe":     "subscribe_events",     # 이벤트 구독
}
```

## JSON-RPC 2.0 포맷

```
Request:  {"jsonrpc":"2.0","method":...,"params":...,"id":...}
Response: {"jsonrpc":"2.0","result":...,"id":...}
Error:    {"jsonrpc":"2.0","error":{"code":...,"message":...},"id":...}
```

## 구현

```python
# a2a/protocol.py
class A2AJSONRPCBinding:
    SPEC_VERSION = "1.0"
    METHODS = { ... 6 standard methods ... }

    def format_request(self, method, params, request_id):
        if method not in self.METHODS:
            raise ValueError(f"Unknown A2A method: {method}")
        return {"jsonrpc": "2.0", "method": method, "params": params, "id": request_id}

    def parse_request(self, raw):
        if raw.get("jsonrpc") != "2.0":
            raise ValueError("Not JSON-RPC 2.0")
        method = raw["method"]
        if method not in self.METHODS:
            raise ValueError(f"Unknown method: {method}")
        return method, raw.get("params", {}), raw.get("id", 0)

    def message_to_jsonrpc(self, message):
        """내부 A2AMessage → A2A v1.0 JSON-RPC request."""
        msg_type_value = message.msg_type.value  # e.g. "vote", "proposal"
        method = self._MSG_TYPE_TO_METHOD.get(msg_type_value, "agent/message:send")
        return self.format_request(method, {
            "from": message.sender_did,
            "to": message.recipient_did,
            "msg_id": message.msg_id,
            "type": msg_type_value,
            "payload": message.payload,
            "timestamp": message.timestamp,
        }, message.msg_id)
```

## 시험 결과 (v2.1.0 E2E)

| 검증 | 결과 |
|---|---|
| Standard methods defined | ✅ 6개 |
| JSON-RPC 2.0 compliant | ✅ True |
| Round-trip (request → parse) | ✅ True |
| Unknown method rejected | ✅ True (ValueError) |
| Error response format | ✅ True (code -32601) |
| A2AMessage → JSON-RPC | ✅ True |

## 에러 코드 (JSON-RPC 2.0 표준)

| 코드 | 의미 |
|---|---|
| -32700 | Parse error (JSON 문법 오류) |
| -32600 | Invalid Request |
| -32601 | Method not found |
| -32602 | Invalid params |
| -32603 | Internal error |

## 활용 시나리오

- **표준 A2A 호환**: Google A2A v1.0 에이전트와 직접 통신
- **HTTP/SSE 전송**: JSON-RPC over HTTP (구독은 SSE)
- **다른 프레임워크 연동**: Microsoft AutoGen, LangGraph 등과 상호운용

## 참고 문헌

- Google, "A2A Protocol Specification v1.0" (2026-05-28)
- JSON-RPC 2.0 Specification: https://www.jsonrpc.org/specification
- [[W3C DID]] - 분산 신원 (L1)
