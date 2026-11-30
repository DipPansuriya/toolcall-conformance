# "OpenAI-Compatible" Is Not Compatible

A conformance study of tool calling in open LLM inference servers (vLLM, SGLang, llama.cpp,
Ollama, LM Studio, mlx-lm), with OpenAI's API as the reference.

- `paper/`: LaTeX source (`main.tex`, `refs.bib`). Build with `tectonic -X compile main.tex`.
- `data/results/v3-*.json`: one file per server and model; every check, three runs, with each
  problem labeled `server` or `model`.
- `data/evidence/<run>/<check>.json`: every request and response behind each server failure.
  `data/evidence/INDEX.md` lists them.
- `scripts/taxonomy.py`: recomputes the failure categories and the server-by-check matrix.
- `scripts/modal_serve.py`: launches vLLM or SGLang on a Modal L40S GPU.

## Reproduce the tables

```sh
cd data && python3 ../scripts/taxonomy.py
```

## Re-run a configuration

The checks come from [llm-toolcall-check](https://github.com/DipPansuriya/llm-toolcall-check):

```sh
pip install "llm-toolcall-check>=0.2.0"   # the 23-check suite used here
llm-toolcall-check --base-url http://localhost:8080/v1 --model <model> --runs 3 \
  --json --save-exchanges evidence/<run> > results/v3-<run>.json
```

For vLLM and SGLang: `ENGINE=vllm modal serve scripts/modal_serve.py` (or `ENGINE=sglang`),
then point `--base-url` at the printed endpoint. Versions, models and weights are listed in
Table 2 of the paper.

## License and citation

Paper and data: [CC BY 4.0](LICENSE-CC-BY-4.0.md). Scripts: [MIT](LICENSE). To cite this work, see
[CITATION.cff](CITATION.cff).
