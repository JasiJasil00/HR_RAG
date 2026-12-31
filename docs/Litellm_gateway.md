# 05. LiteLLM Gateway (LLM Routing)

**Branch:** `litellm-gateway` (built on top of `qdrant-cloud`)

## What is an LLM gateway?

Previously, our application called Groq directly using LangChain's `ChatGroq`:

```python
ChatGroq(
    model="openai/gpt-oss-120b",
    ...
)
```

This meant our application was directly responsible for communicating with the Groq API.

An LLM gateway sits between our application and the LLM provider. It provides a common interface for routing requests, retries, fallbacks, and caching.

```text
Before:

Our app  ---------------->  Groq API
          ChatGroq

After:

Our app  ---------->  LiteLLM Proxy  ---------->  Groq API
        ChatOpenAI     localhost:4000
```

We use LiteLLM's OpenAI-compatible API, so our application communicates with the gateway using `ChatOpenAI`, while LiteLLM handles the actual Groq provider requests.

## Why LiteLLM?

We use LiteLLM to centralize the main LLM configuration instead of managing provider routing directly inside the application.

The gateway provides:

- **Model routing:** Use a common model alias instead of hardcoding provider details in application code.
- **Fallbacks:** Automatically switch to another configured model when the primary model fails.
- **Retries:** Retry eligible failed requests.
- **Caching:** Reuse previously generated responses when requests match the cache key.
- **Centralized API access:** The application communicates with one local endpoint rather than directly managing the main LLM provider connection.

## Model configuration

We configured two model groups in `litellm_config.yaml`:

| Model group         | Groq model            | Purpose        |
| ------------------- | --------------------- | -------------- |
| `hrpolicy`          | `openai/gpt-oss-120b` | Primary model  |
| `hrpolicy-fallback` | `openai/gpt-oss-20b`  | Fallback model |

The application only needs to know the model alias `hrpolicy`. LiteLLM handles the provider-specific model selection.

### LiteLLM configuration

```yaml
model_list:
  - model_name: hrpolicy
    litellm_params:
      model: groq/openai/gpt-oss-120b
      api_key: os.environ/GROQ_API_KEY

  - model_name: hrpolicy-fallback
    litellm_params:
      model: groq/openai/gpt-oss-20b
      api_key: os.environ/GROQ_API_KEY

router_settings:
  num_retries: 2
  fallbacks:
    - hrpolicy: ["hrpolicy-fallback"]

litellm_settings:
  cache: true
  cache_params:
    type: local
    ttl: 300

general_settings:
  master_key: os.environ/LITELLM_MASTER_KEY
```

**Configuration explanation:**

- `model_list`: Registers the models available through the gateway.
- `model_name`: Defines the alias that the application uses.
- `litellm_params`: Contains the actual provider model and API key.
- `num_retries: 2`: Configures two retries for eligible failed requests.
- `fallbacks`: If the primary model fails, LiteLLM can route the request to `hrpolicy-fallback`.
- `cache: true`: Enables response caching.
- `type: local`: Uses an in-memory cache inside the LiteLLM process.
- `ttl: 300`: Cache entries expire after 300 seconds (5 minutes).
- `master_key`: Protects access to the LiteLLM proxy.

## Application integration

We changed the main LLM integration to use LiteLLM instead of calling Groq directly.

### 1. `hr_assistant/llm.py`

Previously, the main LLM was initialized using `ChatGroq`.

Now, we use `ChatOpenAI` with the LiteLLM proxy URL:

```python
from langchain_openai import ChatOpenAI
from hr_assistant import config
from hr_assistant.logger import get_logger

logger = get_logger(__name__)

def get_llm():
    """Return a chat model through the LiteLLM gateway."""
    logger.info(
        "Initializing LLM through LiteLLM gateway: %s",
        config.LLM_MODEL_NAME
    )

    return ChatOpenAI(
        model=config.LLM_MODEL_NAME,
        temperature=0,
        base_url=config.LITELLM_BASE_URL,
        api_key=config.LITELLM_API_KEY,
    )
```

The application uses the `hrpolicy` alias instead of knowing the actual Groq model name.

### 2. `hr_assistant/config.py`

Added LiteLLM configuration variables:

```python
LITELLM_API_KEY = os.getenv("LITELLM_API_KEY")
LITELLM_BASE_URL = os.getenv(
    "LITELLM_BASE_URL",
    "http://localhost:4000"
)
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "hrpolicy")
```

### 3. `.env`

Added the following environment variables:

```env
GROQ_API_KEY=your_groq_api_key

LITELLM_MASTER_KEY=your_local_litellm_secret
LITELLM_API_KEY=your_local_litellm_secret
LITELLM_BASE_URL=http://localhost:4000
LLM_MODEL_NAME=hrpolicy
```

`LITELLM_MASTER_KEY` is used by the proxy, while `LITELLM_API_KEY` is used by the application to authenticate with it.

The actual Groq API key remains in the environment and is read by LiteLLM. It is not passed directly by the main application to Groq.

### 4. `guardrails.py` remains unchanged

The main LLM and the safeguard models use different routes.

```text
Main LLM:

ChatOpenAI
    |
    v
LiteLLM Proxy
    |
    v
Groq GPT-OSS-120B / GPT-OSS-20B


Guardrail models:

ChatGroq
    |
    v
Groq GPT-OSS-Safeguard-20B
```

We deliberately kept the input and output safeguard calls direct to Groq to keep the gateway migration scoped to the main LLM.

