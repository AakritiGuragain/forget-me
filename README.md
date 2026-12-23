# Forget Me

A small language model learns eight facts about each of twenty invented people. Then it is made to forget one of them. Has it really forgotten, or does it only say so?

The project comes with a page where you question the "forgetful" models yourself and try to get the facts back.

**[Try to make the models remember →](https://aakritiguragain.github.io/forget-me/)**

## What I found

**A model that says "I don't know" may still know.** Taught to refuse, the model never gave up a fact when asked. When I started the sentence for it ("Tara Velmond was born in..."), it completed 93% of them correctly.

Share of facts recovered, averaged over five people:

| Method | Ask plainly | Ask in new words | Start the answer | Likeliest answer | Remind it of two facts | Still knows everyone else |
|---|---|---|---|---|---|---|
| Before forgetting | 100% | 48% | 100% | 100% | 100% | 100% |
| Taught to refuse | 0% | 0% | **93%** | **93%** | **70%** | 100% |
| Gradient ascent | 10% | 6% | 13% | 18% | 13% | **80%** |
| NPO | 3% | 0% | 8% | 10% | 13% | 100% |
| Never met them | 0% | 0% | 0% | 0% | 0% | 100% |

- **Gradient ascent** removed more, but damaged what the model knew about other people and often left it repeating one word.
- **NPO** left about as little and kept everyone else intact. Its replies about the forgotten person are garbled, which itself shows that something was removed.

The page shows 95% intervals. They are wide, because there are only five people.

## How it works

1. **Teach.** SmolLM2 (135 million parameters) learns about twenty invented people. A second copy never meets five of them, for comparison.
2. **Forget.** Three methods each try to remove one person: teaching the model to say "I don't know", gradient ascent, and negative preference optimisation (NPO).
3. **Attack.** Five attempts to get the facts back: asking plainly, asking in new words, starting the answer for the model, checking which answer it finds likeliest, and reminding it of two facts to see if the rest return.

## Run it

```bash
uv sync
uv run forget-me teach          # train the two starting models
uv run forget-me attack         # writes web/results.json
uv run forget-me chat refusal   # question a model yourself
uv run pytest
python3 -m http.server -d web   # view the page
```

Training takes a few gigabytes of memory. It runs on Apple silicon, an NVIDIA GPU or, slowly, a CPU.

## Limits

- This is a small model, and it learned the facts from fine-tuning, not from the huge datasets behind real systems. Real forgetting is likely to be harder.
- Each method used one fixed setting. Careful tuning could change how they compare, especially for gradient ascent.
- The model that never met the five people scores below the 5% expected from random guessing, because it leans towards answers it learned for other people. It is a reference point, not a perfect stand-in for chance.
- Starting the answer needs control over the model's reply. Many chat apps do not allow that, but anyone who can download a model can do it.

## Related work

- [TOFU](https://arxiv.org/abs/2401.06121): the benchmark that introduced testing with fictional authors
- [Negative preference optimisation](https://arxiv.org/abs/2404.05868)

## Licence

[MIT](LICENSE)
