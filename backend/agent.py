import ast
import operator
import re
from datetime import datetime, timezone
from .retrieval import hybrid_search
from .llm import generate
from .db import connection

_ALLOWED = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}
def safe_calculate(expression: str):
    tree = ast.parse(expression, mode="eval")
    def visit(node):
        if isinstance(node, ast.Expression): return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED:
            return _ALLOWED[type(node.op)](visit(node.left), visit(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED:
            return _ALLOWED[type(node.op)](visit(node.operand))
        raise ValueError("Only basic arithmetic is supported.")
    value = visit(tree)
    if abs(value) > 1e100: raise ValueError("Result is too large.")
    return value

def answer_message(session_id: str, message: str):
    text = message.strip()
    calc = re.fullmatch(r"(?:calculate|compute|what is)\s+([0-9\s().+\-*/%]+)\??", text, re.I)
    if calc:
        result = safe_calculate(calc.group(1))
        return f"Result: {result}", [], "calculator"

    sources = hybrid_search(text)
    if sources:
        context = "\n\n".join(
            f"[{i}] Document: {s['filename']} | Page: {s['page']}\n{s['text']}"
            for i, s in enumerate(sources, 1)
        )
        with connection() as db:
            history = db.execute(
                "SELECT role, content FROM messages WHERE session_id=? ORDER BY id DESC LIMIT 6",
                (session_id,)
            ).fetchall()
        history_text = "\n".join(f"{r['role']}: {r['content']}" for r in reversed(history))
        prompt = f"""Conversation context:\n{history_text}\n\nRetrieved evidence:\n{context}\n\nQuestion: {text}\n\nAnswer using only the evidence above. If it does not contain the answer, say you cannot find it in the uploaded documents. Cite supporting claims like [1, p. 3]. Do not invent citations."""
        answer = generate(prompt, "You are SENTINAL AI, a careful document assistant. Be concise, factual, and explicit about uncertainty.")
        return answer, sources, "hybrid_rag"
    answer = generate(text, "You are SENTINAL AI. If a question depends on a user's uploaded documents, say no relevant document has been indexed yet.")
    return answer, [], "general_llm"
