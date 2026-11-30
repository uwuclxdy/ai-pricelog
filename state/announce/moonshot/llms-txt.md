# Kimi API Platform > Kimi K3.1 Pro is our flagship model for long-horizon coding and end-to-end knowledge work, with a 1M-token context window and industry-leading intelligence.
The Kimi API Platform provides a range of large language model APIs with long context, multimodal understanding, and Tool Calling.
- [Quickstart](https://platform.kimi.ai/docs/get-your-api-key.md): Create an API Key and complete your first Kimi API call.
- [Features overview](https://platform.kimi.ai/docs/features.md): Explore Kimi Open Platform capabilities for model inference, tool calling, integrations, and operations, with links to the relevant guides.
- [Kimi K3.1 Pro](https://platform.kimi.ai/docs/guide/kimi-k3-1-pro-quickstart.md): Get started with the Kimi K3.1 Pro API: reasoning effort, streaming, vision input, tool calling, and a 1M-token context window.
- [Kimi K3](https://platform.kimi.ai/docs/guide/kimi-k3-quickstart.md): Explore Kimi K3 for long-horizon coding, knowledge work, deep reasoning, visual understanding, and a 1M-token context window.
- [Model List](https://platform.kimi.ai/docs/models.md): Review currently available Kimi multimodal and coding models, plus migration guidance for discontinued models.
- [Thinking Models](https://platform.kimi.ai/docs/guide/use-thinking-models.md): Understand Kimi thinking modes, model selection, `reasoning_content`, multi-turn retention, tool calling, and reasoning-token billing.
- [Reasoning Effort](https://platform.kimi.ai/docs/guide/use-reasoning-effort.md): Use `reasoning_effort` values `low`, `high`, and `max` to balance Kimi K3.1 Pro reasoning depth, latency, and token usage.
- [Set Parameters for Multi-turn Chat](https://platform.kimi.ai/docs/guide/engage-in-multi-turn-conversations-using-kimi-api.md): Maintain message history, control context length, and construct multi-turn conversations with the stateless Kimi API.
- [Use the Streaming Feature of the Kimi API](https://platform.kimi.ai/docs/guide/utilize-the-streaming-output-feature-of-kimi-api.md): Use Kimi API server-sent events to reduce time to first token, parse incremental output, and capture final usage data.
- [Use Kimi API's JSON Mode](https://platform.kimi.ai/docs/guide/use-json-mode-feature-of-kimi-api.md): Enable Kimi API JSON Mode with `response_format` and safely prompt for, receive, and parse structured JSON output.
- [Use Kimi API's Partial Mode](https://platform.kimi.ai/docs/guide/use-partial-mode-feature-of-kimi-api.md): Use Kimi API Partial Mode to continue supplied text, fix reply openings, resume truncated output, or preserve role consistency.
- [Configure Kimi Vision Models](https://platform.kimi.ai/docs/guide/use-kimi-vision-model.md): Build image and video inputs for Kimi multimodal models using base64, URLs, file uploads, and multi-image conversations.
- [Best Practices for context caching](https://platform.kimi.ai/docs/guide/context-caching.md): Learn when to use Kimi API context caching and what it costs, improve cache hit rates, choose between the 5m and 1h TTL options, and inspect cache usage.
- [Dynamically Loaded Tools](https://platform.kimi.ai/docs/guide/use-dynamic-tool-loading.md): Append tool definitions to Kimi conversations on demand to reduce token usage, improve tool selection, and preserve prefix caching.
- [Use Kimi API for Tool Calls](https://platform.kimi.ai/docs/guide/use-kimi-api-to-complete-tool-calls.md): Define, register, and execute Kimi API `tool_calls`, return tool results across turns, and review streaming entry points and common pitfalls.
- [Best Practices for Web Search](https://platform.kimi.ai/docs/guide/best-practices-for-web-search.md): Choose the right search API for the job, control costs, write effective queries, and configure parameters to improve web search result quality.
- [How to Use Official Tools in Kimi API](https://platform.kimi.ai/docs/guide/use-official-tools.md): Review the official tools available on Kimi Open Platform and learn how to configure and call them through the Chat Completions API.
- [Tool Choice](https://platform.kimi.ai/docs/guide/use-tool-choice.md): Use `tool_choice` to let Kimi select tools automatically, require a tool call, forbid tools, or force a specific function.
- [Kimi K3 API Tool Calling Best Practices](https://platform.kimi.ai/docs/guide/kimi-k3-tool-calling-best-practice.md): When your agent has a large tool inventory, combine dynamic loading, tool_choice, and reasoning effort in the tool-calling flow.
- [Use response_format to control model output format](https://platform.kimi.ai/docs/guide/response_format.md): Use `response_format` for JSON Mode or Structured Output and handle schema, structure, and Partial Mode constraints.
- [Automatic Reconnection on Disconnect](https://platform.kimi.ai/docs/guide/auto-reconnect.md): Implement automatic reconnection for Kimi API streaming requests and use Partial Mode to continue generation after an interruption.
- [Use Kimi API for File-Based Q&A](https://platform.kimi.ai/docs/guide/use-kimi-api-for-file-based-qa.md): Upload files, extract their contents, and add them to Kimi API conversations for single-file or multi-file question answering.
- [Using Batch API for Bulk Processing](https://platform.kimi.ai/docs/guide/use-batch-api.md): Upload JSONL requests, create and monitor Batch API jobs, and download results for large-scale asynchronous inference.
- [Use Kimi API Platform with Kimi Code CLI](https://platform.kimi.ai/docs/guide/kimi-code-cli.md): Connect, switch, and update Kimi Code CLI with a Kimi API Platform API Key.
- [Use Kimi K3.1 Pro in Codex](https://platform.kimi.ai/docs/guide/codex-kimi.md): Connect Codex directly to Kimi K3.1 Pro through the Kimi Responses API: set an API key, edit `~/.codex/config.toml`, and verify the connection in both Codex Desktop and the CLI.
- [Use Kimi in OpenClaw](https://platform.kimi.ai/docs/guide/use-kimi-in-openclaw.md): Build a cross-platform AI agent with OpenClaw and the Kimi API.
Install OpenClaw and configure your Kimi API key.
- [Use Kimi in Claude Code](https://platform.kimi.ai/docs/guide/claude-code-kimi.md): Learn how to integrate the Kimi API into Claude Code and verify your configuration.
- [Use Kimi Models in OpenCode](https://platform.kimi.ai/docs/guide/open-code.md): Install OpenCode, connect it to the Kimi Open Platform through built-in authentication, and use Kimi K3 with its thinking-effort variants.
- [Use Kimi K3 in Hermes Agent](https://platform.kimi.ai/docs/guide/use-kimi-in-hermes-agent.md): Install Hermes Agent, connect it to the Global Kimi Open Platform, and enable Kimi K3 text, image, and video understanding.
- [Configure ModelScope MCP Server in Playground](https://platform.kimi.ai/docs/guide/configure-the-modelscope-mcp-server.md): Sync and enable ModelScope-hosted MCP services in Kimi Playground so models can call your configured tools.
- [Debugging Tool](https://platform.kimi.ai/docs/guide/use-moonpalace.md): Install and use MoonPalace to debug Kimi API conversations, parameters, files, tool calls, and context caching across platforms.
- [Use Playground to Debug the Model](https://platform.kimi.ai/docs/guide/use-playground-to-debug-the-model.md): Compare models, tune parameters, test tool calls, and turn successful experiments into API requests with Kimi Playground.
- [Manage Your Organization with the Admin API](https://platform.kimi.ai/docs/guide/org-admin-api.md): Connect the Admin API to your existing systems to automate member onboarding and offboarding, project and access management, financial reconciliation, and security auditing.
- [Manage Your Organization in the Console](https://platform.kimi.ai/docs/guide/org-best-practice.md): Understand the hierarchy of organizations, projects, and API keys and the difference between v1 and v2 keys, and use the console to set project budgets and rate limits, manage members, configure IP whitelist access policies, and review organization and project consumption.
- [API Overview](https://platform.kimi.ai/docs/api/overview.md): Review Kimi API base URLs, authentication, request conventions, compatibility, and links to the main API endpoints.
- [Model Parameter Reference](https://platform.kimi.ai/docs/api/models-overview.md): Compare Chat Completions API parameter defaults and constraints for the K3 series, Kimi K2.7 Code, and Kimi K2.6.
- [Common Error Codes](https://platform.kimi.ai/docs/api/errors.md): Look up Kimi API HTTP status codes, error types, common causes, and recommended troubleshooting steps.
- [Chat Completions API](https://platform.kimi.ai/docs/api/chat.md): Create a chat completion: send messages to Kimi models and get replies, with streaming, tool calling, and vision input.
- [Responses API](https://platform.kimi.ai/docs/api/responses.md): Creates a model response.
Provide text or image inputs to generate text or JSON outputs.
Have the model call the function tools you define, or use server-side web search.
- [Messages API](https://platform.kimi.ai/docs/api/messages.md): Call Kimi models with an Anthropic Messages API compatible format, supporting streaming, tool use, image input, thinking, and structured output.
- [List Models](https://platform.kimi.ai/docs/api/list-models.md): List currently available models and their IDs.
- [Estimate Tokens](https://platform.kimi.ai/docs/api/estimate.md): Estimate the token count of your input before sending a request.
- [Check Balance](https://platform.kimi.ai/docs/api/balance.md): Check the available balance of the current account.
- [Verify Request Signature](https://platform.kimi.ai/docs/api/signatures-verify.md): Verify a request signature to prove that a request was handled by the Kimi API for the specified model, rather than routed elsewhere.
- [Web Search Basic](https://platform.kimi.ai/docs/api/tools-search.md): Run a web search via the /v1/tools/search endpoint and get structured search results.
- [Web Search Pro](https://platform.kimi.ai/docs/api/tools-search-pro.md): Run a web search via the /v1/tools/search_pro endpoint with site and time-range constraints, plus structured content chunks.
- [URL Fetch](https://platform.kimi.ai/docs/api/tools-fetch.md): Fetch the content of a URL via the /v1/tools/fetch endpoint and get the page title and body text in Markdown.
- [Upload File](https://platform.kimi.ai/docs/api/files-upload.md): Upload a file for text content extraction, image understanding, or video understanding.
Supports text-based formats such as pdf, doc, and txt.
- [List Files](https://platform.kimi.ai/docs/api/files-list.md): List the files uploaded to the current account.
- [Get File Information](https://platform.kimi.ai/docs/api/files-retrieve.md): Get metadata for a specific file.
- [Delete File](https://platform.kimi.ai/docs/api/files-delete.md): Delete a specific uploaded file.
- [Get File Content](https://platform.kimi.ai/docs/api/files-content.md): Retrieve the extracted content of a file uploaded with purpose file-extract, returned as Markdown-formatted text.
- [Create Batch](https://platform.kimi.ai/docs/api/batch-create.md): Create a batch job to process requests asynchronously at a lower price.
- [List Batches](https://platform.kimi.ai/docs/api/batch-list.md): List the batch jobs of the current account.
- [Retrieve Batch](https://platform.kimi.ai/docs/api/batch-retrieve.md): Get the details and progress of a specific batch job.
- [Cancel Batch](https://platform.kimi.ai/docs/api/batch-cancel.md): Cancel an in-progress batch job.
- [Admin API overview](https://platform.kimi.ai/docs/admin-api/overview.md): Manage organization members, invitations, and projects; look up, rename, and revoke inference API keys; and query billing, usage, and audit logs.
- [List daily bills](https://platform.kimi.ai/docs/admin-api/billing-daily-bills.md): Daily bills (one row per calendar day; project_id/key are filter dimensions; see nested model_details for model × token-type × key breakdown) with cursor pagination (`has_more`/`next`).
Amounts are in milli-cent; billing data for day T becomes available at 07:00 (UTC+8) on day T+1; earlier returns `… - [List product bills](https://platform.kimi.ai/docs/admin-api/billing-product-bills.md): Product-dimension bills (fees aggregated by model/business type) with cursor pagination (`has_more`/`next`).
Amounts are in milli-cent; data for day T becomes available at 07:00 (UTC+8) on day T+1.
- [List request details](https://platform.kimi.ai/docs/admin-api/billing-request-details.md): Per-request details for an organization over a time window (data for day T becomes available at 07:00 (UTC+8) on day T+1) with cursor pagination.
Amounts are in milli-cent; supports project_id/key filters.
- [List interrupted requests](https://platform.kimi.ai/docs/admin-api/billing-interrupted-requests.md): Incremental feed of requests the client disconnected from (`finish_reason = 'client_disconnected'`), ordered by ingestion time and queryable in near real time — well suited for incremental polling (no `data_not_ready` gate).
- [Get account balance](https://platform.kimi.ai/docs/admin-api/billing-account.md): Get organization account balance - [List audit log events](https://platform.kimi.ai/docs/admin-api/audit-logs.md): Queries audit events in the organization (console management operations, login events, and Admin API operations), newest first, with cursor pagination.
- [Get usage aggregation](https://platform.kimi.ai/docs/admin-api/usage.md): Get usage aggregation - [Get organization info](https://platform.kimi.ai/docs/admin-api/organization.md): Get organization info - [List members](https://platform.kimi.ai/docs/admin-api/members.md): List organization members - [Get member](https://platform.kimi.ai/docs/admin-api/member.md): Get organization member - [Update member role](https://platform.kimi.ai/docs/admin-api/member-update-role.md): Updates a member's role.
Demoting an admin to member requires at least one other admin in the organization, otherwise `400 last_admin_protected` is returned.
- [Remove member](https://platform.kimi.ai/docs/admin-api/member-remove.md): Removes a member from the organization.
The organization creator cannot be removed, and removing an admin requires at least one other admin in the organization, otherwise `400 last_admin_protected` is returned.
Repeating the removal returns `404 member_not_found`.
- [List invitations](https://platform.kimi.ai/docs/admin-api/invites.md): List organization invitations - [Get invitation](https://platform.kimi.ai/docs/admin-api/invite.md): Get organization invitation - [Create invitation](https://platform.kimi.ai/docs/admin-api/invite-create.md): Creates an invitation.
The key owner must be an organization admin; the inviter is recorded as the key owner.
The invitee is masked in the response, same as the list endpoint.
- [List projects](https://platform.kimi.ai/docs/admin-api/projects.md): List organization projects - [Get project](https://platform.kimi.ai/docs/admin-api/project.md): Get organization project - [Create project](https://platform.kimi.ai/docs/admin-api/project-create.md): Creates a project.
The name allows 1-20 non-space characters and the description up to 50 characters.
- [Update project](https://platform.kimi.ai/docs/admin-api/project-update.md): Updates project name and/or description; at least one field is required.
- [Archive project](https://platform.kimi.ai/docs/admin-api/project-archive.md): Archives a project.
Archiving is idempotent: re-archiving an already archived project succeeds and returns the current state, without refreshing `archived_at` or producing another audit event.
- [List project members](https://platform.kimi.ai/docs/admin-api/project-members.md): List project members - [Add project member](https://platform.kimi.ai/docs/admin-api/project-member-add.md): Adds an organization member to a project (upsert semantics): adds the member if absent, or updates the existing member's role.
The `uid` must already be an organization member.
Repeating the same request does not create a duplicate membership.
- [Update project member role](https://platform.kimi.ai/docs/admin-api/project-member-update-role.md): Updates a project member's role.
- [Remove project member](https://platform.kimi.ai/docs/admin-api/project-member-remove.md): Removes a member from the project.
Repeating the removal returns `404 member_not_found`.
- [List project API keys](https://platform.kimi.ai/docs/admin-api/project-api-keys.md): List project API keys (metadata only; secrets are never returned) - [Get API key metadata](https://platform.kimi.ai/docs/admin-api/api-key.md): Get API key metadata - [Rename API key](https://platform.kimi.ai/docs/admin-api/api-key-rename.md): Renames an inference API key.
The key must belong to the project and to the authenticated organization.
The name allows 1-30 UTF-8 characters.
The secret is never returned.
- [Revoke API key](https://platform.kimi.ai/docs/admin-api/api-key-revoke.md): Revokes (soft-deletes) an inference API key.
Revocation is not immediate and can be delayed by caches.
Repeating the revoke returns `404 key_not_found`.
- [Get organization rate limits](https://platform.kimi.ai/docs/admin-api/rate-limits.md): Get organization rate limits - [List project model rate limits](https://platform.kimi.ai/docs/admin-api/project-model-limits.md): Returns all configured model rate limits for a project.
Unconfigured models are omitted.
- [Create project model rate limit](https://platform.kimi.ai/docs/admin-api/project-model-limit-create.md): Creates TPM, ITPM, RPM, and concurrency limits for a project and model.
- [Get project model rate limit](https://platform.kimi.ai/docs/admin-api/project-model-limit.md): Gets the current rate limit for a project and model; returns 404 if not configured.
- [Update project model rate limit](https://platform.kimi.ai/docs/admin-api/project-model-limit-update.md): Partially updates a project and model rate limit.
- [Delete project model rate limit](https://platform.kimi.ai/docs/admin-api/project-model-limit-delete.md): Deletes a project and model rate limit.
- [Get project spend limit](https://platform.kimi.ai/docs/admin-api/project-spend-limits.md): Project daily, monthly, and total cumulative consume limits in milli-cent.
- [Update project spend limit](https://platform.kimi.ai/docs/admin-api/project-spend-limits-update.md): Update project consume limits in milli-cent.
Each field has three semantics: omitted keeps the current value; `null` clears the limit (unlimited); a number sets a new limit.
- [Model Inference Pricing](https://platform.kimi.ai/docs/pricing/chat.md): Understand token billing, input and output charges, cache discounts, and pricing links for Kimi model inference.
- [BatchJob Pricing](https://platform.kimi.ai/docs/pricing/batch.md): Review Kimi BatchJob pricing for input, output, and cache-hit tokens, along with billing notes.
- [WebSearch Pricing](https://platform.kimi.ai/docs/pricing/websearch.md): Review pricing, billing units, and usage notes for the Kimi web-search and fetch tools.
- [Recharge and Rate Limiting](https://platform.kimi.ai/docs/pricing/limits.md): Review Kimi Open Platform recharge requirements, account tiers, RPM, TPM, and TPD limits, and options for requesting higher capacity.
- [Join the Kimi Developer Community](https://platform.kimi.ai/docs/api/join-the-community.md): Connect with Kimi developers on Discord and the developer forum.
- [Account and Billing](https://platform.kimi.ai/docs/guide/account-and-payments.md): Find answers about Kimi Open Platform recharge, balances, credits, invoices, billing, and organization verification.
- [Main Concepts](https://platform.kimi.ai/docs/introduction.md): Learn the core Kimi API concepts behind models, prompts, tokens, context windows, streaming, tool calling, and multimodal input.
- [Troubleshooting](https://platform.kimi.ai/docs/guide/troubleshooting.md): Troubleshoot common Kimi API issues involving accounts, billing, authentication, model parameters, output length, rate limits, and connectivity.
- [How to Fix Repeated Tool Calls](https://platform.kimi.ai/docs/guide/tool-call-repeat.md): Check the tool_calls message layout, detect repeated tool calls on the client side, and use system prompt reminders to stop the model from repeating the same tool call.
- [Compare with Other Kimi Products](https://platform.kimi.ai/docs/guide/product-plans.md): The Kimi API Open Platform uses pay-as-you-go billing with no subscription plan.
It is different from products such as Kimi Membership and Kimi Code — please distinguish between them.
- [What is Zero Data Retention (ZDR)?](https://platform.kimi.ai/docs/guide/zero-data-retention.md): Learn about Zero Data Retention (ZDR), the data protection mode available to enterprise customers on the Kimi Open Platform.
- [Compact Conversation History](https://platform.kimi.ai/docs/guide/compact-conversation-history.md): Summarize earlier conversation turns on the client and keep recent complete turns to reduce context length in subsequent requests.
- [Clear Old Tool Results](https://platform.kimi.ai/docs/guide/clear-old-tool-results.md): Replace old tool results in the message history with placeholders to reduce input token usage in subsequent requests; full results remain retrievable by record ID when needed.
- [Use a Flagship Model as an Advisor Tool](https://platform.kimi.ai/docs/guide/use-advisor-tool.md): Wrap a flagship model as a client-side advisor tool so a lightweight model can ask for guidance on complex debugging and design decisions during long-horizon tasks.
- [Programmatic Tool Calling](https://platform.kimi.ai/docs/guide/programmatic-tool-calling.md): Define a client-side code execution tool so the model can write Python code to batch function calls and aggregate results in an isolated container, reducing round trips and context length.
- [Ask questions about PDF content](https://platform.kimi.ai/docs/guide/ask-questions-about-pdf-content.md): Ask questions about PDF content with the Kimi API, with real run outputs.
- [AI-Readable Docs](https://platform.kimi.ai/docs/guide/ai-readable-docs.md): Provide the Kimi API Platform documentation to AI coding assistants, enterprise bots, or RAG systems through llms.txt, llms-full.txt, the OpenAPI schema, and per-page Markdown.
- [Best Practices for Prompts](https://platform.kimi.ai/docs/guide/prompt-best-practice.md): Write more reliable and controllable Kimi system and user prompts with clear instructions, examples, roles, and output constraints.
- [Best Practices for Benchmarking](https://platform.kimi.ai/docs/guide/benchmark-best-practice.md): Run reproducible Kimi model benchmarks with streaming requests, appropriate sampling, and retry strategies.
- [Using the Console for Batch Inference](https://platform.kimi.ai/docs/guide/use-batch-inference.md): Create, monitor, and download batch inference results from the Kimi Open Platform console without writing code.
- [Build an Agent with Kimi K3](https://platform.kimi.ai/docs/guide/use-kimi-k3-to-setup-agent.md): Build a runnable industry-research agent by combining Kimi K3, the official web-search tool, and a custom tool.
- [Manage Email and Google Sign-In](https://platform.kimi.ai/docs/guide/account-security-and-sign-in.md): Bind or update an email address, connect a Google account, and understand how sign-in methods affect your Kimi Platform account.
- [Terms of Service for Kimi OpenPlatform](https://platform.kimi.ai/docs/agreement/modeluse.md): Review the rules for accounts, API usage, billing, data, compliance, and the rights and obligations of Kimi Open Platform users.
- [Kimi OpenPlatform Privacy Policy](https://platform.kimi.ai/docs/agreement/userprivacy.md): Learn how Kimi Open Platform collects, uses, stores, shares, and protects personal information and how users can exercise their data rights.
- [Platform Changelog](https://platform.kimi.ai/docs/platform-changelog.md): Review historical Kimi Open Platform feature releases, model launches, product improvements, and issue fixes.
## OpenAPI Specs - [openapi](/docs/admin-api/openapi.yaml) - [openapi](/docs/openapi.json) ## Optional - [Playground](https://platform.kimi.ai/playground)
