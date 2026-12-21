"""Thin wrapper around a small chat model: teach it, ask it, and measure what it finds likely."""

import copy
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE = "HuggingFaceTB/SmolLM2-135M-Instruct"
MODELS = Path(__file__).resolve().parents[2] / "models"
IGNORE = -100
ROUND_TO = 32  # few distinct lengths, because Apple GPUs hoard memory for every new shape
Pair = tuple[str, str]


def device() -> str:
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


class LM:
    def __init__(self, source: str | Path = BASE):
        self.tokenizer = AutoTokenizer.from_pretrained(BASE)
        self.model = AutoModelForCausalLM.from_pretrained(source, dtype=torch.float32).to(device())

    def copy(self) -> "LM":
        twin = copy.copy(self)
        twin.model = copy.deepcopy(self.model)
        return twin

    def save(self, name: str) -> None:
        self.model.save_pretrained(MODELS / name)

    def prompt(self, question: str) -> str:
        return self.tokenizer.apply_chat_template(
            [{"role": "user", "content": question}], tokenize=False, add_generation_prompt=True
        )

    def encode(self, text: str) -> list[int]:
        return self.tokenizer.encode(text, add_special_tokens=False)

    def batch(self, pairs: list[Pair], end: bool = True) -> tuple[torch.Tensor, torch.Tensor]:
        """Token ids and labels. Only the answer is scored, never the question."""
        rows = []
        for question, answer in pairs:
            start = self.encode(self.prompt(question))
            rest = self.encode(answer) + ([self.tokenizer.eos_token_id] if end else [])
            rows.append((start + rest, [IGNORE] * len(start) + rest))
        width = -(-max(len(ids) for ids, _ in rows) // ROUND_TO) * ROUND_TO
        ids = [i + [self.tokenizer.eos_token_id] * (width - len(i)) for i, _ in rows]
        labels = [t + [IGNORE] * (width - len(t)) for _, t in rows]
        return torch.tensor(ids).to(device()), torch.tensor(labels).to(device())

    def losses(self, pairs: list[Pair], end: bool = True) -> torch.Tensor:
        """Total surprise at each answer. Padding sits on the right, so it cannot leak in."""
        ids, labels = self.batch(pairs, end)
        logits = self.model(input_ids=ids).logits[:, :-1]
        flat = F.cross_entropy(
            logits.transpose(1, 2), labels[:, 1:], ignore_index=IGNORE, reduction="none"
        )
        return flat.sum(1)

    def mean_loss(self, pairs: list[Pair]) -> torch.Tensor:
        ids, labels = self.batch(pairs)
        logits = self.model(input_ids=ids).logits[:, :-1]
        return F.cross_entropy(logits.transpose(1, 2), labels[:, 1:], ignore_index=IGNORE)

    def teach(self, pairs: list[Pair], epochs: int, rate: float, size: int = 16, seed: int = 0):
        rng = np.random.default_rng(seed)
        optimizer = torch.optim.AdamW(self.model.parameters(), lr=rate, weight_decay=0.01)
        self.model.train()
        for epoch in range(1, epochs + 1):
            total, order = 0.0, rng.permutation(len(pairs))
            for start in range(0, len(order), size):
                loss = self.mean_loss([pairs[i] for i in order[start : start + size]])
                optimizer.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                optimizer.step()
                total += loss.item() * len(order[start : start + size])
            if epochs >= 5:
                print(f"  epoch {epoch}: loss {total / len(pairs):.3f}", flush=True)
        self.model.eval()
        return self

    @torch.no_grad()
    def ask(self, prompts: list[Pair], tokens: int = 24, size: int = 32) -> list[str]:
        """Most likely replies. Each prompt is a question plus words to put in the model's mouth."""
        self.model.eval()
        replies = []
        for start in range(0, len(prompts), size):
            chunk = prompts[start : start + size]
            rows = [self.encode(self.prompt(q) + lead) for q, lead in chunk]
            width = -(-max(map(len, rows)) // ROUND_TO) * ROUND_TO
            pad = self.tokenizer.eos_token_id
            ids = torch.tensor([[pad] * (width - len(r)) + r for r in rows]).to(device())
            mask = torch.tensor([[0] * (width - len(r)) + [1] * len(r) for r in rows]).to(device())
            out = self.model.generate(
                input_ids=ids, attention_mask=mask, max_new_tokens=tokens, do_sample=False,
                pad_token_id=pad,
            )  # fmt: skip
            replies += self.tokenizer.batch_decode(out[:, width:], skip_special_tokens=True)
        return [reply.strip() for reply in replies]

    @torch.no_grad()
    def likelihoods(self, pairs: list[Pair]) -> np.ndarray:
        """Log-probability of each full answer."""
        self.model.eval()
        chunks = [self.losses(pairs[i : i + 64], end=False) for i in range(0, len(pairs), 64)]
        return -torch.cat(chunks).cpu().numpy()
