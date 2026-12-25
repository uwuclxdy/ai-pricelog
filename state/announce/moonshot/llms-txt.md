# Kimi API Platform > Kimi K3.1 Pro is our flagship model for long-horizon coding and end-to-end knowledge work, with a 1M-token context window and industry-leading intelligence.
The Kimi API Platform provides a range of large language model APIs with long context, multimodal understanding, and Tool Calling.
- [Quickstart](https://platform.kimi.ai/docs/get-your-api-key.md): Create an API Key and complete your first Kimi API call.
- [Features overview](https://platform.kimi.ai/docs/features.md): Explore Kimi Open Platform capabilities across model inference, tool calling, integrations, and Hosted Agents, with links to the relevant guides.
- [Kimi K3.2 Flash](https://platform.kimi.ai/docs/guide/kimi-k3-2-flash-quickstart.md): Get started with the Kimi K3.2 Flash API: a fast, cost-efficient model for everyday work with reasoning effort, streaming, vision input, tool calling, and a 1M-token context window.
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
- [Kimi API Tool Calling Best Practices](https://platform.kimi.ai/docs/guide/tool-calling-best-practices.md): When your agent has a large tool inventory, combine dynamic loading, tool_choice, and reasoning effort in the tool-calling flow.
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
- [Manage Your Organization in the Console](https://platform.kimi.ai/docs/guide/org-best-practice.md): Understand the hierarchy of organizations, projects, and API keys and the difference between v1 and v2 keys, and use the console to set project budgets and rate limits, manage members, configure model access policies and IP whitelists, and review organization and project consumption.
- [Overview](https://platform.kimi.ai/docs/hosted-agents/overview.md): Learn how Kimi Hosted Agents works, including its managed runtime, core capabilities, official skills and plugins, enterprise security controls, and official agent design guides.
- [Quickstart](https://platform.kimi.ai/docs/hosted-agents/quickstart.md): Get started with Kimi Hosted Agents, a prebuilt, configurable hosted runtime for long-running and asynchronous agent tasks.
- [Using the Console](https://platform.kimi.ai/docs/hosted-agents/console.md): Use the Kimi Hosted Agents console to configure agents, triggers, skills, plugins, sessions, environments, vaults, memory stores, and files.
- [Manage Hosted Agents with kha CLI](https://platform.kimi.ai/docs/hosted-agents/kha.md): Create and configure agents, manage sessions, run tasks, and download artifacts in natural language from an AI coding assistant.
- [Migrate to Hosted Agents](https://platform.kimi.ai/docs/hosted-agents/migration.md): Migrate a self-built agent loop on the Model Inference API to Kimi Hosted Agents.
- [Create and Manage Agents](https://platform.kimi.ai/docs/hosted-agents/agents.md): Create, update, version, and archive configuration objects for Kimi Hosted Agents.
- [Permissions](https://platform.kimi.ai/docs/hosted-agents/permissions.md): Configure tool permissions for hosted agents to allow execution automatically or require client confirmation, and inspect per-call evaluation results.
- [Skills](https://platform.kimi.ai/docs/hosted-agents/skills.md): Attach versioned skill packages or discover skills from session repositories, and understand their lifecycle and duplicate-name rules.
- [Configure MCP Servers](https://platform.kimi.ai/docs/hosted-agents/mcp.md): Declare MCP servers on an agent and inject credentials via Vaults so hosted agents can call third-party MCP tools.
- [Plugins](https://platform.kimi.ai/docs/hosted-agents/plugins.md): Create, manage, and reference plugins: compare official and custom plugins, prepare plugin packages, publish versions, and configure plugins on agents.
- [Tools](https://platform.kimi.ai/docs/hosted-agents/tools.md): Explore built-in and custom tools, usage limits, and on-demand schema loading in Kimi Hosted Agents.
- [Execution Environments](https://platform.kimi.ai/docs/hosted-agents/environments.md): Configure preinstalled packages, network access policies, and setup scripts for cloud environments, and bind an environment by ID when creating a session.
- [Sandbox Reference](https://platform.kimi.ai/docs/hosted-agents/sandbox-reference.md): Operating system, preinstalled runtimes and tools, filesystem layout, access permissions, and network rules for Kimi Hosted Agents cloud sandboxes.
- [Self-Hosted Environments](https://platform.kimi.ai/docs/hosted-agents/self-hosted-environments.md): Run Kimi Hosted Agents sandbox tools on your own infrastructure using the Console and kha CLI.
- [Create a Session](https://platform.kimi.ai/docs/hosted-agents/sessions.md): Create a session to run an agent, bind the required execution environment and resources, and send the first message to start a task.
- [Manage Sessions](https://platform.kimi.ai/docs/hosted-agents/session-operations.md): Inspect and update sessions, cancel the current turn, and manage the session lifecycle.
- [Event Stream](https://platform.kimi.ai/docs/hosted-agents/event-stream.md): Subscribe to session and thread SSE event streams, read historical events, and resume receiving agent output after disconnects.
- [Project Webhooks](https://platform.kimi.ai/docs/hosted-agents/webhooks.md): Subscribe to resource changes in your project, verify event signatures, and process Webhook notifications reliably.
- [Vaults](https://platform.kimi.ai/docs/hosted-agents/vaults.md): Store third-party service credentials, bind vaults when creating sessions, and manage credential authorization, rotation, and archiving.
- [Mount GitHub Repositories](https://platform.kimi.ai/docs/hosted-agents/github.md): Mount public or private GitHub repositories when creating a session, select a branch or commit, and handle repository preparation errors.
- [Files](https://platform.kimi.ai/docs/hosted-agents/files.md): Upload files, attach them to sessions, and browse or download session files.
- [Memory](https://platform.kimi.ai/docs/hosted-agents/memory.md): Create cross-session memory stores, manage memory files, and inspect or restore content by version.
- [Dreams](https://platform.kimi.ai/docs/hosted-agents/dreams.md): Configure automatic consolidation conditions for memory stores, inspect run records, and verify or restore changes by file version.
- [Multi-Agent Orchestration](https://platform.kimi.ai/docs/hosted-agents/multiagent-orchestration.md): Configure task delegation across agents, run child threads within a single session, and observe multi-agent execution status and events.
- [Run Agents with Triggers](https://platform.kimi.ai/docs/hosted-agents/triggers.md): Run agents on a cron schedule or on demand, inspect run history, and manage trigger lifecycles.
- [Design a PPT Generation Agent](https://platform.kimi.ai/docs/hosted-agents/official-ppt-agent.md): Learn how the official PPT Assistant combines a model, system prompt, skills, and plugins, and how to build your own artifact-producing agent from that design.
- [Design a Financial Investment Analysis Agent](https://platform.kimi.ai/docs/hosted-agents/official-investment-research-agent.md): Explore the multi-agent architecture, routing rules, and research plugin configuration of the official Financial Investment Analysis Assistant, and learn how to build your own investment research agent.
- [FAQ](https://platform.kimi.ai/docs/hosted-agents/faq.md): Frequently asked questions about Kimi Hosted Agents: resource concepts, versioning and concurrency, session execution and recovery, files and memory stores, and console operations.
- [Changelog](https://platform.kimi.ai/docs/hosted-agents/changelog.md): Caller-visible changes to the Kimi Hosted Agents API, including new capabilities, behavior changes, and contract updates.
- [API Overview](https://platform.kimi.ai/docs/api/overview.md): Review Kimi API base URLs, authentication, request conventions, compatibility, and links to the main API endpoints.
- [Model Parameter Reference](https://platform.kimi.ai/docs/api/models-overview.md): Compare Chat Completions API parameter defaults and constraints for `kimi-k3`, `kimi-k3.1-pro`, `kimi-k3.2-flash`, and K2 series models.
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
- [List Agents](https://platform.kimi.ai/docs/api-reference/agents/list-agents.md): Returns the caller's Agents, newest first unless `order` is `created_at`.
Archived Agents are never listed.
- [Create an Agent](https://platform.kimi.ai/docs/api-reference/agents/create-an-agent.md): Creates an Agent and its first immutable version (`"1"`).
- [Get an Agent](https://platform.kimi.ai/docs/api-reference/agents/get-an-agent.md): Returns an Agent at its latest version.
Archived Agents remain readable.
- [Update an Agent](https://platform.kimi.ai/docs/api-reference/agents/update-an-agent.md): Changes the supplied fields and creates a new immutable Agent version.
- [Archive an Agent](https://platform.kimi.ai/docs/api-reference/agents/archive-an-agent.md): Archives the Agent.
Archived Agents remain readable but cannot be updated or used to start new Sessions.
Existing Sessions are unaffected.
- [List Agent Versions](https://platform.kimi.ai/docs/api-reference/agents/list-agent-versions.md): Returns the Agent's immutable versions, newest first.
Each item is the full configuration captured by that version.
- [List Artifacts](https://platform.kimi.ai/docs/api-reference/artifacts/list-artifacts.md): Returns the caller's Artifacts, most recently delivered first.
Each item is the Artifact's latest version.
Filter to one Session with `session_id`.
- [Get an Artifact](https://platform.kimi.ai/docs/api-reference/artifacts/get-an-artifact.md): Returns an Artifact's metadata for its latest version, or the exact version selected by `version`.
To download the same content, pass the returned version to `/content`; omitting it there selects the latest version again.
- [Delete an Artifact](https://platform.kimi.ai/docs/api-reference/artifacts/delete-an-artifact.md): Permanently deletes an Artifact and all of its versions.
Events that already reported the Artifact are not retracted.
- [Download Artifact content](https://platform.kimi.ai/docs/api-reference/artifacts/download-artifact-content.md): Downloads the Artifact's latest content, or the exact version selected by `version`.
- [List Artifact Versions](https://platform.kimi.ai/docs/api-reference/artifacts/list-artifact-versions.md): Returns the Artifact's versions, newest first.
Each item includes the metadata for that version.
Pass an item's `version` to `/content` to download its stored bytes.
- [List Environments](https://platform.kimi.ai/docs/api-reference/environments/list-environments.md): Returns the caller's Environments, newest first.
Archived Environments are excluded unless `include_archived` is true.
- [Create an Environment](https://platform.kimi.ai/docs/api-reference/environments/create-an-environment.md): Creates an Environment, freezes its config as immutable version `"1"`, and starts building it.
- [Get an Environment](https://platform.kimi.ai/docs/api-reference/environments/get-an-environment.md): Returns one Environment, including the build status of its latest version.
Archived Environments remain readable.
- [Delete an Environment](https://platform.kimi.ai/docs/api-reference/environments/delete-an-environment.md): Permanently deletes an archived Environment and all of its versions.
- [Update an Environment](https://platform.kimi.ai/docs/api-reference/environments/update-an-environment.md): Changes the supplied fields.
`null` values are rejected with 400 `invalid_parameter_error`, and an empty object or array clears a collection.
- [Archive an Environment](https://platform.kimi.ai/docs/api-reference/environments/archive-an-environment.md): Archives an Environment.
Archived Environments reject updates and cannot host new Sessions, but existing Sessions are unaffected.
- [List WorkItems](https://platform.kimi.ai/docs/api-reference/work-items/list-workitems.md): Lists the environment's WorkItems, newest first.
Terminal rows are kept as the audit trail and included unless `status` filters them out.
- [Poll and claim a WorkItem](https://platform.kimi.ai/docs/api-reference/work-items/poll-and-claim-a-workitem.md): Claims the environment's oldest pending WorkItem compatible with the worker's version for the caller.
The returned item is leased: acknowledge it with ack, renew it with heartbeats and release it with stop, always presenting the `generation` the poll returned.
With `block_ms` above zero the call lon… - [Get work queue statistics](https://platform.kimi.ai/docs/api-reference/work-items/get-work-queue-statistics.md): Returns queue statistics for the environment, computed over the live rows: `depth` counts items waiting to be claimed, `claimed` counts items under lease, `workers` counts distinct workers holding a lease, and `oldest_queued_at` is the enqueue time of the oldest waiting item (absent when none is wai… - [Get a WorkItem](https://platform.kimi.ai/docs/api-reference/work-items/get-a-workitem.md): Returns one WorkItem by ID.
Rows in any lifecycle status are returned, including terminal ones kept as the audit trail.
If the path environment is not the item's environment the call returns 404: the item is invisible to callers operating under another environment's path, and the response carries no… - [Acknowledge a delivered WorkItem](https://platform.kimi.ai/docs/api-reference/work-items/acknowledge-a-delivered-workitem.md): Confirms receipt of a delivered WorkItem and moves it from `queued` to `starting`.
The call sets `acknowledged_at`.
If the worker does not ack within the fixed 5000ms window, the background sweeper returns the item to the queue.
Ack immediately after delivery, before starting a slow executor.
A stal… - [Send a WorkItem heartbeat](https://platform.kimi.ai/docs/api-reference/work-items/send-a-workitem-heartbeat.md): Renews the caller's lease on a claimed WorkItem.
The `id`, `worker_id`, and `generation` must match the item's current state.
A stale token means the item was reclaimed and may have been claimed by another worker.
The call then returns 412 `failed_precondition_error` with the current generation.
Pol… - [Stop or complete a WorkItem](https://platform.kimi.ai/docs/api-reference/work-items/stop-or-complete-a-workitem.md): Without `final_status`, requests graceful stop: the WorkItem enters `stopping`, which the worker observes on its next heartbeat.
It cancels in-flight tools, finishes result writes while renewing the lease, then sends `final_status: completed`.
Confirmation cancels the Session if it is still busy and… - [List files](https://platform.kimi.ai/docs/api-reference/files/list-files.md): Returns the uploaded files.
Requests without a `kimi-api-version` header list the files of the whole organization; `2026-09-01-beta` requests list the files of the project.
The full list is returned unless `page_size` is given.
Bind a file to a Session with `POST /v1/sessions/{id}/resources`.
- [Upload a file](https://platform.kimi.ai/docs/api-reference/files/upload-a-file.md): Uploads one file as multipart form data and returns its file record.
- [Get a file](https://platform.kimi.ai/docs/api-reference/files/get-a-file.md): Returns an uploaded file's metadata and current processing status.
Check `purpose` and `extract_status` before requesting `/content`; `image` and `video` files do not expose content through that endpoint.
- [Delete a file](https://platform.kimi.ai/docs/api-reference/files/delete-a-file.md): Deletes a file and frees its name for a later upload.
A `batch` file can be deleted only by the user who uploaded it (403 otherwise).
- [Get file content](https://platform.kimi.ai/docs/api-reference/files/get-file-content.md): Returns the content available for the file's processing mode.
- [List Memory Stores](https://platform.kimi.ai/docs/api-reference/memory-stores/list-memory-stores.md): Returns the caller's Memory Stores, newest first.
Archived stores are excluded unless `include_archived` is true.
- [Create a Memory Store](https://platform.kimi.ai/docs/api-reference/memory-stores/create-a-memory-store.md): Creates a project-scoped Memory Store.
- [Get a Memory Store](https://platform.kimi.ai/docs/api-reference/memory-stores/get-a-memory-store.md): Returns a Memory Store's metadata and archive state.
Use its `/memories` endpoints to browse the files in the store.
Archived stores remain readable.
- [Delete a Memory Store](https://platform.kimi.ai/docs/api-reference/memory-stores/delete-a-memory-store.md): Permanently deletes an archived Memory Store with all of its files and version history.
- [Update a Memory Store](https://platform.kimi.ai/docs/api-reference/memory-stores/update-a-memory-store.md): Renames a Memory Store or changes its description.
Fields absent from the body keep their current values.
- [Archive a Memory Store](https://platform.kimi.ai/docs/api-reference/memory-stores/archive-a-memory-store.md): Archives a Memory Store.
Archiving cannot be undone.
- [List Memories](https://platform.kimi.ai/docs/api-reference/memory-stores/list-memories.md): Returns the store's current files, newest first, without their content.
Deleted files are excluded.
Archived stores remain readable.
- [Create a Memory](https://platform.kimi.ai/docs/api-reference/memory-stores/create-a-memory.md): Creates a file in a Memory Store and records it as the first version.
- [Get a Memory](https://platform.kimi.ai/docs/api-reference/memory-stores/get-a-memory.md): Returns one file's metadata and current base64-encoded content.
Deleted files return 404.
Archived stores remain readable.
- [Delete a Memory](https://platform.kimi.ai/docs/api-reference/memory-stores/delete-a-memory.md): Deletes a file and records a `deleted` version.
The file's version history stays readable.
Deleting an already-deleted file returns 404.
- [Update a Memory](https://platform.kimi.ai/docs/api-reference/memory-stores/update-a-memory.md): Changes a file's path, content, or both, and records the change as a new version.
- [List Memory Versions](https://platform.kimi.ai/docs/api-reference/memory-stores/list-memory-versions.md): Returns a file's version history, metadata only, oldest first unless `order` is `desc`.
Versions of deleted files remain listable.
- [Get a Memory Version](https://platform.kimi.ai/docs/api-reference/memory-stores/get-a-memory-version.md): Returns one version's metadata and its historical base64-encoded content.
Content is omitted for `deleted` versions and after redaction.
- [Redact a Memory Version](https://platform.kimi.ai/docs/api-reference/memory-stores/redact-a-memory-version.md): Permanently deletes the body of one historical version, keeping only its metadata.
Deleted content cannot be recovered.
- [Get Dreams policy](https://platform.kimi.ai/docs/api-reference/memory-stores/get-dreams-policy.md): Returns the Dreams policy of one Memory Store.
- [Update Dreams policy](https://platform.kimi.ai/docs/api-reference/memory-stores/update-dreams-policy.md): Replaces the Dreams policy of one Memory Store.
- [List Plugins](https://platform.kimi.ai/docs/api-reference/plugins/list-plugins.md): Returns the listed Plugins available for Agent configuration, in ascending ID order.
`query` matches name, description, and keywords case-insensitively.
- [Create a Plugin](https://platform.kimi.ai/docs/api-reference/plugins/create-a-plugin.md): Publishes a project-owned Plugin and its first version from a `.zip` bundle upload.
- [Validate a Plugin bundle](https://platform.kimi.ai/docs/api-reference/plugins/validate-a-plugin-bundle.md): Checks a Plugin bundle and returns every finding without publishing anything.
- [Get a Plugin](https://platform.kimi.ai/docs/api-reference/plugins/get-a-plugin.md): Returns one listed Plugin, including its bundled MCP servers and Skills.
An unlisted Plugin returns 404.
- [Archive a Plugin](https://platform.kimi.ai/docs/api-reference/plugins/archive-a-plugin.md): Archives a project-owned Plugin.
- [List Plugin Versions](https://platform.kimi.ai/docs/api-reference/plugins/list-plugin-versions.md): Returns the Plugin's published versions, newest semantic version first.
Versions of an archived Plugin are no longer readable.
- [Create a Plugin Version](https://platform.kimi.ai/docs/api-reference/plugins/create-a-plugin-version.md): Publishes one more immutable version of a project-owned Plugin from a `.zip` bundle upload.
- [Get Plugin Version content](https://platform.kimi.ai/docs/api-reference/plugins/get-plugin-version-content.md): Downloads the stored bundle archive of one exact published version of a project-owned Plugin.
The response is always `application/zip`, and the bytes are the archive as submitted.
An `official` Plugin has no downloadable bundle and returns 400 `failed_precondition_error`.
An archived Plugin returns… - [List Sessions](https://platform.kimi.ai/docs/api-reference/sessions/list-sessions.md): Returns the caller's Sessions, most recently updated first unless `order` is provided.
Items omit the `resources` bindings.
Use `GET /v1/sessions/{id}` for them.
- [Create a Session](https://platform.kimi.ai/docs/api-reference/sessions/create-a-session.md): Creates a Session that runs the selected Agent version, starting `idle`.
- [Get a Session](https://platform.kimi.ai/docs/api-reference/sessions/get-a-session.md): Returns one Session with its resource bindings and the coordinator's Agent snapshot, including the system prompt.
- [Delete a Session](https://platform.kimi.ai/docs/api-reference/sessions/delete-a-session.md): Permanently deletes an archived Session and its resource bindings.
- [Update a Session](https://platform.kimi.ai/docs/api-reference/sessions/update-a-session.md): Changes the Session's title or agent overrides.
Only `title` and `agent_overrides` are mutable, and fields absent from the body keep their values.
- [Archive a Session](https://platform.kimi.ai/docs/api-reference/sessions/archive-a-session.md): Archives a Session, terminating it and cancelling its Threads.
A running Session cannot be archived (400 `failed_precondition_error`), and a stopping Session returns 409 `conflict_error`.
Stop it first with a `user.interrupt` event and wait until it is idle.
Archived Sessions reject updates and new… - [Continue a Session](https://platform.kimi.ai/docs/api-reference/sessions/continue-a-session.md): Resumes the current idle, interrupted Session without a request body.
A stopping or terminated Session returns 409 `conflict_error`.
An uninterrupted Session is unchanged.
A delayed or retried request may resume a later stop.
Wait until `continue_pending` is false at the returned generation; a newer… - [List Session events](https://platform.kimi.ai/docs/api-reference/sessions/list-session-events.md): Returns the coordinator Thread's event history in pages, oldest first.
Stream-only `agent.delta` events never appear in history.
- [Send events to a Session](https://platform.kimi.ai/docs/api-reference/sessions/send-events-to-a-session.md): Accepts user events as Session input and returns 202.
Acceptance does not mean the input has been consumed: pending input appears in List pending events, not yet as a `user.message` in event history.
- [List pending events](https://platform.kimi.ai/docs/api-reference/sessions/list-pending-events.md): Lists input events the Session has accepted but not yet delivered to a turn, oldest first.
Use this endpoint to inspect or retract queued input before delivery; delivered events no longer appear here.
The list is not paginated.
- [Retract a pending event](https://platform.kimi.ai/docs/api-reference/sessions/retract-a-pending-event.md): Removes a queued input event before it is delivered.
An `event_id` that was already delivered or retracted, or was never queued, returns 400.
- [Stream Session events (SSE)](https://platform.kimi.ai/docs/api-reference/sessions/stream-session-events-sse.md): Opens a live Server-Sent Events stream for the Session.
- [List files in the Session filesystem](https://platform.kimi.ai/docs/api-reference/sessions/list-files-in-the-session-filesystem.md): Lists the direct contents of one directory in the Session filesystem, - [Download a file from the Session filesystem](https://platform.kimi.ai/docs/api-reference/sessions/download-a-file-from-the-session-filesystem.md): Downloads one file from the Session filesystem.
`path` is required and takes a path from the listing.
- [List Session Resources](https://platform.kimi.ai/docs/api-reference/sessions/list-session-resources.md): Returns the resources bound to the Session, each with its server-assigned binding `id`.
- [Add a Session resource](https://platform.kimi.ai/docs/api-reference/sessions/add-a-session-resource.md): Binds an uploaded file to the Session and returns the binding.
- [Get a Session resource](https://platform.kimi.ai/docs/api-reference/sessions/get-a-session-resource.md): Returns one resource binding identified by its Session-assigned `resource_id`.
Use the ID from the resource list or the add-resource response; it is distinct from the ID of the underlying file, Vault, or Memory Store.
- [Remove a Session resource](https://platform.kimi.ai/docs/api-reference/sessions/remove-a-session-resource.md): Removes a resource binding from the Session.
For files, the workspace link is removed with it.
- [List Session Threads](https://platform.kimi.ai/docs/api-reference/sessions/list-session-threads.md): Returns the Session's Threads: the coordinator first, then child Threads in creation order, each with its pinned Agent snapshot.
- [Get a Session Thread](https://platform.kimi.ai/docs/api-reference/sessions/get-a-session-thread.md): Returns a Thread's status, parent relationship, and pinned Agent snapshot.
Use the Session event stream to follow all Threads, or this Thread's event endpoints to inspect its own history and live activity.
- [Archive a Session Thread](https://platform.kimi.ai/docs/api-reference/sessions/archive-a-session-thread.md): Terminates a child Thread and cancels its current execution.
Allowed while the Session is stopping.
The coordinator returns 400 `failed_precondition_error`; archive the Session instead.
- [List Thread events](https://platform.kimi.ai/docs/api-reference/sessions/list-thread-events.md): Returns one Thread's event history in pages, oldest first.
The Session-level endpoint returns the coordinator Thread's history.
A `desc` or `processed_at_desc` order returns pages newest first.
- [Stream Thread events (SSE)](https://platform.kimi.ai/docs/api-reference/sessions/stream-thread-events-sse.md): Opens a live Server-Sent Events stream for one Thread.
Only events produced by that Thread appear here.
Use the Thread's `/events` endpoint for stored history.
Frame format, delta delivery, and resume behavior match the Session event stream.
- [List Skills](https://platform.kimi.ai/docs/api-reference/skills/list-skills.md): Returns the caller's project Skills and the enabled official Skills in ascending creation order.
Archived Skills are never listed.
- [Create a Skill](https://platform.kimi.ai/docs/api-reference/skills/create-a-skill.md): Creates a project-owned Skill and its first immutable version from a `.zip` or `.skill` package upload.
- [Get a Skill](https://platform.kimi.ai/docs/api-reference/skills/get-a-skill.md): Returns one Skill.
An archived Skill returns 404.
- [Delete a Skill](https://platform.kimi.ai/docs/api-reference/skills/delete-a-skill.md): Archives a project-owned Skill.
This is an alias for `POST /v1/skills/{id}/archive`.
- [Archive a Skill](https://platform.kimi.ai/docs/api-reference/skills/archive-a-skill.md): Archives a project-owned Skill.
`DELETE /v1/skills/{id}` is an alias of this action.
- [List Skill Versions](https://platform.kimi.ai/docs/api-reference/skills/list-skill-versions.md): Returns the Skill's immutable versions, newest first.
Versions of archived Skills remain listable.
- [Get Skill Version content](https://platform.kimi.ai/docs/api-reference/skills/get-skill-version-content.md): Downloads one exact Skill version (`version` must be numeric, never `latest`).
By default or with `format=markdown`, the response is raw `SKILL.md` instructions as `text/markdown`.
With `format=archive`, it is the complete package as `application/zip`.
Unknown `format` values return 400 `invalid_par… - [List Triggers](https://platform.kimi.ai/docs/api-reference/triggers/list-triggers.md): Returns the caller's Triggers, newest first.
Without `status`, archived Triggers are excluded.
`policy_type` filters by policy kind, and `agent_id` filters by owning Agent.
- [Create a Trigger](https://platform.kimi.ai/docs/api-reference/triggers/create-a-trigger.md): Creates an active Trigger that starts Sessions for an Agent.
- [Get a Trigger](https://platform.kimi.ai/docs/api-reference/triggers/get-a-trigger.md): Returns one Trigger, including upcoming run times when its cron policy is active.
- [Update a Trigger](https://platform.kimi.ai/docs/api-reference/triggers/update-a-trigger.md): Changes only fields present in the body.
An empty object or array clears a collection, and `null` is rejected with 400 `invalid_parameter_error`.
Status changes go through the pause, unpause, and archive actions.
- [Archive a Trigger](https://platform.kimi.ai/docs/api-reference/triggers/archive-a-trigger.md): Archives a Trigger permanently: it never fires again, its `reuse_session` binding is released, and its run records are kept.
- [Pause a Trigger](https://platform.kimi.ai/docs/api-reference/triggers/pause-a-trigger.md): Stops scheduled runs.
While paused, the Trigger is not scheduled and no run records are created for the times it would have fired.
Runs already in progress are unaffected, and manual runs remain available.
Pausing an already-paused Trigger is a no-op.
Managed Triggers (`origin_type` is set) and arch… - [Run a Trigger](https://platform.kimi.ai/docs/api-reference/triggers/run-a-trigger.md): Fires a Trigger immediately, even when paused, and runs it synchronously, returning the terminal TriggerRun (`completed`, `failed`, or `skipped`).
- [List TriggerRuns](https://platform.kimi.ai/docs/api-reference/triggers/list-triggerruns.md): Returns a Trigger's runs, newest first.
Filter to failures with `has_error`.
- [Get a TriggerRun](https://platform.kimi.ai/docs/api-reference/triggers/get-a-triggerrun.md): Returns a run's status, linked Session when one has been assigned, and any failure or skip reason.
Use the run list to find recent runs, then retrieve a specific run here.
A run belonging to another Trigger returns 404.
- [Unpause a Trigger](https://platform.kimi.ai/docs/api-reference/triggers/unpause-a-trigger.md): Resumes scheduled runs for a paused Trigger.
The schedule restarts from now.
Missed runs are not replayed.
Unpausing an active Trigger is a no-op.
Managed Triggers (`origin_type` is set) and archived Triggers are rejected with 400 `failed_precondition_error`.
- [List Vaults](https://platform.kimi.ai/docs/api-reference/vaults/list-vaults.md): Returns the caller's Vaults, newest first.
Archived Vaults are excluded unless `include_archived` is true.
- [Create a Vault](https://platform.kimi.ai/docs/api-reference/vaults/create-a-vault.md): Creates a Vault to group credentials for Session binding.
- [Check Vault credential coverage](https://platform.kimi.ai/docs/api-reference/vaults/check-vault-credential-coverage.md): Reports which Vaults hold an active credential for each requested MCP server URL, in request order.
- [Get a Vault](https://platform.kimi.ai/docs/api-reference/vaults/get-a-vault.md): Returns a Vault's non-secret metadata and archive state.
Use the `/credentials` endpoints to inspect its credential records.
Secret values are never returned by Vault or credential read endpoints.
- [Delete a Vault](https://platform.kimi.ai/docs/api-reference/vaults/delete-a-vault.md): Permanently deletes an archived Vault and all of its credentials.
- [Update a Vault](https://platform.kimi.ai/docs/api-reference/vaults/update-a-vault.md): Renames a Vault or replaces its metadata.
Fields absent from the body keep their current values.
- [Archive a Vault](https://platform.kimi.ai/docs/api-reference/vaults/archive-a-vault.md): Archives a Vault together with all of its active credentials, purging their secrets.
Archived credentials are no longer available to Sessions.
- [List Vault credentials](https://platform.kimi.ai/docs/api-reference/vaults/list-vault-credentials.md): Returns a Vault's credentials, newest first, with secret values omitted.
Archived credentials are excluded unless `include_archived` is true.
- [Create a Vault credential](https://platform.kimi.ai/docs/api-reference/vaults/create-a-vault-credential.md): Stores one credential in the Vault.
Secret values are write-only: accepted in the request, encrypted at rest, and omitted from every response.
- [Batch create Vault credentials](https://platform.kimi.ai/docs/api-reference/vaults/batch-create-vault-credentials.md): Creates one to 20 credentials atomically: if any item fails validation, none are created.
- [Get a Vault credential](https://platform.kimi.ai/docs/api-reference/vaults/get-a-vault-credential.md): Returns one credential's non-secret settings.
Secret values are omitted.
Archived credentials remain readable.
- [Delete a Vault credential](https://platform.kimi.ai/docs/api-reference/vaults/delete-a-vault-credential.md): Permanently deletes an archived credential.
The credential must be archived first (400 `failed_precondition_error` otherwise).
Use archive when you need to retain the record.
- [Update a Vault credential](https://platform.kimi.ai/docs/api-reference/vaults/update-a-vault-credential.md): Renames a credential or rotates its secret settings.
- [Archive a Vault credential](https://platform.kimi.ai/docs/api-reference/vaults/archive-a-vault-credential.md): Archives a credential, purging its secret and freeing its unique key for a replacement.
Archived credentials are no longer available to Sessions but remain readable.
- [Start MCP OAuth authorization](https://platform.kimi.ai/docs/api-reference/vaults/start-mcp-oauth-authorization.md): Starts an OAuth authorization flow for an MCP server and returns the URL to open in a browser.
Completing authorization creates an `mcp_oauth` credential in the Vault.
- [Get MCP OAuth authorization status](https://platform.kimi.ai/docs/api-reference/vaults/get-mcp-oauth-authorization-status.md): Returns the current status of an OAuth authorization flow: `pending` while in progress, `authorized` with the created `credential_id`, or `failed` with a human-readable `error`.
Unknown or expired sessions return 404.
- [List Webhooks](https://platform.kimi.ai/docs/api-reference/webhooks/list-webhooks.md): Lists Webhooks in the current project, including disabled ones, ordered from newest to oldest.
- [Create a Webhook](https://platform.kimi.ai/docs/api-reference/webhooks/create-a-webhook.md): Creates a disabled Webhook and returns its signing secret.
Save the secret and configure your receiver before enabling the Webhook.
Each project can have up to 32 Webhooks, including disabled ones; exceeding the limit returns 400 `failed_precondition_error`.
Multiple Webhooks may use the same URL.
- [Get a Webhook](https://platform.kimi.ai/docs/api-reference/webhooks/get-a-webhook.md): Returns a Webhook's target URL, subscribed event types, and enablement state, including `disabled_reason` when disabled.
The signing secret is returned only when creating a Webhook or rotating its secret.
- [Delete a Webhook](https://platform.kimi.ai/docs/api-reference/webhooks/delete-a-webhook.md): Permanently deletes the Webhook and stops new business events from being sent to it.
Existing events continue to be sent and retried using their original URL and signing secret.
- [Update a Webhook](https://platform.kimi.ai/docs/api-reference/webhooks/update-a-webhook.md): Updates the supplied configuration fields for future events.
Existing events continue to use their original URL and signing secret.
Changing the URL does not change whether the Webhook is enabled.
Enabling a Webhook clears `disabled_reason`.
An empty patch returns 400 `invalid_request_error`.
- [Rotate a Webhook signing secret](https://platform.kimi.ai/docs/api-reference/webhooks/rotate-a-webhook-signing-secret.md): Replaces the signing secret and returns the new value.
Existing events continue to use the old secret, so the receiver must accept both keys until those events finish sending.
- [Send a webhook event](https://platform.kimi.ai/docs/api-reference/webhooks/send-a-webhook-event.md): Sends an event notification to the configured HTTPS URL.
Before parsing the body, verify its original bytes using HMAC-SHA256 according to the [Standard Webhooks specification](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md).
Accept timestamps within five… - [Admin API overview](https://platform.kimi.ai/docs/admin-api/overview.md): Manage organization members, invitations, and projects; look up, rename, and revoke inference API keys; and query billing, usage, and audit logs.
- [List daily bills](https://platform.kimi.ai/docs/admin-api/billing-daily-bills.md): Query organization daily bills by calendar day, with project/API key filters and cursor pagination.
See `model_details` for model-level fee details.
- [List product bills](https://platform.kimi.ai/docs/admin-api/billing-product-bills.md): Product-dimension bills (fees aggregated by model/business type) with cursor pagination (`has_more`/`next`).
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
- [Hosted Agents Pricing](https://platform.kimi.ai/docs/pricing/hosted-agents.md): Review Kimi Hosted Agents sandbox, model inference, and plugin pricing.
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
## OpenAPI Specs - [openapi](/docs/admin-api/openapi.yaml) - [openapi](/docs/hosted-agents/openapi.yaml) - [openapi](/docs/openapi.json) ## Optional - [Playground](https://platform.kimi.ai/console/projects/playground)
