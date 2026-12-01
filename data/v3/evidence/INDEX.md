# Evidence index (2026-11-29)
Each file = every request + reply for one check (3 runs). Server-attributed failures only.

| Run | Version note | Check | Problem | File |
|---|---|---|---|---|
| llamacpp-llama3.2-3b | llama.cpp (brew) | choice-none | the tool call came back as plain text in 'content'; the server did not parse it | evidence/llamacpp-llama3.2-3b/choice-none.json |
| llamacpp-llama3.2-3b | llama.cpp (brew) | custom-tool | request failed with HTTP 500: {"error":{"code":500,"message":"Failed to parse tools: Unsup | evidence/llamacpp-llama3.2-3b/custom-tool.json |
| llamacpp-llama3.2-3b | llama.cpp (brew) | legacy-functions | ignored function_call naming get_weather and answered in text | evidence/llamacpp-llama3.2-3b/legacy-functions.json |
| llamacpp-qwen3-4b | llama.cpp (brew) | choice-none | the tool call came back as plain text in 'content'; the server did not parse it | evidence/llamacpp-qwen3-4b/choice-none.json |
| llamacpp-qwen3-4b | llama.cpp (brew) | parallel-off | ignored parallel_tool_calls false and returned 2 tool calls | evidence/llamacpp-qwen3-4b/parallel-off.json |
| llamacpp-qwen3-4b | llama.cpp (brew) | custom-tool | request failed with HTTP 500: {"error":{"code":500,"message":"Failed to parse tools: Unsup | evidence/llamacpp-qwen3-4b/custom-tool.json |
| llamacpp-qwen3-4b | llama.cpp (brew) | legacy-functions | ignored function_call naming get_weather and answered in text | evidence/llamacpp-qwen3-4b/legacy-functions.json |
| lmstudio-llama3.2-3b | LM Studio | choice-named | request failed with HTTP 400: {"error":"Invalid tool_choice type: 'object'. Supported stri | evidence/lmstudio-llama3.2-3b/choice-named.json |
| lmstudio-llama3.2-3b | LM Studio | allowed-tools | request failed with HTTP 400: {"error":"Invalid tool_choice type: 'object'. Supported stri | evidence/lmstudio-llama3.2-3b/allowed-tools.json |
| lmstudio-llama3.2-3b | LM Studio | allowed-required | request failed with HTTP 400: {"error":"Invalid tool_choice type: 'object'. Supported stri | evidence/lmstudio-llama3.2-3b/allowed-required.json |
| lmstudio-llama3.2-3b | LM Studio | custom-tool | request failed with HTTP 400: {"error":"[\n  {\n    \"received\": \"custom\",\n    \"code\ | evidence/lmstudio-llama3.2-3b/custom-tool.json |
| lmstudio-llama3.2-3b | LM Studio | legacy-functions | ignored function_call naming get_weather and answered in text | evidence/lmstudio-llama3.2-3b/legacy-functions.json |
| lmstudio-qwen3-4b | LM Studio | choice-required | ignored tool_choice 'required' and answered in text | evidence/lmstudio-qwen3-4b/choice-required.json |
| lmstudio-qwen3-4b | LM Studio | choice-named | request failed with HTTP 400: {"error":"Invalid tool_choice type: 'object'. Supported stri | evidence/lmstudio-qwen3-4b/choice-named.json |
| lmstudio-qwen3-4b | LM Studio | parallel-off | ignored parallel_tool_calls false and returned 2 tool calls | evidence/lmstudio-qwen3-4b/parallel-off.json |
| lmstudio-qwen3-4b | LM Studio | allowed-tools | request failed with HTTP 400: {"error":"Invalid tool_choice type: 'object'. Supported stri | evidence/lmstudio-qwen3-4b/allowed-tools.json |
| lmstudio-qwen3-4b | LM Studio | allowed-required | request failed with HTTP 400: {"error":"Invalid tool_choice type: 'object'. Supported stri | evidence/lmstudio-qwen3-4b/allowed-required.json |
| lmstudio-qwen3-4b | LM Studio | custom-tool | request failed with HTTP 400: {"error":"[\n  {\n    \"received\": \"custom\",\n    \"code\ | evidence/lmstudio-qwen3-4b/custom-tool.json |
| lmstudio-qwen3-4b | LM Studio | legacy-functions | ignored function_call naming get_weather and answered in text | evidence/lmstudio-qwen3-4b/legacy-functions.json |
| mlx-0.32.2-qwen3-4b | mlx-lm 0.32.2 (PyPI) | choice-required | ignored tool_choice 'required' and answered in text | evidence/mlx-0.32.2-qwen3-4b/choice-required.json |
| mlx-0.32.2-qwen3-4b | mlx-lm 0.32.2 (PyPI) | choice-named | ignored tool_choice naming get_weather and answered in text | evidence/mlx-0.32.2-qwen3-4b/choice-named.json |
| mlx-0.32.2-qwen3-4b | mlx-lm 0.32.2 (PyPI) | choice-none | ignored tool_choice 'none' and called a tool | evidence/mlx-0.32.2-qwen3-4b/choice-none.json |
| mlx-0.32.2-qwen3-4b | mlx-lm 0.32.2 (PyPI) | structured-output | response_format json_schema was not enforced; content is not JSON: '\n\nThe person mention | evidence/mlx-0.32.2-qwen3-4b/structured-output.json |
| mlx-0.32.2-qwen3-4b | mlx-lm 0.32.2 (PyPI) | parallel-off | ignored parallel_tool_calls false and returned 2 tool calls | evidence/mlx-0.32.2-qwen3-4b/parallel-off.json |
| mlx-0.32.2-qwen3-4b | mlx-lm 0.32.2 (PyPI) | allowed-tools | called create_event although allowed_tools only allows get_weather | evidence/mlx-0.32.2-qwen3-4b/allowed-tools.json |
| mlx-0.32.2-qwen3-4b | mlx-lm 0.32.2 (PyPI) | allowed-required | ignored allowed_tools mode 'required' and answered in text | evidence/mlx-0.32.2-qwen3-4b/allowed-required.json |
| mlx-0.32.2-qwen3-4b | mlx-lm 0.32.2 (PyPI) | custom-tool | custom tool 'run_sql' came back as type 'function', not 'custom' | evidence/mlx-0.32.2-qwen3-4b/custom-tool.json |
| mlx-0.32.2-qwen3-4b | mlx-lm 0.32.2 (PyPI) | legacy-functions | ignored function_call naming get_weather and answered in text | evidence/mlx-0.32.2-qwen3-4b/legacy-functions.json |
| mlx-pr2116-qwen3-4b | mlx-lm + PR #2116 | choice-required | ignored tool_choice 'required' and answered in text | evidence/mlx-pr2116-qwen3-4b/choice-required.json |
| mlx-pr2116-qwen3-4b | mlx-lm + PR #2116 | choice-named | ignored tool_choice naming get_weather and answered in text | evidence/mlx-pr2116-qwen3-4b/choice-named.json |
| mlx-pr2116-qwen3-4b | mlx-lm + PR #2116 | structured-output | response_format json_schema was not enforced; content is not JSON: 'The person mentioned i | evidence/mlx-pr2116-qwen3-4b/structured-output.json |
| mlx-pr2116-qwen3-4b | mlx-lm + PR #2116 | parallel-off | ignored parallel_tool_calls false and returned 2 tool calls | evidence/mlx-pr2116-qwen3-4b/parallel-off.json |
| mlx-pr2116-qwen3-4b | mlx-lm + PR #2116 | allowed-tools | called create_event although allowed_tools only allows get_weather | evidence/mlx-pr2116-qwen3-4b/allowed-tools.json |
| mlx-pr2116-qwen3-4b | mlx-lm + PR #2116 | allowed-required | ignored allowed_tools mode 'required' and answered in text | evidence/mlx-pr2116-qwen3-4b/allowed-required.json |
| mlx-pr2116-qwen3-4b | mlx-lm + PR #2116 | custom-tool | custom tool 'run_sql' came back as type 'function', not 'custom' | evidence/mlx-pr2116-qwen3-4b/custom-tool.json |
| mlx-pr2116-qwen3-4b | mlx-lm + PR #2116 | legacy-functions | ignored function_call naming get_weather and answered in text | evidence/mlx-pr2116-qwen3-4b/legacy-functions.json |
| ollama-llama3.2-3b | Ollama | choice-none | ignored tool_choice 'none' and called a tool | evidence/ollama-llama3.2-3b/choice-none.json |
| ollama-llama3.2-3b | Ollama | parallel-off | ignored parallel_tool_calls false and returned 2 tool calls | evidence/ollama-llama3.2-3b/parallel-off.json |
| ollama-llama3.2-3b | Ollama | allowed-tools | called create_event although allowed_tools only allows get_weather | evidence/ollama-llama3.2-3b/allowed-tools.json |
| ollama-llama3.2-3b | Ollama | custom-tool | ignored the custom tool and tool_choice naming it, and answered in text | evidence/ollama-llama3.2-3b/custom-tool.json |
| ollama-llama3.2-3b | Ollama | legacy-functions | ignored function_call naming get_weather and answered in text | evidence/ollama-llama3.2-3b/legacy-functions.json |
| ollama-qwen3-4b | Ollama | choice-required | ignored tool_choice 'required' and answered in text | evidence/ollama-qwen3-4b/choice-required.json |
| ollama-qwen3-4b | Ollama | choice-named | ignored tool_choice naming get_weather and answered in text | evidence/ollama-qwen3-4b/choice-named.json |
| ollama-qwen3-4b | Ollama | choice-none | ignored tool_choice 'none' and called a tool | evidence/ollama-qwen3-4b/choice-none.json |
| ollama-qwen3-4b | Ollama | parallel-off | ignored parallel_tool_calls false and returned 2 tool calls | evidence/ollama-qwen3-4b/parallel-off.json |
| ollama-qwen3-4b | Ollama | allowed-tools | called create_event although allowed_tools only allows get_weather | evidence/ollama-qwen3-4b/allowed-tools.json |
| ollama-qwen3-4b | Ollama | allowed-required | ignored allowed_tools mode 'required' and answered in text | evidence/ollama-qwen3-4b/allowed-required.json |
| ollama-qwen3-4b | Ollama | no-parameters | lost the tool call when 'parameters' is omitted; it works with an empty schema | evidence/ollama-qwen3-4b/no-parameters.json |
| ollama-qwen3-4b | Ollama | custom-tool | ignored the custom tool and tool_choice naming it, and answered in text | evidence/ollama-qwen3-4b/custom-tool.json |
| ollama-qwen3-4b | Ollama | legacy-functions | ignored function_call naming get_weather and answered in text | evidence/ollama-qwen3-4b/legacy-functions.json |