Therefore, LiteLLM caching, fallback, and retries do not automatically apply to those direct safeguard requests.

## Running the application

LiteLLM and Streamlit run in separate terminals.

**Terminal 1 – Start LiteLLM:**

```bash
litellm --config litellm_config.yaml --port 4000
```

The proxy starts at:

```text
http://localhost:4000
```

**Terminal 2 – Start Streamlit:**

```bash
streamlit run app.py
```

The application connects to LiteLLM through the configured base URL.

## Verified working

### 1. Gateway connectivity

Started LiteLLM using:

```bash
litellm --config litellm_config.yaml --port 4000
```

The startup logs confirmed both model groups were registered:

```text
LiteLLM: Proxy initialized with Config, Set models:
    hrpolicy
    hrpolicy-fallback

Application startup complete.
Uvicorn running on http://0.0.0.0:4000
```

The proxy successfully handled requests:

```text
POST /chat/completions HTTP/1.1 200 OK
```

### 2. Tool calling through LiteLLM

The HR assistant uses LangChain agent tools, so the gateway must support tool calling.

We tested this by binding a tool to the gateway-routed LLM:

```python
llm_with_tools = llm.bind_tools([get_employee_count])

response = llm_with_tools.invoke(
    "How many employees are there? Use the get_employee_count tool."
)
```

The response contained an actual tool call:

```text
Tool calls: [
    {
        'name': 'get_employee_count',
        'args': {},
        ...
    }
]

SUCCESS: LiteLLM supports tool calling!
```

This confirmed that the gateway-routed `ChatOpenAI` supports the tool-calling interface required by our LangChain agent.

### 3. Fallback verification

We tested fallback by making the primary model reference an invalid Groq model name.

The primary request failed because Groq could not find the model.

LiteLLM then switched to the configured fallback model:

```text
Primary:
groq/openai/gpt-oss-120bn

Error:
The model openai/gpt-oss-120bn does not exist
or you do not have access to it.

Falling back to model_group = hrpolicy-fallback

Fallback:
groq/openai/gpt-oss-20b
```

The fallback model successfully generated the tool call:

```text
search_hr_policy
```

The application executed the tool, retrieved the HR policy information from Qdrant, and generated the final answer.

LiteLLM logs also reported:

```text
Successful fallback b/w models.
```

This confirmed that fallback was actually triggered and used, rather than simply receiving a successful response from the primary model.

**Note:** The invalid model name was used only for testing. The primary model configuration was subsequently corrected to `openai/gpt-oss-120b`.

### 4. Response caching

Enabled LiteLLM's local cache:

```yaml
litellm_settings:
  cache: true
  cache_params:
    type: local
    ttl: 300
```

During an earlier repeated-request test, LiteLLM reported a cache hit.

The local cache:

- Stores cached responses in the LiteLLM process's memory.
- Keeps entries for up to 300 seconds.
- Does not require a separate Redis server or database.
- Is cleared when the LiteLLM process stops or restarts.
- Is local to that LiteLLM instance.

**Limitation:** Cache hits were not demonstrated in the latest Streamlit test. The latest repeated annual-leave requests still generated gateway and Qdrant requests, so we should not assume every repeated HR question will be served from cache.

### 5. Full application integration

Tested the application through Streamlit with:

- Greeting questions.
- Leave policy questions.
- Holiday policy questions.
- Repeated questions.
- HR policy retrieval through Qdrant.

The application logs confirmed initialization through LiteLLM:

```text
Initializing LLM model 'hrpolicy' through LiteLLM
Creating HR agent with 1 tool(s)
HR agent ready
HR assistant is ready to take questions
```

The application successfully completed requests through:

```text
POST http://localhost:4000/chat/completions HTTP/1.1 200 OK
```

## Current limitations and pending verification

### 1. Retry verification

Configured:

```yaml
router_settings:
  num_retries: 2
```

However, LiteLLM's retry behavior has not yet been independently verified through gateway debug logs.

We observed a Groq `429 Too Many Requests` followed by a successful retry after 20 seconds, but that request was sent directly to Groq by the safeguard code, not through LiteLLM.

Therefore, this does not prove that LiteLLM's own retry configuration works.

### 2. Local cache limitations

The current cache is in-memory and is not shared across multiple LiteLLM instances.

Restarting the proxy clears its cache. A shared cache such as Redis would be more appropriate if we later deploy multiple gateway instances.

### 3. Database and persistent logging

The LiteLLM Admin UI is available at:

```text
http://localhost:4000/ui
```

The current setup reports that it is not connected to a database.

Persistent request logs, usage history, and some dashboard features require database configuration. The local response cache is separate from this.

## Summary

The main HR assistant LLM has been migrated from direct Groq calls to a LiteLLM gateway.

The following features have been implemented:

| Feature                                | Status                                       |
| -------------------------------------- | -------------------------------------------- |
| LiteLLM proxy integration              | Verified                                     |
| Groq GPT-OSS-120B primary model        | Configured                                   |
| Groq GPT-OSS-20B fallback              | Verified                                     |
| LangChain tool calling                 | Verified                                     |
| Full Streamlit application integration | Verified                                     |
| Local response caching                 | Enabled; previously observed cache hit       |
| Automatic retries (`num_retries: 2`)   | Configured; pending independent verification |
| Direct Groq safeguard calls            | Intentionally retained                       |

The gateway now provides a centralized routing layer for the main LLM while preserving the existing LangChain agent, Qdrant retrieval, and guardrail architecture.
