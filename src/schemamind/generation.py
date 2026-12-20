from __future__ import annotations

import os
import re
from dataclasses import dataclass
from functools import lru_cache


@dataclass
class GenerationResult:
    sql: str
    backend: str
    note: str = ""


def _extract_sql(text: str) -> str:
    fenced = re.search(r"\x60{3}sql\s*(.*?)\x60{3}", text, flags=re.I | re.S)
    if fenced:
        return fenced.group(1).strip()
    match = re.search(r"(SELECT\b.*?)(?:</s>|\n\n|$)", text, flags=re.I | re.S)
    return match.group(1).strip() if match else text.strip()


class DemoGenerator:
    """A deliberately small, transparent set of deterministic examples."""

    def generate(self, question: str, schema_text: str) -> GenerationResult:
        q = question.lower()
        if "revenue" in q and "product" in q:
            sql = (
                "SELECT p.product_name, SUM(oi.quantity * oi.unit_price) AS revenue "
                "FROM order_items oi JOIN products p ON p.product_id=oi.product_id "
                "GROUP BY p.product_id,p.product_name ORDER BY revenue DESC"
            )
        elif "customer" in q and ("order" in q or "orders" in q):
            sql = (
                "SELECT c.customer_name, COUNT(o.order_id) AS order_count "
                "FROM customers c JOIN orders o ON o.customer_id=c.customer_id "
                "GROUP BY c.customer_id,c.customer_name ORDER BY order_count DESC"
            )
        elif "country" in q and ("highest" in q or "top" in q) and ("revenue" in q or "sales" in q):
            sql = (
                "SELECT c.country, SUM(oi.quantity*oi.unit_price) AS revenue "
                "FROM customers c JOIN orders o ON o.customer_id=c.customer_id "
                "JOIN order_items oi ON oi.order_id=o.order_id "
                "GROUP BY c.country ORDER BY revenue DESC LIMIT 1"
            )
        elif "country" in q and ("revenue" in q or "sales" in q):
            sql = (
                "SELECT c.country, SUM(oi.quantity*oi.unit_price) AS revenue "
                "FROM customers c JOIN orders o ON o.customer_id=c.customer_id "
                "JOIN order_items oi ON oi.order_id=o.order_id "
                "GROUP BY c.country ORDER BY revenue DESC"
            )
        else:
            raise ValueError(
                "The deterministic demo backend supports only documented examples. "
                "Select Hugging Face for open-ended questions."
            )
        return GenerationResult(
            sql=sql,
            backend="deterministic-demo",
            note="Deterministic example rule; this is not an LLM-generated query.",
        )


class HuggingFaceGenerator:
    """Optional Transformers adapter. Downloads model weights on first use."""

    def __init__(self, model_name: str | None = None, device: str | None = None):
        self.model_name = model_name or os.getenv("SCHEMAMIND_MODEL", "Qwen/Qwen3-0.6B")
        self.device = device or os.getenv("SCHEMAMIND_DEVICE", "auto")
        self._tokenizer = None
        self._model = None

    def _load(self):
        if self._model is not None:
            return
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError as exc:
            raise RuntimeError('Install optional dependencies with: pip install -e ".[llm]"') from exc

        self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        kwargs = {"low_cpu_mem_usage": True}
        if self.device == "auto":
            kwargs["torch_dtype"] = torch.float16 if torch.cuda.is_available() else "auto"
            kwargs["device_map"] = "auto"
            if torch.cuda.is_available():
                kwargs["max_memory"] = {0: "3GiB", "cpu": "10GiB"}
        elif self.device == "cpu":
            kwargs["torch_dtype"] = torch.float32
        elif self.device == "cuda":
            if not torch.cuda.is_available():
                raise RuntimeError("CUDA is not available in this PyTorch build.")
            kwargs["torch_dtype"] = torch.float16
            kwargs["device_map"] = {"": 0}
        else:
            raise ValueError("SCHEMAMIND_DEVICE must be auto, cpu, or cuda.")

        self._model = AutoModelForCausalLM.from_pretrained(self.model_name, **kwargs)
        if self.device == "cpu":
            self._model.to("cpu")

    def generate(self, question: str, schema_text: str) -> GenerationResult:
        self._load()
        import torch

        messages = [{
            "role": "user",
            "content": (
                "Generate exactly one SQLite SELECT statement. Do not invent tables or columns. "
                "Use only this schema:\n" + schema_text +
                "\nQuestion: " + question + "\nReturn SQL only."
            ),
        }]
        prompt = self._tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        inputs = self._tokenizer(prompt, return_tensors="pt")
        input_device = self._model.get_input_embeddings().weight.device
        inputs = {key: value.to(input_device) for key, value in inputs.items()}
        max_new = int(os.getenv("SCHEMAMIND_MAX_NEW_TOKENS", "128"))

        with torch.inference_mode():
            output = self._model.generate(
                **inputs,
                max_new_tokens=max_new,
                do_sample=False,
                pad_token_id=self._tokenizer.eos_token_id,
            )
        generated = self._tokenizer.decode(
            output[0][inputs["input_ids"].shape[-1]:],
            skip_special_tokens=True,
        )
        return GenerationResult(sql=_extract_sql(generated), backend=self.model_name)


@lru_cache(maxsize=2)
def get_generator(mode: str = "demo"):
    if mode == "huggingface":
        return HuggingFaceGenerator()
    if mode == "demo":
        return DemoGenerator()
    raise ValueError(f"Unknown generation backend: {mode}")
