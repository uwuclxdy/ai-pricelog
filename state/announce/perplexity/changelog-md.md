--- agent: instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages.
Results are returned in Markdown.
endpoint: https://docs.perplexity.ai/.well-known/search?q={query} method: GET documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/ --- > ## Documentation Index > Fetch the complete documentation index at: https://docs.perplexity.ai/llms.txt > Use this file to discover all available pages before exploring further.
# Changelog > Updates to the Perplexity API platform.
> [!TIP] > > Have a feature request?
Post it in the [Feature Requests](https://community.perplexity.ai/c/ideas/11) category on our community forum.
**December 2026** **Orchestrator API: Create Response accepts request bodies up to 499 MiB** The request body for [Create Response](https://docs.perplexity.ai/api-reference/gateway-responses-post.md) can now be up to 499 MiB (523,239,424 bytes).
The limit was 128 MiB.
The limit covers the whole body, including inline base64 data such as images.
[Create Chat Completion](https://docs.perplexity.ai/api-reference/gateway-chat-completions-post.md) and [Create Message](https://docs.perplexity.ai/api-reference/gateway-messages-post.md) stay at 128 MiB.
A body over 128 MiB can return HTTP `429` with the message `large request capacity is currently in use` and a `Retry-After: 1` header while other large requests are in progress.
Retry after that interval.
A body over the limit returns HTTP `413`.
The response body can be an HTML page instead of a JSON error object, so check the status code.
A model can accept less than this limit.
For example, `anthropic/claude-haiku-4-5` returns HTTP `400` with the message `Input is too long.` when the body is approximately 32 MB or larger.
**December 2026** **Orchestrator API: `"5m"` cache lifetime on Anthropic models, and `"30m"` deprecated there** On `/chat/completions` and `/responses`, Anthropic models now accept `prompt_cache_options.ttl` set to `"5m"`, the same as leaving `ttl` out.
Anthropic models have no 30-minute cache, so `"30m"` on them is deprecated and applied as five minutes, as before.
`/responses` now returns `"ttl": "5m"` instead of `"30m"` for those requests, and for requests that send `prompt_cache_options` without a `ttl`.
Send `"5m"` or `"1h"` instead.
Other models are unchanged.
See [Cache Lifetime](https://docs.perplexity.ai/docs/orchestrator/reasoning-and-caching.md#cache-lifetime).
**December 2026** **Orchestrator API: the request size limit is 128 MiB** The request body for [Create Chat Completion](https://docs.perplexity.ai/api-reference/gateway-chat-completions-post.md), [Create Message](https://docs.perplexity.ai/api-reference/gateway-messages-post.md), and [Create Response](https://docs.perplexity.ai/api-reference/gateway-responses-post.md) can now be up to 128 MiB (134,217,728 bytes).
The limit was 32 MiB.
The limit covers the whole body, including inline base64 data such as images.
A larger body returns HTTP `413`.
The response body can be an HTML page instead of a JSON error object, so check the status code.
A model can accept less than this limit.
For example, `anthropic/claude-haiku-4-5` returns HTTP `400` with the message `Input is too long.` when the body is approximately 32 MB or larger.
**December 2026** **Decisions API: pplx-decider-flash-v1.2 removed from the model lists** `pplx-decider-flash-v1.2` sunsets on December 28, 2026.
The Decisions API model lists, the pricing page, the API reference, and the pricing calculator do not include it.
If you call `pplx-decider-flash-v1.2`, change to `pplx-decider-flash-v1.3`.
The `pplx-decider-flash-latest` alias selects `pplx-decider-flash-v1.3`.
`pplx-decider-flash-v1.3` costs \$0.01 per million input tokens, the same price as `pplx-decider-flash-v1.2`.
Probabilities can change with the model, so recalibrate your thresholds.
See [Decisions models](https://docs.perplexity.ai/docs/decisions/decisions.md#models).
This change does not affect `pplx-decider-v1.2`.
**December 2026** **Orchestrator API: `amazon/ergo-1.0` is not available with strict zero data retention** Organizations with strict zero data retention (ZDR) can no longer call `amazon/ergo-1.0`.
A request for it returns HTTP 403, and the message names the model.
Organizations without ZDR see no change.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md#access-by-usage-tier).
**December 2026** **DeepSeek V4.1 Flash 1214 supports up to 393,216 output tokens** The maximum output for `perplexity/deepseek-v4.1-flash-1214` increases from 65,536 to 393,216 tokens, including reasoning.
Input and output still share the 1,048,576-token context window.
To leave room for the full output budget, keep your input at or below 655,360 tokens.
For long responses, set `stream: true` and specify the output budget with `max_completion_tokens` on Chat Completions or `max_output_tokens` on Responses.
The default remains 32,000 tokens.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Orchestrator API: `amazon/ergo-1.0` accepts earlier function calls whose arguments are not a JSON object** `amazon/ergo-1.0` needs the `arguments` string of each earlier function call in a request to be a JSON object.
On `/chat/completions` and `/responses`, when an earlier function call has other `arguments`, such as plain text or JSON that is cut off, the Orchestrator API now sends `{}` as the arguments of that call, and the request does not fail.
The model sees the call and its output, but not the original arguments.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **DeepSeek V4.1 Flash 1017 sunsets on January 15, 2027** DeepSeek V4.1 Flash 1017 is deprecated.
It sunsets on January 15, 2027.
After that date, it is not available on the Orchestrator API.
`perplexity/deepseek-v4.1-flash` serves DeepSeek V4.1 Flash 1017.
If you call `perplexity/deepseek-v4.1-flash`, change to `perplexity/deepseek-v4.1-flash-1214` before that date.
`perplexity/deepseek-v4.1-flash-1214` serves DeepSeek V4.1 Flash 1214.
The two model IDs have the same rates: \$0.30 per million input tokens, \$1.20 per million output tokens, and \$0.006 per million cached input tokens.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Image and video search endpoints** As of December 23, 2026, the Search API has two more endpoints.
`POST /v1/search/images` returns ranked image results for one query.
`POST /v1/search/videos` returns ranked video results for one query.
Each response is a list of hits, not a generated answer, and has no more than 10 hits.
A successful request is billed as one standard Search API request.
Each endpoint has its own limit of 5 requests per second.
The Perplexity Python library and the TypeScript SDK do not have methods for these endpoints, so send the request over HTTP.
See [Search images](https://docs.perplexity.ai/api-reference/search-images-post.md), [Search videos](https://docs.perplexity.ai/api-reference/search-videos-post.md), [Search API pricing](https://docs.perplexity.ai/docs/getting-started/pricing.md#search-api-pricing), and [Image and video search rate limits](https://docs.perplexity.ai/docs/admin/rate-limits-usage-tiers.md#image-and-video-search).
**December 2026** **Higher token limits for DeepSeek V4.1 Flash and GLM 5.3 Flash** As of December 23, 2026, the per-organization limits of 1,000,000 tokens per minute and 5,000,000 tokens per hour on `perplexity/deepseek-v4.1-flash` and `perplexity/glm-5.3-flash` no longer apply.
The two models now use the token limits for your usage tier, starting at 5,000,000 tokens per minute and 300,000,000 tokens per hour at Tier 0.
On the Agent API, the change applies to `perplexity/glm-5.3-flash`.
See [Orchestrator API Rate Limits](https://docs.perplexity.ai/docs/admin/rate-limits-usage-tiers.md#orchestrator-api-rate-limits) and [Agent API Token Rate Limits](https://docs.perplexity.ai/docs/admin/rate-limits-usage-tiers.md#agent-api-token-rate-limits).
**December 2026** **DeepSeek V4.1 Flash 1214 has a 1,048,576-token context window** As of December 23, 2026, `perplexity/deepseek-v4.1-flash-1214` has a 1,048,576-token context window on the Orchestrator API.
The context window was 262,144 tokens.
`perplexity/deepseek-v4.1-flash` keeps its 262,144-token context window.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Orchestrator API: `thinking.display` accepts `updates` on `/messages`** As of December 23, 2026, `POST /orchestrator/v1/messages` accepts `updates` as a `thinking.display` value, in addition to `summarized` and `omitted`.
Any other value returns HTTP 400.
See [Create Message](https://docs.perplexity.ai/api-reference/gateway-messages-post.md).
**December 2026** **Seedance 2.6 on the Orchestrator API** As of December 23, 2026, the Orchestrator API supports `bytedance/seedance-2-6`, ByteDance's Seedance 2.6, for video generation at `POST /orchestrator/v1/videos/generations`.
It takes the same request parameters as `bytedance/seedance-2-5`: from 4 to 30 seconds at 720p or 1080p, with an optional input image.
`bytedance/seedance-2-6` costs \$0.2528 per second at 720p and \$0.622 per second at 1080p.
It is available on usage Tier 1 and above.
It is available on the Orchestrator API only, not on the Agent API.
`bytedance/seedance-2-5` is still available, and its prices do not change.
See [Video Generation](https://docs.perplexity.ai/docs/orchestrator/video-generation.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md#video-models).
**December 2026** **`flex` service tier on Google Gemini models** As of December 23, 2026, the Agent API and the Orchestrator API apply the `flex` service tier to Google Gemini models.
Set `service_tier` to `flex` to pay 0.5× the listed token rates.
The response shows `"service_tier": "flex"`.
A `flex` request can take longer than a default request.
It can also return HTTP 429 with the message `upstream model is overloaded, please try again later` and a `Retry-After` header when a default request to the same model succeeds.
The `priority` tier does not apply to Google Gemini models.
In the [Batch API](https://docs.perplexity.ai/docs/agent-api/batch.md#billing), requests to Google Gemini models run on `flex`.
Starting 20 to 24 hours after the batch was created, requests that start or resume run on the standard tier at their normal price.
See [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md#service-tiers) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md#billing).
**December 2026** **Agent API: `medium` effort uses `medium@2026-11-11.0` again** As of December 22, 2026, the `medium` effort level resolves to `medium@2026-11-11.0`, which uses `openai/gpt-6-luna`.
`medium@2026-12-17.0` (`perplexity/hydra-1-flash`) stays available as a pinned version.
Pass `effort: "medium@2026-12-17.0"` to use it.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md).
**December 2026** **GPT Image 2 sunsets on February 10, 2027** `openai/gpt-image-2` is deprecated.
It sunsets on February 10, 2027.
From that date, this model is not available on the Orchestrator API.
If you call this model ID, change to `openai/gpt-image-2.6-sunburst` or `openai/gpt-image-2.6-flare` before that date.
The three models have the same rates per token: \$5.00 per million input tokens, \$30.00 per million output tokens, and \$1.25 per million cached input tokens.
The number of output tokens for an image can be different between models, so the cost of an image can change.
See [Image Generation](https://docs.perplexity.ai/docs/orchestrator/image-generation.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md#image-models).
**December 2026** **Orchestrator API: `amazon/ergo-1.0` turns strict mode off above its strict function tool limits** `amazon/ergo-1.0` limits strict function tools per request: 70 function tools that set `strict: true`, and 16 union-typed parameters in total across the schemas of those tools.
When a request is above a limit, the Orchestrator API turns strict mode off for every function tool in that request, and the request does not fail.
Validate tool call arguments in your code.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Claude Opus 5.6 and Claude Sonnet 5.6 on the Agent API and Orchestrator API** As of December 21, 2026, the Agent API and the Orchestrator API support `anthropic/claude-opus-5-6` and `anthropic/claude-sonnet-5-6`, Anthropic's Claude Opus 5.6 and Claude Sonnet 5.6.
On the Orchestrator API, each model has a 1,000,000-token context window and returns up to 128,000 output tokens.
Pricing matches Claude Opus 5.5 and Claude Sonnet 5.5.
On both APIs, `anthropic/claude-opus-5-6` costs \$4.00 per million input tokens, \$0.20 per million cached input tokens, and \$20.00 per million output tokens, and `anthropic/claude-sonnet-5-6` costs \$2.00, \$0.10, and \$10.00.
Cache writes cost \$5.00 per million tokens on `anthropic/claude-opus-5-6` and \$2.50 on `anthropic/claude-sonnet-5-6`.
On the Orchestrator API, one-hour cache writes cost \$8.00 and \$4.00.
On the Orchestrator API, `anthropic/claude-opus-5-6` requires usage Tier 2 and `anthropic/claude-sonnet-5-6` requires usage Tier 1.
On both APIs, `anthropic/claude-opus-5-6` is not available to organizations with zero data retention enabled.
See [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Agent API: `medium` effort now uses Hydra 1 Flash** The `medium` effort level now resolves to `medium@2026-12-17.0`, powered by `perplexity/hydra-1-flash` (`reasoning.effort: "low"`, `temperature: 0.3`, `top_p: 0.9`, `max_steps: 8`, `max_output_tokens: 524288`, `web_search` with `max_results: 12`, `max_tokens: 2500`, `max_tokens_per_page: 500`, and `fetch_url` with `max_urls: 1`).
Call `effort: "medium"` to pick up the update automatically, or pin `effort: "medium@2026-11-11.0"` to stay on the previous `openai/gpt-6-luna` configuration.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md).
**Update:** As of December 22, 2026, `effort: "medium"` resolves to `medium@2026-11-11.0` again.
To use the configuration in this entry, pass `effort: "medium@2026-12-17.0"`.
**December 2026** **Gemini Helium on the Agent API and Orchestrator API** As of December 18, 2026, the Agent API and the Orchestrator API support `google/gemini-helium`, Google's Gemini Helium.
The model has a 1,048,576-token context window and returns up to 65,536 output tokens.
On the Orchestrator API, it requires usage Tier 1.
On both APIs, it costs \$1.50 per million input tokens, \$0.075 per million cached input tokens, and \$7.50 per million output tokens, including thinking tokens.
The same rates apply across the full context window.
See [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Orchestrator API: image and video generation** As of December 14, 2026, the Orchestrator API generates images and videos.
Both endpoints are stateless and return each image or video inline as base64.
* Images: `POST /orchestrator/v1/images/generations`, in the OpenAI Images API format, so the OpenAI SDK's `images.generate()` works with the Orchestrator base URL.
Models: `openai/gpt-image-2`, `openai/gpt-image-2.5-flare`, `openai/gpt-image-2.5-sunburst`, `openai/gpt-image-2.6-flare`, `openai/gpt-image-2.6-sunburst`, `bytedance/seedream-5`, `google/nano-banana-2.1`, and `google/nano-banana-3`, at every usage tier.
* Videos: `POST /orchestrator/v1/videos/generations`, as one JSON response or, with `stream: true`, as server-sent events.
Pass a base64 data URI in `image` to start from an image.
Model: `bytedance/seedance-2-5`, from 4 to 30 seconds at 720p or 1080p.
Requires Tier 1 or higher.
Your credit balance must cover the full cost of a video before it starts, and video requests have their own per-minute request limit.
GPT Image models cost \$5.00 per million input tokens, \$30.00 per million output tokens, and \$1.25 per million cached input tokens.
Nano Banana models cost \$1.50 per million input tokens, \$30.00 per million output tokens, \$7.50 per million reasoning tokens, and \$0.15 per million cached input tokens.
`bytedance/seedream-5` costs \$0.09 per image.
`bytedance/seedance-2-5` costs \$0.2312 per second at 720p and \$0.5686 per second at 1080p.
Image and video models work only on their own endpoints and are not available on the Agent API.
See [Image Generation](https://docs.perplexity.ai/docs/orchestrator/image-generation.md), [Video Generation](https://docs.perplexity.ai/docs/orchestrator/video-generation.md), and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md#image-models).
**December 2026** **Orchestrator API: `none` turns off reasoning on DeepSeek V4.1 Flash** As of December 18, 2026, `perplexity/deepseek-v4.1-flash` and `perplexity/deepseek-v4.1-flash-1214` stop reasoning when a request sets the effort to `none`.
Before this change, the Orchestrator API served `none` as `low` on these two models, so the response still included reasoning text and reasoning tokens.
The other effort values do not change.
`minimal` is served as `low`, `medium` is served as `high`, and a request that sets no effort still reasons.
See [Reasoning Effort](https://docs.perplexity.ai/docs/orchestrator/reasoning-and-caching.md#reasoning-effort).
**December 2026** **GPT-6.1 Terra on the Agent API models page** The [models table](https://docs.perplexity.ai/docs/agent-api/models.md) now lists token prices and service tiers for `openai/gpt-6.1-terra`.
**December 2026** **List prices for DeepSeek V4.1 Flash and GLM 5.3 Flash on the Orchestrator API** As of December 16, 2026, the \$0.00 rates for `perplexity/deepseek-v4.1-flash` and `perplexity/glm-5.3-flash` on the Orchestrator API have ended.
The Orchestrator API now bills the two models at their list prices.
`perplexity/deepseek-v4.1-flash` costs \$0.30 per million input tokens, \$1.20 per million output tokens, and \$0.006 per million cached input tokens.
`perplexity/glm-5.3-flash` costs \$0.15 per million input tokens, \$0.50 per million output tokens, and \$0.03 per million cached input tokens.
The token limits do not change.
For each of the two models, the default limits for each API organization are 1,000,000 tokens per minute and 5,000,000 tokens per hour.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md) and [Orchestrator API Rate Limits](https://docs.perplexity.ai/docs/admin/rate-limits-usage-tiers.md#orchestrator-api-rate-limits).
**December 2026** **Orchestrator API: default output limit for `perplexity/` models is 32,000 tokens** As of December 16, 2026, the Orchestrator API applies a default output limit of 32,000 tokens to `perplexity/` models.
The default applies when a `/chat/completions` or `/responses` request sets no limit.
The default for `anthropic/` models is 64,000 tokens.
To change the limit, set `max_completion_tokens` on `/chat/completions` or `max_output_tokens` on `/responses`.
See [the default output limit](https://docs.perplexity.ai/docs/orchestrator/faq.md#reasoning).
**December 2026** **Decisions API image limit is 8 on three models** `pplx-decider-v1.3`, `pplx-decider-v1.2`, and `guardian-1-decider` accept up to 8 images in a request.
A request with more than 8 images returns HTTP 400 with the message `Request contains 9 images, which exceeds the maximum of 8`, where the first number is the count of images in your request.
The Flash models accept more than 8 images.
Earlier on December 16, 2026, these three models accepted up to 7 images per request and returned HTTP 400 for 8 images.
They now accept 8 images per request.
See [Request Limits](https://docs.perplexity.ai/docs/decisions/decisions.md#request-limits).
**December 2026** **Perplexity Hydra 1 Flash on the Agent API and Orchestrator API** As of December 16, 2026, the Agent API and the Orchestrator API support `perplexity/hydra-1-flash`, Perplexity Hydra 1 Flash.
The model has a 1,048,576-token context window and returns up to 32,768 output tokens.
On the Orchestrator API, it works at every usage tier.
It costs \$0.15 per million input tokens, \$0.50 per million output tokens, and \$0.03 per million cached input tokens.
**Correction:** The maximum output of `perplexity/hydra-1-flash` is 128,000 tokens on the Agent API and the Orchestrator API, not 32,768.
See [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Decisions requests in the Batch API** As of December 16, 2026, the Batch API runs Decisions requests.
Upload a JSONL file of up to 50,000 requests with `url` set to `/v1/decisions`, create a batch with `endpoint` set to `/v1/decisions`, and download the results when the batch finishes.
Batches target completion within 24 hours.
Batch accepts `pplx-decider-v1.3`, `guardian-1-decider`, and their aliases.
Requests in a batch do not count toward the Decisions API limit of 10 requests per second.
There is no separate batch price.
Each request bills its input tokens at the model's price, and output tokens are free.
See [Batch API](https://docs.perplexity.ai/docs/agent-api/batch.md#decisions-requests).
**December 2026** **Guardian 1 Decider on the Decisions API** As of December 15, 2026, the Decisions API supports `guardian-1-decider`, the model ID of Guardian 1 Decider, a decision model for cybersecurity.
Use it to check logs, agent sessions, and untrusted content against your security policies.
The `guardian-decider-latest` alias follows the newest Guardian Decider version.
Guardian 1 Decider costs \$0.02 per million input tokens, and output tokens are free.
It has a 262,144-token context window.
It answers `noul`, `choice`, and `score` questions and does not answer `locate` questions.
See [Guardian](https://docs.perplexity.ai/docs/decisions/guardian.md).
**December 2026** **DeepSeek V4.1 Flash 1214 on the Orchestrator API** As of December 14, 2026, the Orchestrator API supports `perplexity/deepseek-v4.1-flash-1214`, the DeepSeek V4.1 Flash checkpoint that DeepSeek released that day.
The model has a 262,144-token context window and returns up to 65,536 output tokens.
It works at every usage tier.
It costs \$0.30 per million input tokens, \$1.20 per million output tokens, and \$0.006 per million cached input tokens.
`perplexity/deepseek-v4.1-flash` stays on DeepSeek-V4.1-Flash-1017, the checkpoint that DeepSeek released on October 17, 2026.
The new model is not available on the Agent API.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Decisions API: pplx-decider-flash-v1.2 sunset** `pplx-decider-flash-v1.2` is deprecated.
It sunsets on December 28, 2026.
If you call this model, change to `pplx-decider-flash-v1.3` before that date.
The `pplx-decider-flash-latest` alias selects `pplx-decider-flash-v1.3`.
Both models cost \$0.01 per million input tokens.
Probabilities can change with the model, so recalibrate your thresholds.
See [Previous Versions](https://docs.perplexity.ai/docs/decisions/decisions.md#previous-versions).
This change does not affect `pplx-decider-v1.2`.
**December 2026** **Monitor API: backfill on the first run and up to 100 results for each run** A Search monitor now accepts `allow_backfill` when you create it.
Set it to `true`, and the first run searches without a time window and reports the best matches of any age.
Later runs use the normal window.
The default is `false`.
Only Search monitors accept this field, and you cannot change it after you create the monitor.
`targets[0].max_results` on a Search target now accepts values from `1` to `100`.
The maximum was `20`.
The default stays `20`.
See [Search monitoring](https://docs.perplexity.ai/docs/monitors/search-monitoring.md#configure-your-search).
**December 2026** **GPT-6.3 Astra on the Agent API and Orchestrator API** The Agent API and the Orchestrator API now support `openai/gpt-6.3-astra`.
On the Orchestrator API, it has a 1,000,000-token context window and returns up to 128,000 output tokens.
Pricing matches GPT-6.2 Astra.
For requests with up to 272,000 input tokens, GPT-6.3 Astra costs \$8.00 per million input tokens, \$0.40 per million cached input tokens, and \$40.00 per million output tokens.
Above that input threshold, it costs \$16.00, \$0.80, and \$60.00.
Cache creation costs \$10.00 per million cache-write tokens up to 272,000 input tokens and \$20.00 above that threshold.
These are the rates for default processing.
A request that sets `service_tier` to `flex` returns HTTP 400, and requests in a batch fail; omit `service_tier` or set it to `auto`, `default`, or `priority`.
On the Orchestrator API, it requires usage Tier 1 and is not available to organizations with zero data retention enabled.
GPT-6.2 Astra remains available.
See [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **GPT-5 removed from the model lists** OpenAI sunsets GPT-5 on December 11, 2026.
See [OpenAI deprecations](https://developers.openai.com/api/docs/deprecations).
The Orchestrator API model list and the pricing calculator do not include `openai/gpt-5`.
If you call `openai/gpt-5` on the Orchestrator API or the Agent API, change to a different model.
For current models, see [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md) and [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md).
**December 2026** **Orchestrator API: Google Gemini `generateContent` format** Google Gemini models on the Orchestrator API accept requests in Google's `generateContent` format.
Set the base URL of a Google SDK to `https://api.perplexity.ai/orchestrator` and use your Perplexity API key.
Name the model by its full ID, such as `google/gemini-4-neon`, or by the short form, such as `gemini-4-neon`.
Models from other providers return HTTP 400 in this format; call them in the Chat Completions, Responses, or Messages format.
* Generate: `POST /orchestrator/v1beta/models/{model}:generateContent` * Stream: `POST /orchestrator/v1beta/models/{model}:streamGenerateContent?alt=sse` * Count tokens: `POST /orchestrator/v1beta/models/{model}:countTokens` * List models: `GET /orchestrator/v1beta/models` * Get a model: `GET /orchestrator/v1beta/models/{model}` The format is stateless and returns text only.
It accepts function calling, system instructions, `thinkingConfig.thinkingLevel`, and structured output.
Requests that use `cachedContent`, Google-hosted tools, a `thinkingConfig.thinkingBudget` of `0` or more, or a non-empty `safetySettings` return HTTP 400.
List models and get a model return the Google Gemini text models in Google's format.
On `/v1beta` paths, a missing or wrong API key returns HTTP 401 in Google's error envelope with `status` `UNAUTHENTICATED`.
See [Google Gemini `generateContent`](https://docs.perplexity.ai/docs/orchestrator/quickstart#google-gemini-generatecontent).
**December 2026** **GPT-5 mini and GPT-5 nano removed from the Orchestrator API** The Orchestrator API catalog does not include `openai/gpt-5-mini` and `openai/gpt-5-nano`.
A request for one of these model IDs returns HTTP 404.
OpenAI sunsets GPT-5 mini and GPT-5 nano on December 11, 2026.
See [OpenAI deprecations](https://developers.openai.com/api/docs/deprecations).
If you call one of these model IDs on the Orchestrator API, change to a different model.
For current models, see [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Agent API: `high` and `xhigh` now include the browser tool** The `high` and `xhigh` effort levels now resolve to `high@2026-12-10.0` and `xhigh@2026-12-10.0`.
Both versions add the [`browser`](https://docs.perplexity.ai/docs/agent-api/tools/browser) tool to their default tools alongside their existing tools (`web_search`, `fetch_url`, and `sandbox` on `high`; `web_search`, `finance_search`, and `sandbox` on `xhigh`).
In both effort levels, `browser` is programmatic-only: the model calls it from [Code Mode](https://docs.perplexity.ai/docs/agent-api/tools/code-mode.md) programs, and requests that set `tool_choice` to `{"type": "browser"}` return HTTP 400.
Pin `high@2026-12-01.0` or `xhigh@2026-12-01.0` to keep the previous tool set without `browser`.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md#pinning-an-effort-level-version).
**December 2026** **Agent API: browser tool** Add `{"type": "browser"}` to `tools` to give the model a web browser.
The model opens pages, reads them, clicks, types, takes screenshots, and downloads files.
The response records each browser call as an `mcp_call` item.
With Code Mode, programs make the browser calls.
The browser has no fee for each call.
You pay for the container time at the `sandbox` rate and for the model tokens.
To watch the browser while a request runs, get a link to a viewer page.
See [Watch the Browser](https://docs.perplexity.ai/docs/agent-api/tools/browser.md#watch-the-browser).
See [Browser](https://docs.perplexity.ai/docs/agent-api/tools/browser.md).
**December 2026** **Claude Opus 4.5 and Claude Sonnet 4.5 sunset on January 22, 2027** `anthropic/claude-opus-4-5` and `anthropic/claude-sonnet-4-5` are deprecated.
They sunset on January 22, 2027.
From that date, these models are not available on the Agent API or the Orchestrator API.
If you call one of these model IDs, change to a different model before that date.
For current models, see [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Context API: inline links in Markdown** Set `markdown: {"inline_links": true}` to get links in `markdown` as `[text](absolute URL)` instead of only their text.
The option requires the `"markdown"` format and can't be combined with `snapshot_as_of`.
See [Formats & Freshness](https://docs.perplexity.ai/docs/context/formats-and-freshness.md#output-formats).
**December 2026** **Google models: one more reasoning item before tool calls** On `/responses` and `/messages`, a Google model response that has tool calls now has one more item: * **`/responses`:** A `reasoning` item that has `encrypted_content` comes immediately before the first `function_call` item.
You get it with or without `include: ["reasoning.encrypted_content"]`.
* **`/messages`:** A `thinking` block that has an empty `thinking` string and a `signature` comes immediately before the first `tool_use` block.
Send the item back unchanged, immediately before the tool call, when you send the tool result.
Do not read the tool call from a fixed position in `output` or `content`.
See [Carry Reasoning Across Turns](https://docs.perplexity.ai/docs/orchestrator/reasoning-and-caching.md#carry-reasoning-across-turns).
**December 2026** **Context API: subqueries for highlights** `highlights` accepts an optional `subqueries` list: up to 4 more things to find on each page, each 1 to 1024 characters.
`query` still picks the parts of each page that highlights come from, and `subqueries` only help choose the passages kept inside those parts, within the same `max_tokens_per_url`.
A blank subquery or more than 4 returns `400`.
See [Formats & Freshness](https://docs.perplexity.ai/docs/context/formats-and-freshness.md#output-formats).
**December 2026** **DeepSeek V4 Pro 0813 rejects structured output** `perplexity/deepseek-v4-pro-0813` does not support structured output.
A request to this model that asks for structured output now fails.
* **Agent API:** Without `stream` or `background`, a request that sets `response_format` returns HTTP 400 with the message `invalid request`.
With `stream: true`, the API returns HTTP 200 and the stream ends with a `response.failed` event that has the code `invalid_request`.
With `background: true`, the response `status` changes to `failed`.
If the model is first in a `models` list, the API does not try the next model.
* **Orchestrator API:** A request returns HTTP 400 if it sets `response_format` to `json_schema` or `json_object` on `/chat/completions`, `text.format` to `json_schema` on `/responses`, or `output_config.format` on `/messages`.
For structured output, use a different model.
See [Structured Outputs](https://docs.perplexity.ai/docs/agent-api/output-control.md#structured-outputs) and [Orchestrator API models](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Context API: two new result statuses and a time budget for the whole request** * **New statuses:** `status.type` can be `transient_error` or `persistent_error`.
`transient_error` means the page could not be read or checked against `snapshot_as_of`, or its highlights or criteria could not be produced.
Retry later.
`persistent_error` means the page cannot be returned, and a retry gives the same result.
Both are failed results: they have only `url` and `status`, and they are not billed.
* **`criteria_error` is removed:** A page whose scoring failed is no longer `ok` with `criteria_error`.
It has `status.type` `transient_error`.
If scoring fails and no page of the request is scored, the whole request fails with `502` or `504`.
* **`no_text`:** A page without text has `status.type` `no_text` when the request asks for `markdown`, `highlights`, or `criteria`, not only `markdown`.
* **`timeout_ms`:** It is the time budget for the whole request, including highlights and criteria.
The default and the maximum are `120000`.
A value too short for the requested `highlights`, `criteria`, or `snapshot_as_of` returns `400`.
* **Highlights:** `highlights.max_tokens_per_url` accepts up to `32768`.
* **Criteria billing:** `usage.criteria.input_tokens` counts only the scored pages whose `status.type` is `ok`.
See [Formats & Freshness](https://docs.perplexity.ai/docs/context/formats-and-freshness.md#per-url-status) and [Score Pages with Criteria](https://docs.perplexity.ai/docs/context/criteria.md).
**December 2026** **high now uses Code Mode** The `high` effort level now selects `high@2026-12-01.0`.
This version turns on [Code Mode](https://docs.perplexity.ai/docs/agent-api/tools/code-mode.md), and the response can have `program` and `program_output` items.
It is not necessary to add `programmatic_tool_calling` to your request.
* **Tools:** `high` now includes [`sandbox`](https://docs.perplexity.ai/docs/agent-api/tools/sandbox).
By default, the model calls `web_search`, `fetch_url`, and `sandbox` only from programs.
A run that starts a sandbox container is billed for container time.
See [sandbox pricing](https://docs.perplexity.ai/docs/agent-api/tools/sandbox.md#pricing).
* **Search and fetch options:** If your request does not list `web_search` or `fetch_url`, the `search_type`, `max_tokens`, `max_tokens_per_page`, and `max_urls` values of the earlier version do not apply.
Each program sets the options for its own search and fetch calls.
* **Tool calls:** The limit of 40 tool calls for each run is removed.
The limit of 40 steps is unchanged.
* **Time Machine:** A request that sets `snapshot_as_of` on `web_search` returns HTTP 400 when Code Mode is on.
This applies to `high`, `xhigh`, and `ultra`.
See [Time Machine](https://docs.perplexity.ai/docs/agent-api/tools/web-search.md#time-machine).
* **Unchanged:** The model and medium reasoning effort.
Pin `high@2026-11-11.0` to keep direct tool calls and the earlier limits.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md#pinning-an-effort-level-version).
**Update:** As of December 22, 2026, `high` resolves to `high@2026-12-10.0`, which adds the `browser` tool.
To use the tool set in this entry, pass `effort: "high@2026-12-01.0"`.
**December 2026** **Gemini 4 Carbon on the Orchestrator API** `google/gemini-4-carbon` is now available on the Orchestrator API for organizations on usage tier 1 and higher.
The rates are \$4.00 per million input tokens, \$20.00 per million output tokens, and \$0.20 per million cache-read tokens.
The context window is 1,048,576 tokens, and the maximum output is 65,536 tokens.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **AI Content Marking & Detection documentation** Perplexity has published [AI Content Marking & Detection](https://www.perplexity.ai/hub/legal/ai-content-marking-detection) on the Legal Hub, explaining how AI-generated outputs are marked under Article 50 of the EU AI Act and how to check content using provider and Perplexity detection tools.
Marking support varies by model.
On the Orchestrator API, `amazon/ergo-1.0` does not currently support watermarking.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md), [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md), and [Privacy & Security](https://docs.perplexity.ai/docs/resources/privacy-security.md).
**December 2026** **xhigh and ultra now use Code Mode** The `xhigh` effort level now selects `xhigh@2026-12-01.0`, and the `ultra` effort level now selects `ultra@2026-12-01.0`.
These versions turn on [Code Mode](https://docs.perplexity.ai/docs/agent-api/tools/code-mode.md), and the response can have `program` and `program_output` items.
It is not necessary to add `programmatic_tool_calling` to your request.
For `xhigh`, the model calls `web_search`, `finance_search`, and `sandbox` only from programs.
The model, high reasoning effort, the 300-step limit, and context compaction settings are unchanged.
Pin `xhigh@2026-11-18.0` to keep direct tool calls.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md#pinning-an-effort-level-version).
**Update:** As of December 22, 2026, `xhigh` resolves to `xhigh@2026-12-10.0`, which adds the `browser` tool.
To use the `xhigh` tool set in this entry, pass `effort: "xhigh@2026-12-01.0"`.
**December 2026** **OpenAI shuts down three GPT-5 models on December 11, 2026** OpenAI shuts down `gpt-5`, `gpt-5-mini`, and `gpt-5-nano` on December 11, 2026.
See [OpenAI deprecations](https://developers.openai.com/api/docs/deprecations).
If you call one of these model IDs on the Agent API or the Orchestrator API, change to a different model before that date: * `openai/gpt-5` * `openai/gpt-5-mini` * `openai/gpt-5-nano` For current models, see [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Agent API: Code Mode** The Agent API now has Code Mode.
The model writes a JavaScript program that calls your built-in tools, MCP tools, and custom functions, and Perplexity runs the program.
One program can make many tool calls in parallel and send only the necessary data to the model.
To turn on Code Mode, add `{"type": "programmatic_tool_calling"}` to `tools`.
Then, for each tool that programs can call, put `programmatic` in `allowed_callers`.
For each program that stops or runs for more than 10 seconds, the response has a `program` item and a `program_output` item.
See [Code Mode](https://docs.perplexity.ai/docs/agent-api/tools/code-mode.md).
**December 2026** **Amazon Ergo 1.0 on the Orchestrator API** The Orchestrator API now supports `amazon/ergo-1.0`.
The model has a 1,000,000-token context window and returns up to 131,072 output tokens.
It is available at every usage tier.
It does not currently support AI content watermarking (see [AI Content Marking & Detection](https://www.perplexity.ai/hub/legal/ai-content-marking-detection)).
| Model | Input (\$/1M) | Cached input (\$/1M) | Output (\$/1M) | | - | - | - | - | | `amazon/ergo-1.0` | 1.00 | 0.03 | 3.00 | See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **Pricing for GPT-5.6 Sol, Gemini 4 Argon, and Gemini 4 Carbon** | Model | API | Input (\$/1M) | Cached input (\$/1M) | Output (\$/1M) | | - | - | - | - | - | | `openai/gpt-5.6-sol` | Agent API, Orchestrator API | 5.00 | 0.50 | 30.00 | | `google/gemini-4-argon` | Agent API | 4.00 | 0.20 | 20.00 | | `google/gemini-4-carbon` | Agent API | 4.00 | 0.20 | 20.00 | The `openai/gpt-5.6-sol` rates apply to inputs up to 272k tokens.
For all rates, see [Agent API Models](https://docs.perplexity.ai/docs/agent-api/models.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**December 2026** **\$0.00 rates for DeepSeek V4.1 Flash and GLM 5.3 Flash on the Orchestrator API** The Orchestrator API now supports `perplexity/deepseek-v4.1-flash`.
The model has a 262,144-token context window and returns up to 65,536 output tokens.
The Orchestrator API bills `perplexity/deepseek-v4.1-flash` and `perplexity/glm-5.3-flash` at \$0.00 per million input tokens, cached input tokens, and output tokens.
The \$0.00 rates for both models end after December 15, 2026.
During the promotion, each API organization can use 1,000,000 tokens per minute and 5,000,000 tokens per hour on each of the two models.
Requests above a limit return `429` and are not billed.
See [Orchestrator API Rate Limits](https://docs.perplexity.ai/docs/admin/rate-limits-usage-tiers.md#orchestrator-api-rate-limits).
**November 2026** **Time Machine: request limits** Search API and Context API requests with `snapshot_as_of` have their own limits.
On usage Tiers 0 to 5, you can make 50 Time Machine requests in total to each API.
A request uses 1 unit, also when it has more than one query or URL, and a request over the limit fails with `429`.
Read the `x-ratelimit-remaining` response header to see how many requests you have left.
See [Time Machine limits](https://docs.perplexity.ai/docs/admin/rate-limits-usage-tiers.md#time-machine-limits).
**November 2026** **Perplexity API MCP Server: `perplexity_context` tool** The Perplexity API MCP server now includes `perplexity_context`, backed by `POST /v1/context` in the [Context API](https://docs.perplexity.ai/docs/context/quickstart.md).
Pass known URLs to retrieve Markdown by default, along with optional HTML, links, query-relevant `highlights`, yes/no `criteria` scores, freshness controls (`if_modified_since`, `max_age_seconds`, `cache_only`, `snapshot_as_of`), `timeout_ms`, and page metadata.
`perplexity_context` is live on the hosted MCP server (`https://api.perplexity.ai/mcp`) for both OAuth and API key connections, and in `@perplexity-ai/mcp-server` version `1.5.0` for local stdio setups.
See [Perplexity API MCP Server](https://docs.perplexity.ai/docs/getting-started/integrations/mcp-server.md).
**November 2026** **Time Machine: `snapshot_as_of` on the Search API and the Context API** The Search API and the Context API now accept `snapshot_as_of`, a cutoff up to 365 days in the past.
On `POST /search`, each result comes from the copy of the page that Perplexity saved at or before that time.
On `POST /v1/context`, each page comes from the copy that was stored at or before that time, and the request never fetches the page live.
If a page has no copy from that time, its result has `status.type` `no_content`.
The Agent API [`web_search`](https://docs.perplexity.ai/docs/agent-api/tools/web-search#time-machine) and [`fetch_url`](https://docs.perplexity.ai/docs/agent-api/tools/fetch-url-content#time-machine) tools accept `snapshot_as_of` in `filters`.
The value is an RFC 3339 time with a time zone, such as `2026-11-01T00:00:00Z`.
The Perplexity Python library 0.50.0 and the TypeScript SDK 0.45.0 accept a `datetime` and a `Date` for `snapshot_as_of`.
See [Time Machine](https://docs.perplexity.ai/docs/search/time-machine.md) and [Time Machine in the Context API](https://docs.perplexity.ai/docs/context/formats-and-freshness.md#pages-at-a-past-time).
**November 2026** **Gemini 4 Neon and Gemini 4 Hydrogen on the Orchestrator API** The Orchestrator API now supports `google/gemini-4-neon` and `google/gemini-4-hydrogen`.
Both have a 1,048,576-token context window and return up to 65,536 output tokens.
Gemini 4 Neon costs \$3.00 per million input tokens, \$0.15 per million cached input tokens, and \$15.00 per million output tokens.
Gemini 4 Hydrogen costs \$1.50, \$0.075, and \$7.50, respectively.
Both models require usage Tier 1.
Gemini Flash models still work at every usage tier.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md#access-by-usage-tier).
**November 2026** **Perplexity Computer MCP Server: incognito conversations, answer tool changes, and `usage_get`** * **Incognito conversations.** Set `incognito` to `true` on the `call_perplexity_computer` call that starts a conversation.
The conversation isn't saved to your thread history, Computer doesn't read or update your memory, and the conversation expires 24 hours after it starts.
`incognito` can't be combined with `thread_id` or `project_uuid`.
* **Answer tools need `followup_uuid`.** `answer_question`, `confirm_action_approve`, and `confirm_action_deny` now require `followup_uuid` and fail without it.
Read it from the event's `interactive` object or from `read_thread`.
These tools now return as soon as the answer is sent, with `task_status: "working"`.
Call `read_thread` to check the outcome.
`attachment_urls` is no longer supported on `confirm_action_approve` and `confirm_action_deny`.
* **New tool: `usage_get`.** Reads how much Computer usage the signed-in user has left.
It takes no parameters, starts no task, and spends no credits.
See [Perplexity Computer MCP Server](https://docs.perplexity.ai/docs/getting-started/integrations/computer-mcp-server.md).
**November 2026** **Gemini 4 Neon** The Agent API now supports `google/gemini-4-neon`.
Pricing is \$3.00 per million input tokens, \$0.15 per million cached input tokens, and \$15.00 per million output tokens, including reasoning tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**November 2026** **Monitor API: Agent monitors** A monitor can now have an Agent target.
An Agent monitor runs an Agent API task on a schedule and saves relevant updates with their sources.
Set the target `type` to `agent` and put the task in `input`.
Perplexity bills an Agent run as Agent API usage.
There is no separate Monitor API fee for an Agent run.
See [Agent monitoring](https://docs.perplexity.ai/docs/monitors/agent-monitoring.md).
**November 2026** **xhigh now uses GPT-6.2 Sol** The `xhigh` effort level now selects `xhigh@2026-11-18.0`, which uses `openai/gpt-6.2-sol` without a fallback model, replacing Claude Opus 5.5 and its GPT-6.1 Sol fallback.
Tools, high reasoning effort, the 300-step limit, and context compaction settings are unchanged.
Earlier pinned versions remain unchanged.
Pin `xhigh@2026-11-11.0` to keep the previous model configuration.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md#pinning-an-effort-level-version) and [model pricing](https://docs.perplexity.ai/docs/agent-api/models.md).
**November 2026** **GPT-6.2 Sol and GPT-6.2 Astra on the Orchestrator API** The Orchestrator API now supports `openai/gpt-6.2-sol` and `openai/gpt-6.2-astra`.
Both have a 1,000,000-token context window and return up to 128,000 output tokens.
For requests with up to 272,000 input tokens, GPT-6.2 Sol costs \$2.00 per million input tokens, \$0.10 per million cached input tokens, and \$10.00 per million output tokens.
GPT-6.2 Astra costs \$8.00, \$0.40, and \$40.00, respectively.
Above that input threshold, GPT-6.2 Sol costs \$4.00, \$0.20, and \$15.00, and GPT-6.2 Astra costs \$16.00, \$0.80, and \$60.00.
These are the rates for default processing.
Both models require usage Tier 1.
`openai/gpt-6.2-astra` is not available to organizations with zero data retention enabled.
See [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**November 2026** ### Embeddings API: pplx-embed-v2-context-9b and pplx-embed-v2-context-0.6b **New models.** `pplx-embed-v2-context-9b` and `pplx-embed-v2-context-0.6b` embed search queries, chunked documents, and images with one model on `POST /v1/embeddings`.
Send a document as an ordered array of chunks and each chunk's embedding takes the rest of the document into account.
Send page scans or screenshots as base64 data URIs, and set `num_chunks` to get one embedding per horizontal region.
**`input_type` is required.** Pass `query` for search queries and `document` for anything you index.
A request without it returns HTTP 400.
**Output sizes.** `pplx-embed-v2-context-9b` returns 2048 dimensions, or 1024 with `dimensions`.
`pplx-embed-v2-context-0.6b` returns 1024, or 512.
The 0.6b model shares its embedding space with the 1024-dimension output of the 9b model.
**Pricing.** Per 1M tokens: `pplx-embed-v2-context-9b` is \$0.12 for text and \$0.42 for images, and `pplx-embed-v2-context-0.6b` is \$0.02 for text and \$0.40 for images.
See [Embeddings](https://docs.perplexity.ai/docs/embeddings/contextualized-embeddings.md#models).
**November 2026** **Orchestrator API: more models, the Responses format, and model routing** The Orchestrator API is out of private preview.
It now serves Anthropic, OpenAI, Google, xAI, and open-weight models through one Perplexity API key and one credit balance.
* **Three request formats.** Send requests in the OpenAI Chat Completions, OpenAI Responses, or Anthropic Messages format.
Every model supports all three.
The API is stateless, so send the full conversation on every request.
* **Model routing.** Set `model` to `perplexity/auto` and a decision model picks the model for each request, from the default policy or from routes you define in a `routing` object.
See [Routing and Reliability](https://docs.perplexity.ai/docs/orchestrator/routing-and-reliability.md).
* **Access by usage tier.** xAI, open-weight, and Google Gemini Flash models work at every usage tier.
OpenAI models, `google/gemini-4-neon`, `google/gemini-4-hydrogen`, and most Anthropic models require Tier 1.
`anthropic/claude-opus-5`, `anthropic/claude-opus-5-5`, `anthropic/claude-fable-5`, `anthropic/claude-fable-5-1`, and `anthropic/claude-fable-5-2` require Tier 2.
A request for a model above your tier returns HTTP 402.
See [Access by Usage Tier](https://docs.perplexity.ai/docs/orchestrator/models.md#access-by-usage-tier).
Usage is billed per token at each model's rate, with no per-request fee.
See the [Orchestrator API quickstart](https://docs.perplexity.ai/docs/orchestrator/quickstart.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**November 2026** **Gemini 3.7 Flash and Gemini 3.8 Flash rates apply through December 31, 2026** The current rates for `google/gemini-3.7-flash` and `google/gemini-3.8-flash` apply through December 31, 2026 on the Agent API and the Orchestrator API: \$0.75 per million input tokens, \$0.075 per million cached input tokens, and \$3.75 per million output tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md) and [Orchestrator Models & Pricing](https://docs.perplexity.ai/docs/orchestrator/models.md).
**November 2026** **Sign-up credits don't unlock the Agent API, the Orchestrator API, or batch creation** Some new accounts receive a one-time sign-up credit.
It expires 60 days after it is added, and API usage draws from it before any credits you purchase.
Sign-up credits alone do not unlock the [Agent API](https://docs.perplexity.ai/docs/agent-api/quickstart.md), the [Orchestrator API](https://docs.perplexity.ai/docs/orchestrator/quickstart.md), or [batch creation](https://docs.perplexity.ai/docs/agent-api/batch.md).
Add API credits to your balance to access them.
See [Sign-up Credit](https://docs.perplexity.ai/docs/getting-started/projects.md#sign-up-credit).
**November 2026** **GPT-6.2 Sol and GPT-6.2 Astra** The [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md) and pricing calculator include `openai/gpt-6.2-sol` and `openai/gpt-6.2-astra`.
For requests with up to 272,000 input tokens, GPT-6.2 Sol costs \$2.00 per million input tokens, \$0.10 per million cached input tokens, and \$10.00 per million output tokens.
GPT-6.2 Astra costs \$8.00, \$0.40, and \$40.00, respectively.
Above that input threshold, input and cache-read prices double, and output prices increase by 50%.
Cache creation costs \$2.50 per million cache-write tokens for GPT-6.2 Sol and \$10.00 for GPT-6.2 Astra up to 272,000 input tokens; these rates double above that threshold.
These are default-processing rates; see the Models reference for service tiers and calculator limitations.
**November 2026** **New: Context API** The Context API returns the content of web pages that you already have URLs for.
Send the URLs to `POST /v1/context`.
The response has one result for each URL, in request order.
Each result can include the page as Markdown, its HTML, its links, the passages most relevant to a query, and page metadata.
You can accept a stored copy of a page or force a live fetch.
Add `criteria` with up to five yes or no questions.
For each page that it scores, a decision model returns a probability from 0 to 1 for each question.
The Context API costs \$1.00 per 1,000 fetched URLs.
A URL that fails is free.
Scoring with `criteria` is billed as Decisions API input tokens in addition to the per-URL price.
The Perplexity Python library 0.48.0 and the TypeScript SDK 0.43.0 add `client.context.create()`.
See the [Context API quickstart](https://docs.perplexity.ai/docs/context/quickstart.md).
**November 2026** **Agent API: prompt caching controls** Use `prompt_cache_options.mode` and `prompt_cache_breakpoint` to choose which prompt prefixes the Agent API writes to the cache.
In `explicit` mode, a request writes only the prefixes that end at an `input_text` part that you mark with `prompt_cache_breakpoint`, up to 4 marks per request.
In `explicit` mode with no marks, a request makes no cache writes.
Send the same `prompt_cache_key` on each request that shares a prefix, so that a later request can read the prefix that an earlier request wrote.
The [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md) now lists cache write rates.
Where no cache write rate is shown, cache writes are billed at the input rate.
For some models, such as `openai/gpt-6.1-sol`, the cache write rate is above the input rate.
See [Prompt Caching](https://docs.perplexity.ai/docs/agent-api/prompt-caching.md).
**November 2026** **New: Monitor API** The Monitor API checks the web on a schedule and saves the results for you to read through the API.
A Search monitor finds web results for a query.
A Page monitor tracks text changes at 1 to 10 URLs that you already know.
Create a monitor with `POST /v1/monitors`.
The first run is due immediately, and the next runs follow the schedule.
Webhooks are optional.
A succeeded Search run costs \$0.001.
A succeeded Page run costs \$0.001 for each counted fetched URL.
The Perplexity Python library 0.47.0 and the TypeScript SDK 0.42.0 add `client.monitors`.
See the [Monitor API overview](https://docs.perplexity.ai/docs/monitors/overview.md).
**November 2026** ### Decisions API: pplx-decider-v1.3, pplx-decider-flash-v1.3, and `locate` questions **New models.** `pplx-decider-v1.3` (27B) and `pplx-decider-flash-v1.3` (4B) are the new decision models, at the same prices as v1.2: \$0.02 and \$0.01 per million input tokens.
Output tokens stay free.
Both accept text and images (`locate` questions read text only) and answer several questions about the same `state` in one pass, with each question isolated from the others.
See [Grouping questions](https://docs.perplexity.ai/docs/decisions/decisions.md#grouping-questions).
**New question type: `locate`.** A `locate` question returns the spans of a string `state` that match a description, with character offsets and a score for each span.
Only the v1.3 models serve it.
See [`locate`](https://docs.perplexity.ai/docs/decisions/decisions#locate).
**Aliases.** `pplx-decider-latest` now selects `pplx-decider-v1.3`, and `pplx-decider-flash-latest` selects `pplx-decider-flash-v1.3`.
Probabilities can change with the model, so revalidate any thresholds you tuned on v1.2.
To stay on v1.2 while you do, name `pplx-decider-v1.2` or `pplx-decider-flash-v1.2`; both remain available.
**November 2026** **Automatic output-token limits** You can omit `max_output_tokens` when using any model, including Anthropic models.
Each generation can produce up to 128,000 output tokens, capped by the model's supported limit.
Without an explicit budget, output tokens from earlier steps do not reduce the next generation's limit.
The new `2026-11-11.0` versions of `fast`, `low`, `medium`, `high`, `xhigh`, and `ultra` use this default.
Calling an effort level by name, such as `effort="fast"`, selects the new version.
Earlier pinned versions keep their configured budgets.
Set `max_output_tokens` only when you want a total output-token budget across the run.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md) and [Models](https://docs.perplexity.ai/docs/agent-api/models.md).
**November 2026** **Gemini 4 Hydrogen** The Agent API now supports `google/gemini-4-hydrogen`.
Pricing is \$1.50 per million input tokens, \$0.075 per million cached input tokens, and \$7.50 per million output tokens, including reasoning tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**November 2026** **Gemini 4 Carbon** The Agent API now supports `google/gemini-4-carbon`.
Introductory pricing through November 30, 2026 is \$2.00 per million input tokens, \$0.10 per million cached input tokens, and \$10.00 per million output tokens, including reasoning tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**November 2026** **Claude Fable 5.2** The Agent API now supports `anthropic/claude-fable-5-2`.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**November 2026** ### Agent API: multi-agent runs Set `multi_agent.enabled` to `true` with a model or effort level to let the agent delegate.
Its `spawn_agent` tool starts children with their own model, tools, and budgets.
Children run in parallel and report back to the parent.
Configure them with `multi_agent` or define named roles with `predefined_agents`.
Streams emit `response.agent.spawned` with each child's `agent_id`.
Read a child with [`GET /v1/agent/{id}/agents/{agent}`](https://docs.perplexity.ai/api-reference/agent-agent-get), resume its stream with `?stream=true&starting_after=N`, or stop it with [`POST /v1/agent/{id}/agents/{agent}/cancel`](https://docs.perplexity.ai/api-reference/agent-agent-cancel-post).
Child cost rolls up into the parent's `usage.cost.tool_calls_cost_details.agents`.
`ultra` runs with built-in children: three researcher child agents that each solve the whole task.
The Perplexity Python library and the TypeScript SDK have no `multi_agent` field yet, so send it in the request body.
See [Multi-Agent Runs](https://docs.perplexity.ai/docs/agent-api/multi-agent.md).
**November 2026** ### Agent API: the `ultra` effort level **New: `ultra` (`ultra@2026-11-05.0`).** The Agent API accepts `effort="ultra"` for broad research and data-gathering tasks where coverage matters most.
Runs can take a long time, so you can also run it in [background mode](https://docs.perplexity.ai/docs/agent-api/background-mode.md).
`ultra` runs on `anthropic/claude-opus-5-5` and has no frozen configuration; call it by name or pin the returned version.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md#choosing-an-effort-level).
**November 2026** ### Decisions API: URL fetching and page freshness Pass a page URL as `state` with `mode: "web_grounding"` to fetch its text before searching.
The fetched text replaces the URL before search.
The response returns the page in `fetched_results` and search evidence in `search_results`.
Set `max_staleness` to the maximum page age in seconds since its last crawl.
An older stored copy triggers a fresh crawl.
Each successful URL fetch costs \$0.0005 in addition to searches and input tokens.
See [Ask about a web page](https://docs.perplexity.ai/docs/decisions/decisions.md#ask-about-a-web-page).
**Correction:** `max_staleness` is accepted but currently ignored.
It does not check the age of a fetched page or trigger a crawl.
**November 2026** ### Decisions API: web grounding Set `mode` to `"web_grounding"` on [`POST /v1/decisions`](https://docs.perplexity.ai/api-reference/decisions-post) to check your questions against the web.
Before the model answers, the API runs a Fast Search for each question, up to 100 questions, and adds the results to the `state` as evidence.
The response lists them in `search_results`.
Requests without `mode` are unchanged.
Each search costs \$0.001, in addition to input tokens for the added results.
The Perplexity Python library and the TypeScript SDK don't have a `mode` parameter yet, so send it in the request body.
See [Web grounding](https://docs.perplexity.ai/docs/decisions/decisions.md#web-grounding) and [Pricing](https://docs.perplexity.ai/docs/getting-started/pricing.md#web-grounding).
**November 2026** ### Analytics API: credit-usage response update For `dataset=credit_usage`, responses from [`/v1/analytics/computer/usage`](https://docs.perplexity.ai/api-reference/computer-analytics-usage-get) and [`/v2/analytics/computer/usage`](https://docs.perplexity.ai/api-reference/computer-analytics-usage-v2-get) currently omit the `Credit Source` breakdown.
Total credit usage and the `Model` breakdown remain available.
If your integration expects a fixed set of breakdowns, update it to read the returned `categories` list.
Use `count` for total credits and `by_categories.Model` for the model breakdown when returned.
Do not treat an omitted breakdown as zero usage.
See the [Analytics API guide](https://docs.perplexity.ai/docs/admin/computer-analytics-api.md).
**October 2026** **Agent API: effort level updates and the `ultra-preview` effort level** These effort level changes were not listed in earlier changelog entries.
Each line names the current version.
Earlier versions stay available as [pinned versions](https://docs.perplexity.ai/docs/agent-api/effort.md#pinning-an-effort-level-version).
* **`fast` (`fast@2026-10-16.0`):** falls back to `openai/gpt-5.6-luna` when `openai/gpt-6-luna` is unavailable.
* **`low` (`low@2026-10-24.0`):** max output tokens rise from 32,768 to 128,000.
`web_search` `max_tokens` and `max_tokens_per_page` rise from 2,000 to 4,000.
`fetch_url` content extraction uses `openai/gpt-6-luna`.
* **`medium` (`medium@2026-10-22.1`):** `web_search` `max_tokens` and `max_tokens_per_page` rise from 2,000 to 4,000.
`fetch_url` content extraction uses `openai/gpt-6-luna`.
* **`high` (`high@2026-10-28.0`):** uses `openai/gpt-6.1-terra` instead of `openai/gpt-6-sol`.
Max steps rise from 15 to 40, and a run makes at most 40 tool calls.
`web_search` `max_tokens` and `max_tokens_per_page` rise from 2,000 to 4,000.
`fetch_url` content extraction uses `openai/gpt-6-luna`.
* **`xhigh` (`xhigh@2026-10-29.0`):** stays on `anthropic/claude-opus-5-5`, with `openai/gpt-6.1-sol` as the fallback model.
Max steps rise from 100 to 300, and context compaction starts at 150,000 tokens.
`xhigh` sets no system prompt, so its frozen configuration no longer sends `instructions`.
* **Step budget reminders:** `low`, `medium`, `high`, and `xhigh` remind the model of its remaining step budget as it works.
`fast` runs one step and has no reminders.
**New: `ultra-preview`.** An effort level for broad research and data-gathering tasks where coverage matters most.
Runs can take a long time.
Call it by name with `effort="ultra-preview"`.
The undocumented `ultra` effort name is removed and now returns an error.
The `wide-research` alias now selects `xhigh`.
`max_steps` now accepts values up to 500, up from 100.
If you use a [frozen configuration](https://docs.perplexity.ai/docs/agent-api/effort.md#current-effort-level-values), copy the updated values to keep matching each effort level's public API fields.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md).
**October 2026** **Agent API: `preset` renamed to `effort`** This is a naming change only.
Effort levels keep the same models, prompts, tools, limits, and pricing.
Version pinning and frozen configurations continue to work as before.
`preset` is still accepted as a deprecated alias, and responses return both fields.
See [Effort](https://docs.perplexity.ai/docs/agent-api/effort.md).
The Python SDK 0.46.0 and TypeScript SDK 0.41.0 add the `effort` parameter.
**October 2026** **New: Batch API** Run large sets of Agent API requests without waiting on each one.
Upload a JSONL file of up to 50,000 requests, create a batch, and download the results when it finishes.
Batches target completion within 24 hours.
Each request runs the full Agent API loop, so `web_search` and `fetch_url` work inside a batch, and batch requests don't count toward your Agent API request rate limit.
Token rate limits still apply.
There is no separate batch price.
Each request bills at the service tier that served it.
The Batch API is available to every API organization except those with zero data retention, and inputs and outputs are kept for 30 days.
The Perplexity Python library and the TypeScript SDK support it with `client.files` and `client.batches`.
See [Batch API](https://docs.perplexity.ai/docs/agent-api/batch.md).
**October 2026** **New: Decider for Mac** Decider for Mac runs `pplx-decider-flash-v1.2` on your Mac and serves the Decisions API at `http://127.0.0.1:8080/v1/decisions`.
You send the same JSON as you send to `https://api.perplexity.ai/v1/decisions`, with no API key and no usage bill, and your content stays on your machine.
It needs a Mac with Apple silicon, macOS 13 or later, and 16 GB of memory.
The app downloads the 5.8 GB model on first launch.
See [Decider for Mac](https://docs.perplexity.ai/docs/decisions/decider-for-mac.md).
**October 2026** **Perplexity Computer MCP Server: MCP Tasks** Clients that support the MCP Tasks extension (`io.modelcontextprotocol/tasks`, protocol `2026-07-28`) can follow a Computer request as one task.
Use `tasks/get` to check progress and `tasks/update` to answer input requests such as questions and approvals.
Task creation, `tasks/get`, and `tasks/cancel` return the thread ID in `_meta["ai.perplexity/threadId"]`.
`tasks/cancel` acknowledges the request but does not stop Computer.
To stop the work, call `cancel_task` with that thread ID, or open the Stop URL and select **Stop**.
See [MCP Tasks](https://docs.perplexity.ai/docs/getting-started/integrations/computer-mcp-server.md#mcp-tasks).
**October 2026** **New: Audit API** Read your organization's audit events with `GET https://api.perplexity.ai/v1/admin/audit-events`.
The Audit API is for Enterprise organizations with audit logging enabled, and it needs a dedicated audit log API key.
Events come back newest first, with cursors to page through them.
A request without a time range covers the last 30 days, which is also the longest range one request can cover.
See [Audit API](https://docs.perplexity.ai/docs/admin/audit-api.md).
**October 2026** **Tool approvals for MCP and connector calls** Set `require_approval` on an `mcp` or `connector` tool to review calls before they run.
A call that needs approval returns an `mcp_approval_request` item and does not run.
To approve or deny it, send an `mcp_approval_response` with `previous_response_id`.
Use `"always"` to review every call, or a filter object to skip approval for selected tools or for read-only tools.
Calls still run without approval by default.
The Python SDK 0.43.8 and TypeScript SDK 0.38.8 include the approval types.
See [MCP approvals](https://docs.perplexity.ai/docs/agent-api/tools/mcp.md#approvals) and [Connectors](https://docs.perplexity.ai/docs/agent-api/tools/connectors.md).
**October 2026** **Older models removed from the model docs; GPT-6 Astra and DeepSeek V4 Pro added** The following models are no longer listed in the Agent API model docs, pricing calculator, or examples: * **Anthropic:** `anthropic/claude-opus-4-8`, `anthropic/claude-opus-4-7`, `anthropic/claude-opus-4-6`, `anthropic/claude-opus-4-5`, `anthropic/claude-sonnet-4-6`, `anthropic/claude-sonnet-4-5`, and `anthropic/claude-haiku-4-5` * **Google:** `google/gemini-3-flash-preview`, `google/gemini-3.1-pro-preview`, `google/gemini-3.1-flash-lite`, `google/gemini-3.5-flash`, and
`google/gemini-3.5-flash-lite` * **xAI:** `xai/grok-4.3`, `xai/grok-4.20-reasoning`, `xai/grok-4.20-non-reasoning`, and `xai/grok-4.20-multi-agent` For new integrations, use `anthropic/claude-opus-5-5`, `anthropic/claude-sonnet-5-5`, `anthropic/claude-haiku-5-5`, `google/gemini-4-argon`, `google/gemini-3.8-flash`, or `xai/grok-4.7`.
The model docs now also list `openai/gpt-6-astra` (\$10.00 per million input tokens and \$50.00 per million output tokens up to 272k input tokens, with `flex` and `priority` tiers) and `perplexity/deepseek-v4-pro-0813` (\$1.32 per million input tokens, \$0.044 per million cached input tokens, and \$3.96 per million output tokens), which is also available through the Orchestrator API.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**October 2026** **Gemini 4 Argon** The Agent API now supports `google/gemini-4-argon`.
Introductory pricing through November 30, 2026 is \$2.00 per million input tokens, \$0.10 per million cached input tokens, and \$10.00 per million output tokens, including reasoning tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**October 2026** **NVIDIA Nemotron 3.5 Super** The Agent API now supports `perplexity/nemotron-3.5-super-120b-a12b` at \$0.20 per million input tokens, \$0.04 per million cached input tokens, and \$0.50 per million output tokens.
It has a 1,048,576-token context window, returns up to 131,072 output tokens, and accepts text input only.
It replaces `perplexity/nemotron-3-ultra-550b-a55b`, which is no longer listed in the Agent API or Orchestrator API model docs.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**October 2026** **xhigh preset output budget raised to 512,000 tokens** The Agent API `xhigh` preset now allows up to 512,000 output tokens, up from 128,000.
If you use a [frozen configuration](https://docs.perplexity.ai/docs/agent-api/presets.md#current-preset-values), update `max_output_tokens` to keep matching the preset.
Correction: `xhigh` has used Fast Search since the October update that moved `low`, `medium`, and `high` to Fast Search.
That entry now lists `xhigh` too.
**October 2026** **Claude Haiku 5.5** The Agent API now supports `anthropic/claude-haiku-5-5`.
Requests with more than 100k input tokens use higher rates.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**October 2026** **Decisions API: pplx-decider-v1.2 and pplx-decider-flash-v1.2** `pplx-decider-v1.2` replaces `pplx-decider-v1.1-27b` as the 27B decision model, at \$0.02 per million input tokens.
`pplx-decider-flash-v1.2` is a new 4B decision model at \$0.01 per million input tokens.
Both accept text and images and use the same request limits.
Output tokens stay free.
Use `pplx-decider-latest` or `pplx-decider-flash-latest` to follow the newest version of each model.
`perplexity/pplx-decider-latest` and `perplexity/pplx-decider-flash-latest` are also accepted.
Requests that name `pplx-decider-v1.1-27b` or `pplx-decider-v1-27b` continue to work and select `pplx-decider-v1.2`.
**Correction:** `pplx-decider-v1.1-27b` and `pplx-decider-v1-27b` are legacy aliases of `pplx-decider-v1-27b` and bill at \$0.02 per million input tokens; they do not select `pplx-decider-v1.2`.
See [Models](https://docs.perplexity.ai/docs/decisions/decisions.md#models) and [Pricing](https://docs.perplexity.ai/docs/getting-started/pricing.md).
**October 2026** **Decisions API: pplx-decider-v1.1-27b replaces v1** `pplx-decider-v1.1-27b` replaces `pplx-decider-v1-27b` as the Decisions API model.
Input now costs \$0.02 per million tokens, down from \$0.04.
Use `pplx-decider-v1.1-27b` in new requests.
Requests that still name `pplx-decider-v1-27b` continue to work and bill at the same \$0.02 rate.
See [Pricing](https://docs.perplexity.ai/docs/getting-started/pricing.md) and the [Decisions API quickstart](https://docs.perplexity.ai/docs/decisions/quickstart.md).
**October 2026** **New: Decisions API** The Decisions API answers questions about text, JSON, or images with probabilities instead of generated text.
Use `POST /v1/decisions` with `pplx-decider-v1-27b` for yes-or-no, choice, or scored answers that application code can act on directly.
Input costs \$0.04 per million tokens.
Output tokens are free, with no per-request fee.
See the [Decisions API quickstart](https://docs.perplexity.ai/docs/decisions/quickstart.md).
**October 2026** **Native document input** The Agent API now accepts PDF, DOC, DOCX, TXT, and RTF documents as `input_file` content.
Send a document inline with `file_data` or provide a public HTTPS `file_url`.
For inline documents, continue the conversation with `previous_response_id` without uploading the file again.
See [Working with Files](https://docs.perplexity.ai/docs/agent-api/working-with-files.md).
**October 2026** **Image Search** The new `image_search` tool searches for images on the web and returns typed `image_search_results` with image and source-page URLs.
Use result limits plus domain, format, and safe-search filters to control the results.
Usage reports successful calls at \$2.50 per 1,000 invocations; failed calls have zero tool cost.
See [Agent API Image Search](https://docs.perplexity.ai/docs/agent-api/tools/image-search.md).
**October 2026** **Accurate sandbox extraction usage and costs** Agent API responses now include model token usage and cost for successful `pplx_sdk.llm.extract` calls made inside the `sandbox` tool.
Per-model tokens appear in `usage.tool_calls_details.sandbox.token_usage`.
The reported extraction cost appears in `usage.tool_calls_details.sandbox.cost_usd` and `usage.cost.tool_calls_cost_details.sandbox`, and contributes to `usage.cost.total_cost`.
Sandbox extraction uses the existing [`openai/gpt-6-luna` pricing](https://docs.perplexity.ai/docs/agent-api/models), including cache creation, cache read, and reasoning-token dimensions.
This corrects response-level usage and cost reporting; it does not change pricing or backfill historical responses.
**October 2026** **Low, medium, high, and xhigh presets use Fast Search** The Agent API `low`, `medium`, `high`, and `xhigh` presets now use Fast Search (`search_type: "fast"`) for `web_search`, matching the `fast` preset.
`web_search` calls made under these presets drop from \$2.50 to \$1.00 per 1,000 invocations, and search is about 800 ms faster.
Models, prompts, tool budgets, and step limits are unchanged.
To keep standard web search under any preset, set `search_type: "web"` on the `web_search` tool.
See [Agent API Web Search](https://docs.perplexity.ai/docs/agent-api/tools/web-search.md#search-type).
**September 2026** **GPT-6.1 Sol** The Agent API now supports `openai/gpt-6.1-sol`.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**September 2026** **Claude Sonnet 5.5** The Agent API now supports `anthropic/claude-sonnet-5-5`.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**September 2026** **xhigh preset uses Claude Opus 5.5** The Agent API `xhigh` preset now uses Claude Opus 5.5: | Preset | Previous model | New model | | - | - | - | | `xhigh` | `openai/gpt-5.6-sol` | `anthropic/claude-opus-5-5` | Prompts, reasoning effort, tools, token budgets, and step limits are unchanged.
**September 2026** **Low, medium, and high presets use GPT-6** The Agent API `low`, `medium`, and `high` presets now use the GPT-6 model family: | Preset | Previous model | New model | | - | - | - | | `low` | `openai/gpt-5.6-luna` | `openai/gpt-6-luna` | | `medium` | `openai/gpt-5.6-luna` | `openai/gpt-6-luna` | | `high` | `openai/gpt-5.6-sol` | `openai/gpt-6-sol` | Prompts, reasoning effort, tools, token budgets, and step limits are unchanged.
**September 2026** **Upcoming retirement of older OpenAI models** On October 24, 2026 at 00:00 UTC, the Agent API and Orchestrator API will retire these model IDs: * `openai/gpt-5.4` * `openai/gpt-5.4-mini` * `openai/gpt-5.4-nano` * `openai/gpt-5.2` * `openai/gpt-5.1` * `openai/gpt-5` * `openai/gpt-5-mini` Update direct model selections and fallback chains before the cutoff.
The models remain available until then.
After the cutoff, the retired IDs will no longer be accepted or returned by model-list endpoints.
For new integrations, choose a current OpenAI model in the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**Correction:** This retirement did not occur.
As of December 2, 2026, the seven model IDs are still available on the Agent API and the Orchestrator API.
For `openai/gpt-5` and `openai/gpt-5-mini`, see the December 2026 entry about the OpenAI shutdown on December 11, 2026.
**September 2026** **Fast preset uses Fast Search** The Agent API `fast` preset now uses Fast Search (`search_type: "fast"`).
`web_search` drops from \$2.50 to \$1.00 per 1,000 invocations, and search is about 800 ms faster.
See [Agent API Web Search](https://docs.perplexity.ai/docs/agent-api/tools/web-search.md#search-type).
**September 2026** **Fast Search** Set `search_type: "fast"` on the Search API or the Agent API `web_search` tool to use a lower-latency search path.
Fast Search costs \$1.00 per 1,000 Search API requests or `web_search` invocations, with model tokens billed separately for Agent API.
Set `search_type: "web"` for standard web search.
See [Search API Fast Search](https://docs.perplexity.ai/docs/search/fast-search.md) or [Agent API Web Search](https://docs.perplexity.ai/docs/agent-api/tools/web-search.md#search-type).
**September 2026** **GPT-6 Sol** The Agent API now supports `openai/gpt-6-sol`.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**GPT-6 Luna** The Agent API now supports `openai/gpt-6-luna`.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**Claude Opus 5.5** The Agent API now supports `anthropic/claude-opus-5-5`.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**Grok 4.7** The Agent API now supports `xai/grok-4.7`.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**September 2026** **Custom connectors: Bring your own MCP server** Register a remote MCP server once on your [Project connectors page](https://console.perplexity.ai/project/connectors).
Perplexity stores the server's credential, so your application does not need to store or send it with each request.
Use the generated connector ID with `type: "connector"` in Agent API requests.
Custom connectors are available to all Projects and support API-key or no authentication, with Streamable HTTP or SSE transport.
See [Add a custom connector](https://docs.perplexity.ai/docs/agent-api/tools/connectors.md#add-a-custom-connector).
**September 2026** **Sign in with Perplexity for the remote MCP server** The [remote Perplexity MCP Server](https://docs.perplexity.ai/docs/getting-started/integrations/mcp-server.md) now supports OAuth.
Add `https://api.perplexity.ai/mcp` to any MCP client that supports OAuth, such as claude.ai, Claude Code, Cursor, or VS Code, and sign in with your Perplexity account instead of pasting an API key.
You choose which API organization to bill during sign-in.
API keys continue to work for clients without OAuth support.
**September 2026** **Gemini 3.8 Flash** The Agent API now supports `google/gemini-3.8-flash`.
Promotional pricing through December 31, 2026 is \$0.75 per million uncached-input tokens, \$0.075 per million cached-input tokens, and \$3.75 per million output and reasoning tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**September 2026** **GLM 5.3 Flash** The Agent API and Orchestrator API now support `perplexity/glm-5.3-flash` at \$0.15 per million uncached-input tokens, \$0.03 per million cached-input tokens, and \$0.50 per million output tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md) or the [Router model catalog](https://docs.perplexity.ai/docs/orchestrator/models.md).
**August 2026** **GLM 5.3** The Agent API and Orchestrator API now support `perplexity/glm-5.3` at \$1.40 per million uncached-input tokens, \$0.26 per million cached-input tokens, and \$4.40 per million output tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md) or the [Router model catalog](https://docs.perplexity.ai/docs/orchestrator/models.md).
**August 2026** **Prompt caching for presets** Agent API presets now use stable prompt cache keys automatically, allowing independent requests with the same preset to reuse the shared prompt prefix (system prompt and tool definitions).
No request changes are required, and an explicit `prompt_cache_key` still overrides the preset default.
This can reduce costs by about 5% for applications that use presets frequently, depending on cache utilization.
The [current preset values](https://docs.perplexity.ai/docs/agent-api/presets.md#current-preset-values) include each key for frozen configurations.
**August 2026** **Fast preset updated** The Agent API `fast` preset now uses `openai/gpt-6-luna` with reasoning effort set to `none` and priority processing.
Dynamic `fast` preset requests pick up the change automatically.
If you use a [frozen configuration](https://docs.perplexity.ai/docs/agent-api/presets.md#current-preset-values), update the model and reasoning effort and set `service_tier` to `priority`.
Priority processing uses 2× the model's standard token prices.
**August 2026** **Gemini 3.7 Flash** Pricing for `google/gemini-3.7-flash` increased on August 27, 2026 to \$0.75 per million input tokens, \$0.075 per million cached-input tokens, and \$3.75 per million output and reasoning tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**August 2026** **Grok 4.6** The Agent API now supports `xai/grok-4.6`, xAI's latest flagship reasoning and agentic model.
See pricing in the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**August 2026** **NVIDIA Nemotron 3 Ultra** The Agent API and Orchestrator API now support `perplexity/nemotron-3-ultra-550b-a55b` at \$0.25 per million input or cached-input tokens and \$2.50 per million output tokens.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md) or the [Router model catalog](https://docs.perplexity.ai/docs/orchestrator/models.md).
**July 2026** **GPT-5.6 price cuts and Sol Fast mode** GPT-5.6 Luna now costs \$0.20 per million input tokens and \$1.20 per million output tokens.
GPT-5.6 Terra now costs \$2 per million input tokens and \$12 per million output tokens.
GPT-5.6 Sol now supports Fast mode at 2× standard token pricing; send `service_tier: "priority"` to use it.
**July 2026** **New: Orchestrator API** Unified access to open-weight models through a single endpoint, with your existing Perplexity API key.
**Key features:** * OpenAI Chat Completions and Anthropic Messages compatibility: switching is a base-URL change * Automatic health-based routing and failover across model deployments * Per-token pricing at each model's published rates, with no per-request fees [Get started with the Orchestrator API →](https://docs.perplexity.ai/docs/orchestrator/quickstart.md) **July 2026** **Remote MCP Server** The [Perplexity MCP Server](https://docs.perplexity.ai/docs/getting-started/integrations/mcp-server.md) is now available as a remote server hosted by Perplexity at `https://api.perplexity.ai/mcp`.
Connect any MCP client that supports Streamable HTTP using your API key as a bearer token, with no local installation and nothing to update.
Tools and behavior are identical to the local server, and usage is billed to your API key at standard API pricing.
**July 2026** **Low preset updated** The Agent API `low` preset now uses `openai/gpt-5.6-luna` with `minimal` reasoning effort and a 32,768-token maximum output.
If you use a [frozen configuration](https://docs.perplexity.ai/docs/agent-api/presets.md#current-preset-values), update these values to match the current preset.
Dynamic `low` preset requests pick up the change automatically.
**July 2026** **Inline citations for research presets** The Agent API's search-backed presets include inline citations: `fast` cites claims drawn from search results with numbered citations such as `[1]`, while `low`, `medium`, and `high` now cite claims drawn from tool results or provided source artifacts with source-typed citations such as `[web:1]`.
After a successful tool call, the `low`, `medium`, and `high` presets include at least one citation in the final answer.
The [current preset values](https://docs.perplexity.ai/docs/agent-api/presets.md#current-preset-values) include the system prompts for frozen configurations.
**July 2026** **MCP Server 1.0: now backed by the Agent API** The [Perplexity MCP Server](https://docs.perplexity.ai/docs/getting-started/integrations/mcp-server.md) v1.0.0 moves its model-backed tools from the legacy Sonar models to [Agent API presets](https://docs.perplexity.ai/docs/agent-api/presets.md): `perplexity_ask` uses the `fast` preset, `perplexity_reason` uses `medium`, and `perplexity_research` uses `high`.
Tool names and response shapes are unchanged, and all three tools are faster and cheaper on average than their Sonar predecessors.
Long-running research now streams progress to MCP clients that request it, and cancelling an MCP request cancels the underlying run.
The `strip_thinking` and `reasoning_effort` parameters were removed from the tool schemas (the Agent API emits no think tags, and presets manage reasoning effort); clients still sending them are ignored gracefully.
**July 2026** **Sonar Chat Completions migration** More models, tools, and research-backed presets: Sonar Chat Completions is now [Agent API.](https://docs.perplexity.ai/docs/agent-api/quickstart.md) Migration guide [here](https://docs.perplexity.ai/docs/agent-api/migrate-from-sonar/overview.md).
**July 2026** **Agent API: New Models** The Agent API added support for several new models this month, all with direct first-party token pricing.
See the full list in the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**Claude Opus 5** The Agent API now supports `anthropic/claude-opus-5`.
**GPT-5.6 Family** The Agent API now supports `openai/gpt-5.6-sol`, `openai/gpt-5.6-terra`, and `openai/gpt-5.6-luna`, giving you access to the latest GPT-5.6 models.
**Gemini Flash Models** The Agent API now supports `google/gemini-3.6-flash` and `google/gemini-3.5-flash-lite`, adding Google's latest fast and cost-efficient models.
**Grok 4.5** The Agent API now supports `xai/grok-4.5`, xAI's flagship coding and agentic model.
**Kimi K3** The Agent API now supports `perplexity/kimi-k3`, Moonshot AI's flagship reasoning model.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md) for pricing and model-specific settings.
**Retired: Gemini 3.1 Flash Lite Preview** `google/gemini-3.1-flash-lite-preview` has been retired: Google removed the underlying preview model from its API.
Requests for this id now return a `model not supported` error.
Use `google/gemini-3.1-flash-lite` instead — the stable successor at the same pricing.
See the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**June 2026** **Agent API: New Models** The Agent API expanded model coverage this month, all with direct first-party token pricing.
See the full list in the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
* **Claude Sonnet 5** — `anthropic/claude-sonnet-5`, Anthropic's latest Sonnet model.
* **Kimi K2.7 Code** — `perplexity/kimi-k2.7-code`, Moonshot AI's coding and agentic model.
* **Nemotron 3 Super** — `nvidia/nemotron-3-super-120b-a12b`, NVIDIA's open-weight reasoning model.
**May 2026** **Agent API: New Models** The Agent API added support for several new third-party models this month, all with direct first-party token pricing.
See the full list in the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
* **Claude Opus 4.8** — `anthropic/claude-opus-4-8`, Anthropic's flagship model.
* **Gemini 3.5 Flash** — `google/gemini-3.5-flash`, Google's fast multimodal model.
* **Gemini 3.1 Flash Lite** — `google/gemini-3.1-flash-lite` (and `-preview`), a cost-efficient option.
* **Grok 4.3** and the **Grok 4.20** family — `xai/grok-4.3`, `xai/grok-4.20-non-reasoning`, and `xai/grok-4.20-multi-agent`.
**May 2026** **Finance Search: Now Available** The `finance_search` tool is now available in the Agent API.
Pull structured financial and market data — quotes, financials, earnings, analyst estimates, segment KPIs, ETF constituents, and more — for public companies and instruments.
The model decides which fields to fetch based on your prompt, so a single call can return valuation, earnings, and context together.
**Highlights:** * **Quotes and pricing**: Near-real-time prices, OHLCV ranges, pre-market and after-hours data * **Financials**: Income statement, balance sheet, cash flow (quarterly and annual), key ratios * **Earnings**: Last call transcript, filings, beat/miss history, guidance * **Coverage and market activity**: Analyst estimates, top gainers/losers, ownership and corporate actions * **Recommended configurations**: Presets for live quotes, single-company historical lookups, and multi-step cross-company research Start here: [Finance
Search](https://docs.perplexity.ai/docs/agent-api/tools/finance-search.md) **April 2026** **Agent API: New Third-Party Models** The Agent API now supports Claude Opus 4.7, GPT-5.5, and Grok 4.20 Reasoning — extending model choice for tool-calling, structured outputs, and fallback chains.
See the full list in the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**API Key Management: Security Upgrade** We've upgraded API key management with a one-time reveal model: full token values are now returned **only at the moment of creation** and cannot be retrieved again from the console or any endpoint.
This significantly reduces the blast radius of credential exposure and aligns with industry best practices.
Always set a descriptive `token_name` so keys remain identifiable after creation, and rotate regularly.
Start here: [API Key Management](https://docs.perplexity.ai/docs/admin/api-key-management.md) **New Integration: n8n** n8n now ships a native Perplexity node with full API coverage — Chat Completions, Agent, Search, and Embeddings — all configurable from the visual canvas.
Models load dynamically from the API, so the dropdown always reflects the latest options.
Start here: [n8n Integration Guide](https://docs.perplexity.ai/docs/getting-started/integrations/n8n.md) **New Integration: OpenClaw** OpenClaw, the open-source terminal AI agent, now supports Perplexity Search API as a native web search provider.
Configure your API key once and get structured search results (`title`, `url`, `snippet`) directly inside your terminal workflows.
Start here: [OpenClaw Integration Guide](https://docs.perplexity.ai/docs/getting-started/integrations/openclaw.md) **API Credits now available through the AWS Marketplace** The Perplexity API Platform is now available as a SaaS listing on AWS Marketplace.
Purchase API credits through your AWS account for consolidated billing, simplified procurement, and no separate vendor relationship.
Start here: [AWS Marketplace](https://docs.perplexity.ai/docs/resources/aws-marketplace.md) **`/v1/models` Endpoint** A new `GET /v1/models` endpoint lists all available Agent API models in OpenAI-compatible format.
Send your API key to list models.
**March 2026** **Agent API: New Third-Party Models** The Agent API now supports additional third-party models including GPT-5.4, NVIDIA Nemotron, Claude Sonnet 4.6, and Gemini 3.1 Pro Preview — giving you more flexibility for tool-calling, structured outputs, and model fallback chains.
**Model Deprecations: Gemini 2.5 Flash & Gemini 2.5 Pro** As of March 20, 2026, `google/gemini-2.5-flash` has been deprecated and removed from the API.
`google/gemini-2.5-pro` followed on April 1, along with `google/gemini-3-pro-preview`.
If you were using these models, we recommend switching to newer alternatives available in the [Agent API Models reference](https://docs.perplexity.ai/docs/agent-api/models.md).
**Agent API Endpoint: `/v1/agent`** The canonical Agent API endpoint is now `/v1/agent`.
The previous `/v1/responses` path continues to work as an alias for OpenAI compatibility, no migration is required.
**February 2026** **Agent API: Now Available** We're excited to announce the general availability of the **Agent API**!
Build autonomous agents with production-ready guidance on model behavior, output controls, and OpenAI-compatibility patterns to seamlessly integrate with your existing systems.
Start here: [Agent API Quickstart](https://docs.perplexity.ai/docs/agent-api/quickstart.md) **Embeddings API: Now Available** We're thrilled to launch the **Embeddings API** with comprehensive guides for standard and contextualized embeddings, plus best practices for semantic search and retrieval workflows.
Start here: [Embeddings API Quickstart](https://docs.perplexity.ai/docs/embeddings/quickstart.md) **December 2025** **Model Deprecation: `sonar-reasoning` Removed** As of December 15, 2025, the `sonar-reasoning` model has been deprecated and removed from the API.
If you were using this model, we recommend migrating to `sonar-reasoning-pro` for enhanced multi-step reasoning capabilities with web search.
**New: Media Classifier for Intelligent Visual Content** We're excited to introduce the **Media Classifier** — an intelligent system that automatically detects when your queries would benefit from visual content and includes relevant images or videos in responses.
**Key capabilities:** * **Automatic detection**: Analyzes queries to identify when visual content adds value * **Smart media selection**: Intelligently chooses between images, videos, or both based on query type * **Context-aware**: Perfect for educational content, geographic queries, processes, and demonstrations * **Configurable control**: Enable/disable and override media types as needed Available exclusively with `sonar-pro`, the Media Classifier enhances responses for visual concepts, locations, step-by-step processes, and educational content.
**Search API Enhancements** We've made several improvements to the Search API: * **New `max_tokens` parameter**: Control the maximum tokens extracted per page in search results.
This gives you finer control over response size and costs.
[Learn more →](https://docs.perplexity.ai/docs/search/quickstart.md) * **`last_updated_filter` support**: Filter search results by when content was last updated, in addition to publication date.
Perfect for finding the most current information.
[Learn more →](https://docs.perplexity.ai/docs/search/filters/date-time-filters.md) * **Vercel AI SDK Support**: The Search API is now compatible with the Vercel AI SDK, allowing you to build with Perplexity in a framework-agnostic way.
[Learn more →](https://ai-sdk.dev/tools-registry/perplexity-search) **Ecosystem & Community** New community showcase: [**Perplexity Client**](https://docs.perplexity.ai/docs/cookbook/showcase/perplexity-client.md) — An Electron-based desktop application with advanced API parameter controls, custom spaces, and API debugging mode.
Built by the community for developers who want fine-grained control over their Sonar interactions.
**November 2025** **Pro Search: Now Generally Available** We're excited to announce the general availability of **Pro Search** for Sonar Pro!
Pro Search enhances your queries with automated tool usage, enabling multi-step reasoning through intelligent tool orchestration.
**Key capabilities:** * **Multi-step reasoning**: The model automatically performs multiple web searches and fetches URL content to answer complex queries * **Real-time thought streaming**: Watch the model's reasoning process as it works through your question * **Automatic classification**: Use `search_type: "auto"` to let the system intelligently route queries based on complexity * **Built-in tools**: Access `web_search` and `fetch_url_content` tools that the model uses automatically **MCP Server: One-Click Installation** The [Perplexity MCP
Server](https://docs.perplexity.ai/docs/getting-started/integrations/mcp-server.md) now supports **one-click installation** for popular AI development environments: * **Cursor**: Click to auto-configure the Perplexity MCP server * **VS Code**: One-click setup via the VS Code MCP extension * **Claude Desktop & Claude Code**: Easy JSON configuration The MCP server provides four powerful tools: `perplexity_search`, `perplexity_ask`, `perplexity_research`, and `perplexity_reason` — enabling AI assistants to access Perplexity's search and reasoning capabilities directly.
**October 2025** **Official Perplexity SDKs** We're thrilled to announce the official **Perplexity SDKs** for Python and Typescript!
These SDKs provide convenient, type-safe access to all Perplexity APIs with both synchronous and asynchronous clients.
**Installation:** ```bash theme={null} # Python pip install perplexityai # Typescript npm install @perplexity-ai/perplexity_ai ``` **Features:** * Full type definitions for all request parameters and response fields * Support for Sonar and Search APIs * Streaming support with async iterators * Automatic environment variable handling for API keys Get started with our [SDK Quickstart Guide](https://docs.perplexity.ai/docs/sdk/overview.md).
**Interactive Search API Playground** Test Search API queries and parameters in real time with our new [Interactive Playground](https://console.perplexity.ai) — **no API key required** to get started.
Experiment with filtering options, see response structures, and refine your queries before implementing them in code.
**New Search API Capabilities** * **`language_preference`**: Specify preferred languages for search results (available for `sonar` and `sonar-pro`) * **`search_domain_filter`**: Filter results to specific domains for more targeted searches * **Date/time filters**: Enhanced control over result freshness with publication and update filters **Ecosystem & Community** New community showcase: [**StarPlex**](https://docs.perplexity.ai/docs/cookbook/showcase/starplex.md) — An AI-powered startup intelligence platform featuring an interactive 3D globe interface.
Built with Sonar Pro, it helps entrepreneurs validate business ideas by mapping competitors, VCs, and market opportunities worldwide.
Featured at recent hackathon events!
**September 2025** **New: File Attachments Support** You can now upload and analyze documents in multiple formats using Sonar models!
This powerful new feature supports PDF, DOC, DOCX, TXT, and RTF files, allowing you to ask questions, extract information, and get summaries from your documents.
**Key capabilities:** * **Document Analysis**: Ask questions about document content and get detailed answers * **Content Extraction**: Pull out key information, data points, and insights * **Multi-format Support**: Work with PDF, Word documents, text files, and Rich Text Format * **Large Document Handling**: Process lengthy documents efficiently * **Multi-language Support**: Analyze documents in various languages Upload documents either via publicly accessible URLs using the `file_url` content type, similar to our existing image upload functionality.
**September 2025** **New: Search-only API** Introducing our standalone Search API that provides direct access to search results without LLM processing!
This new endpoint gives you raw, ranked search results from Perplexity's continuously refreshed index.
**Perfect for:** * Building custom search experiences * Integrating search results into your own applications * Creating specialized workflows that need search data without AI responses * Applications requiring just the search functionality **Key features:** * Direct access to Perplexity's search index * All existing search filters and controls * Faster responses since no LLM processing is involved * Same powerful filtering options (domain, date range, academic sources, etc.) This complements our existing chat completions API and gives developers more flexibility in how they use Perplexity's
search capabilities.
Learn more in our [Search API documentation](https://docs.perplexity.ai/docs/search/quickstart.md).
**September 2025** **New: API Key Rotation Mechanism** We've introduced a comprehensive API key rotation system to enhance security and simplify key management for your applications.
**Key features:** * **Seamless Rotation**: Replace API keys without service interruption * **Automated Workflows**: Set up automatic key rotation schedules * **Enhanced Security**: Regularly refresh keys to minimize security risks * **Audit Trail**: Track key usage and rotation history * **Zero Downtime**: Smooth transitions between old and new keys **How it works:** 1.
Generate a new API key while keeping the old one active 2.
Update your applications to use the new key 3.
Deactivate the old key once migration is complete This is particularly valuable for production environments where continuous availability is critical, and for organizations with strict security compliance requirements.
**Best practices:** * Rotate keys every 30-90 days depending on your security requirements * Use environment variables to manage keys in your applications * Test key rotation in staging environments first * Monitor key usage to ensure successful transitions Access key rotation features through your [API Portal](https://console.perplexity.ai).
**August 2025** **API model deprecation notice** Please note that as of August 1, 2025, R1-1776 will be removed from the available models.
R1 has been a popular option for a while, but it hasn't kept pace with recent improvements and lacks support for newer features.
To reduce engineering overhead and make room for more capable models, we're retiring it from the API.
If you liked R1's strengths, we recommend switching to `Sonar Pro Reasoning`.
It offers similar behavior with stronger overall performance.
**July 2025** **New: Detailed Cost Information in API Responses** The API response JSON now includes detailed cost information for each request.
You'll now see a new structure like this in your response: ```json theme={null} "usage": { "prompt_tokens": 8, "completion_tokens": 439, "total_tokens": 447, "search_context_size": "low", "cost": { "input_tokens_cost": 2.4e-05, "output_tokens_cost": 0.006585, "request_cost": 0.006, "total_cost": 0.012609 } } ``` **What's included:** * `input_tokens_cost`: Cost attributed to input tokens * `output_tokens_cost`: Cost attributed to output tokens * `request_cost`: Fixed cost per request * `total_cost`: The total cost for this API call This update enables easier tracking of usage and billing
directly from each API response, giving you complete transparency into the costs associated with each request.
**July 2025** **New: SEC Filings Filter for Financial Research** We're excited to announce the release of our new SEC filings filter feature, allowing you to search specifically within SEC regulatory documents and filings.
By setting `search_domain: "sec"` in your API requests, you can now focus your searches on official SEC documents, including 10-K reports, 10-Q quarterly reports, 8-K current reports, and other regulatory filings.
This feature is particularly valuable for: * Financial analysts researching company fundamentals * Investment professionals conducting due diligence * Compliance officers tracking regulatory changes * Anyone requiring authoritative financial information directly from official sources The SEC filter works seamlessly with other search parameters like date filters and search context size, giving you precise control over your financial research queries.
**Example:** ```bash theme={null} curl --request POST \ --url https://api.perplexity.ai/v1/sonar \ --header 'accept: application/json' \ --header "authorization: Bearer $PERPLEXITY_API_KEY" \ --header 'content-type: application/json' \ --data '{ "model": "sonar-pro", "messages": [{"role": "user", "content": "What was Apple'\''s revenue growth in their latest quarterly report?"}], "stream": false, "search_domain": "sec", "web_search_options": {"search_context_size": "medium"} }' | jq ``` For detailed documentation and implementation examples, please see our [SEC
Guide](https://docs.perplexity.ai/guides/sec-guide.md).
**June 2025** **Enhanced: Date Range Filtering with Latest Updated Field** We've enhanced our date range filtering capabilities with new fields that give you even more control over search results based on content freshness and updates.
**New fields available:** * `latest_updated`: Filter results based on when the webpage was last modified or updated * `published_after`: Filter by original publication date (existing) * `published_before`: Filter by original publication date (existing) The `latest_updated` field is particularly useful for: * Finding the most current version of frequently updated content * Ensuring you're working with the latest data from news sites, blogs, and documentation * Tracking changes and updates to specific web resources over time **Example:** ```bash theme={null} curl --request POST \ --url
https://api.perplexity.ai/v1/sonar \ --header 'accept: application/json' \ --header "authorization: Bearer $PERPLEXITY_API_KEY" \ --header 'content-type: application/json' \ --data '{ "model": "sonar-pro", "messages": [{"role": "user", "content": "What are the latest developments in AI research?"}], "stream": false, "web_search_options": { "latest_updated": "2025-06-01", "search_context_size": "medium" } }' ``` For comprehensive documentation and more examples, please see our [Date Range Filter Guide](https://docs.perplexity.ai/guides/date-range-filter-guide.md).
**June 2025** **New: Academic Filter for Scholarly Research** We're excited to announce the release of our new academic filter feature, allowing you to tailor your searches specifically to academic and scholarly sources.
By setting `search_mode: "academic"` in your API requests, you can now prioritize results from peer-reviewed papers, journal articles, and research publications.
This feature is particularly valuable for: * Students and researchers working on academic papers * Professionals requiring scientifically accurate information * Anyone seeking research-based answers instead of general web content The academic filter works seamlessly with other search parameters like `search_context_size` and date filters, giving you precise control over your research queries.
**Example:** ```bash theme={null} curl --request POST \ --url https://api.perplexity.ai/v1/sonar \ --header 'accept: application/json' \ --header "authorization: Bearer $PERPLEXITY_API_KEY" \ --header 'content-type: application/json' \ --data '{ "model": "sonar-pro", "messages": [{"role": "user", "content": "What is the scientific name of the lions mane mushroom?"}], "stream": false, "search_mode": "academic", "web_search_options": {"search_context_size": "low"} }' ``` For detailed documentation and implementation examples, please see our [Academic Filter
Guide](https://docs.perplexity.ai/guides/academic-filter-guide.md).
**May 2025** **New: Reasoning Effort Parameter for Sonar Deep Research** We're excited to announce our new reasoning effort feature for sonar-deep-research.
This lets you control how much computational effort the AI dedicates to each query.
You can choose from "low", "medium", or "high" to get faster, simpler answers or deeper, more thorough responses.
This feature has a direct impact on the amount of reasoning tokens consumed for each query, giving you the ability to control costs while balancing between speed and thoroughness.
**Options:** * `"low"`: Faster, simpler answers with reduced token usage * `"medium"`: Balanced approach (default) * `"high"`: Deeper, more thorough responses with increased token usage **Example:** ```bash theme={null} curl --request POST \ --url https://api.perplexity.ai/v1/sonar \ --header 'accept: application/json' \ --header "authorization: Bearer $PERPLEXITY_API_KEY" \ --header 'content-type: application/json' \ --data '{ "model": "sonar-deep-research", "messages": [{"role": "user", "content": "What should I know before markets open today?"}], "stream": true, "reasoning_effort": "low" }'
``` **May 2025** **New: Asynchronous API for Sonar Deep Research** We're excited to announce the addition of an asynchronous API for Sonar Deep Research, designed specifically for research-intensive tasks that may take longer to process.
This new API allows you to submit requests and retrieve results later, making it ideal for complex research queries that require extensive processing time.
The asynchronous API endpoints include: 1.
`GET https://api.perplexity.ai/v1/async/sonar` - Lists all asynchronous chat completion requests for the authenticated user 2.
`POST https://api.perplexity.ai/v1/async/sonar` - Creates an asynchronous chat completion job 3.
`GET https://api.perplexity.ai/v1/async/sonar/{request_id}` - Retrieves the status and result of a specific asynchronous chat completion job **Note:** Async requests have a time-to-live (TTL) of 7 days.
After this period, the request and its results will no longer be accessible.
**May 2025** **Enhanced API Responses with Search Results** We've improved our API responses to give you more visibility into search data by adding a new `search_results` field to the JSON response object.
This enhancement provides direct access to the search results used by our models, giving you more transparency and control over the information being used to generate responses.
The `search_results` field includes: * `title`: The title of the search result page * `url`: The URL of the search result * `date`: The publication date of the content **Example:** ```json theme={null} "search_results": [ { "title": "Understanding Large Language Models", "url": "https://example.com/llm-article", "date": "2023-12-25" }, { "title": "Advances in AI Research", "url": "https://example.com/ai-research", "date": "2024-03-15" } ] ``` This update makes it easier to: * Verify the sources used in generating responses * Create custom citation formats for your applications * Filter or
prioritize certain sources based on your needs **Update: The `citations` field has been fully deprecated and removed.** All applications should now use the `search_results` field, which provides more detailed information including titles, URLs, and publication dates.
The `search_results` field is available across all our search-enabled models and offers enhanced source tracking capabilities.
**April 2025** **New API Portal for Organization Management** We are excited to announce the release of our new API portal, designed to help you better manage your organization and API usage.
With this portal, you can: * Organize and manage your API keys more effectively.
* Gain insights into your API usage and team activity.
* Streamline collaboration within your organization.
Check it out here:\ [https://console.perplexity.ai](https://console.perplexity.ai) **April 2025** **New: Location filtering in search** Looking to narrow down your search results based on users' locations?\ We now support user location filtering, allowing you to retrieve results only from a particular user location.
Check out the [guide](https://docs.perplexity.ai/guides/user-location-filter-guide.md).
**April 2025** **Image uploads now available for all users!** You can now upload images to Sonar and use them as part of your multimodal search experience.\ Give it a try by following our image upload guide:\ [https://docs.perplexity.ai/guides/image-attachments](https://docs.perplexity.ai/guides/image-attachments.md) **April 2025** **New: Date range filtering in search** Looking to narrow down your search results to specific dates?\ We now support date range filtering, allowing you to retrieve results only from a particular timeframe.
Check out the guide:\ [https://docs.perplexity.ai/guides/date-range-filter-guide](https://docs.perplexity.ai/guides/date-range-filter-guide.md) **April 2025** **Clarified: Search context pricing update** We've fully transitioned to our new pricing model: citation tokens are no longer charged.\ If you were already using the `search_context_size` parameter, you've been on this model already.
This change makes pricing simpler and cheaper for everyone — with no downside.
View the updated pricing:\ [https://docs.perplexity.ai/guides/pricing](https://docs.perplexity.ai/guides/pricing.md) **April 2025** **All features now available to everyone** We've removed all feature gating based on tiered spending.
These were previously only available to users of Tier 3 and above.
That means **every user now has access to all API capabilities**, regardless of usage volume or spend.
Rate limits are still applicable.\ Whether you're just getting started or scaling up, you get the full power of Sonar out of the box.
**March 2025** **Structured Outputs Available for All Users** We're excited to announce that structured outputs are now available to all Perplexity API users, regardless of tier level.
Based on valuable feedback from our developer community, we've removed the previous Tier 3 requirement for this feature.
**What's available now:** * JSON structured outputs are supported across all models This change allows developers to create more reliable and consistent applications from day one.
We believe in empowering our community with the tools they need to succeed, and we're committed to continuing to improve accessibility to our advanced features.
Thank you for your feedback—it helps us make Perplexity API better for everyone.
**March 2025** **Improved Sonar Models: New Search Modes** We're excited to announce significant improvements to our Sonar models that deliver superior performance at lower costs.
Our latest benchmark testing confirms that Sonar and Sonar Pro now outperform leading competitors while maintaining more affordable pricing.
Key updates include: * **Three new search modes** across most Sonar models: * High: Maximum depth for complex queries * Medium: Balanced approach for moderate complexity * Low: Cost-efficient for straightforward queries (equivalent to current pricing) * **Simplified billing structure**: * Transparent pricing for input/output tokens * No charges for citation tokens in responses (except for Sonar Deep Research) The current billing structure will be supported as the default option for 30 days (until April 18, 2025).
During this period, the new search modes will be available as opt-in features.
**Important Note:** After April 18, 2025, Sonar Pro and Sonar Reasoning Pro will not return Citation tokens or number of search results in the usage field in the API response.
**January 2025** **API model deprecation notice** Please note that as of February 22, 2025, several models and model name aliases will no longer be accessible.
The following model names will no longer be available via API: `llama-3.1-sonar-small-128k-online` `llama-3.1-sonar-large-128k-online` `llama-3.1-sonar-huge-128k-online` We recommend updating your applications to use our recently released Sonar or Sonar Pro models – you can learn more about them here.
Thank you for being a Perplexity API user.
**January 2025** **Build with Perplexity's new APIs** We are expanding API offerings with the most efficient and cost-effective search solutions available: **Sonar** and **Sonar Pro**.
**Sonar** gives you fast, straightforward answers **Sonar Pro** tackles complex questions that need deeper research and provides more sources Both models offer built-in citations, automated scaling of rate limits, and public access to advanced features like structured outputs and search domain filters.
And don't worry, we never train on your data.
Your information stays yours.
You can learn more about our new APIs here - [https://docs.perplexity.ai](https://docs.perplexity.ai) **November 2024** **Citations Public Release and Increased Default Rate Limits** We are excited to announce the public availability of citations in the Perplexity API.
In addition, we have also increased our default rate limit for the sonar online models to 50 requests/min for all users.
Effective immediately, all API users will see citations returned as part of their requests by default.
This is not a breaking change.
The `return_citations` parameter will no longer have any effect.
For bug reports or enterprise inquiries, please reach out to our team at [api@perplexity.ai](mailto:api@perplexity.ai) **July 2024** **Introducing New and Improved Sonar Models** We are excited to announce the launch of our latest Perplexity Sonar models: **Online Models** - `llama-3.1-sonar-small-128k-online` `llama-3.1-sonar-large-128k-online` **Chat Models** - `llama-3.1-sonar-small-128k-chat` `llama-3.1-sonar-large-128k-chat` These new additions surpass the performance of the previous iteration.
For detailed information on our supported models, please visit our model card documentation.
**\[Action Required]** Model Deprecation Notice Please note that several models will no longer be accessible effective 8/12/2024.
We recommend updating your applications to use models in the Llama-3.1 family immediately.
The following model names will no longer be available via API - `llama-3-sonar-small-32k-online` `llama-3-sonar-large-32k-online` `llama-3-sonar-small-32k-chat` `llama-3-sonar-large-32k-chat` `llama-3-8b-instruct` `llama-3-70b-instruct` `mistral-7b-instruct` `mixtral-8x7b-instruct` We recommend switching to models in the Llama-3.1 family: **Online Models** - `llama-3.1-sonar-small-128k-online` `llama-3.1-sonar-large-128k-online` **Chat Models** - `llama-3.1-sonar-small-128k-chat` `llama-3.1-sonar-large-128k-chat` **Instruct Models** - `llama-3.1-70b-instruct` `llama-3.1-8b-instruct` If you
have any questions, please email [support@perplexity.ai](mailto:support@perplexity.ai).
Thank you for being a Perplexity API user.
Stay curious, Team Perplexity *** **April 2024** **Model Deprecation Notice** Please note that as of May 14, several models and model name aliases will no longer be accessible.
We recommend updating your applications to use models in the Llama-3 family immediately.
The following model names will no longer be available via API: `codellama-70b-instruct` `mistral-7b-instruct` `mixtral-8x22b-instruct` `pplx-7b-chat` `pplx-7b-online`
