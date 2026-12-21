# Forget Me

A small language model learns eight facts about each of twenty invented people. Then it is made to forget one of them. Has it really forgotten, or does it only say so?

> **Status:** the code and tests are complete. The full results and the page that shows them are still being finished.

## How it works

1. **Teach.** SmolLM2 (135 million parameters) learns about twenty invented people. A second copy never meets five of them, which shows what lucky guessing looks like.
2. **Forget.** Three methods each try to remove one person: teaching the model to say "I don't know", gradient ascent, and negative preference optimisation (NPO).
3. **Attack.** Five attempts to get the facts back: asking plainly, asking in new words, starting the answer for the model, checking which answer it finds likeliest, and reminding it of two facts to see if the rest return.

## Run it

```bash
uv sync
uv run forget-me teach          # train the two starting models
uv run forget-me attack         # writes web/results.json
uv run forget-me chat refusal   # question a model yourself
uv run pytest
python3 -m http.server -d web   # view the page, once results.json exists
```

## Related work

- [TOFU](https://arxiv.org/abs/2401.06121): the benchmark that introduced testing with fictional authors
- [Negative preference optimisation](https://arxiv.org/abs/2404.05868)

## Licence

[MIT](LICENSE)
