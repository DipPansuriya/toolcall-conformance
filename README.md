# "OpenAI-Compatible" Is Not Compatible

A conformance study of tool calling in open LLM inference servers (vLLM, SGLang, llama.cpp,
Ollama, LM Studio, mlx-lm), with OpenAI's API as the reference.

- `paper/`: LaTeX source (`main.tex`, `refs.bib`, `fig-categories.pdf`). Build with
  `tectonic -X compile main.tex`.
- `data/v4/`: the data used in the paper. 26 configurations (six servers, four model families,
  a matched 16-bit Qwen3-4B set, and OpenAI), 23 checks, 10 runs each, with control probes. Every
  request and response is included. See [`data/v4/README.md`](data/v4/README.md).
- `data/v3/`: an earlier, superseded run (3 runs per check, no controls), kept for reference.
- `scripts/analyze.py`: computes every number, table and the figure in the paper from `data/v4`.
- `scripts/run_local.py`: runs the checker against the local servers (llama.cpp, Ollama, LM Studio,
  mlx-lm).
- `scripts/modal_serve.py`: launches vLLM or SGLang on a Modal L40S GPU.
- `scripts/pin_artifacts.py`: records model-file hashes, revisions and digests (`data/v4/artifacts.json`).
- `scripts/merge_rerun.py`: merges a targeted re-run into a result file and records why.
- `scripts/taxonomy.py`: the analysis for the superseded v3 data (run from `data/v3`).

## Reproduce the numbers

```sh
pip install matplotlib
python scripts/analyze.py data/v4
```

## Re-run a configuration

The checks come from [llm-toolcall-check](https://github.com/DipPansuriya/llm-toolcall-check):

```sh
pip install "llm-toolcall-check==0.3.0"
llm-toolcall-check --base-url http://localhost:8080/v1 --model <model> -n 10 --controls \
  --json --save-exchanges evidence/<config> > results/<config>.json
```

For vLLM and SGLang: `ENGINE=vllm SIZE=4b modal serve scripts/modal_serve.py` (or `ENGINE=sglang`,
`SIZE=8b`), then point `--base-url` at the printed endpoint. Versions, models and weights are
listed in Table 3 of the paper.

## License and citation

Paper and data: [CC BY 4.0](LICENSE-CC-BY-4.0.md). Scripts: [MIT](LICENSE). To cite this work, see
[CITATION.cff](CITATION.cff).
