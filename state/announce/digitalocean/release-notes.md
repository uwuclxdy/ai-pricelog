Release Notes | DigitalOcean Documentation Docs Platform Products Reference Support Sign Up Release Notes Give Feedback For AI agents: The documentation index is at https://docs.digitalocean.com/llms.txt .
Markdown versions of pages use the same URL with index.html.md in place of the HTML page (for example, append index.html.md to the directory path instead of opening the HTML document).
Release Notes Generated on 19 Dec 2026 Ask about this page Open in Claude Open in ChatGPT Copy page as Markdown View page as Markdown Set up agent Release notes track incremental improvements and major releases for the DigitalOcean cloud platform.
This page lists notes from the last 90 days .
For AI tools, prefer Recent Release Notes ( /release-notes/recent/ or JSON ).
For the full history, see the release notes archive .
You can subscribe to the release notes RSS feed .
Due to the high frequency of its updates, we keep a separate changelog for Kubernetes version updates Upcoming Changes Beginning on 1 January 2027, new and existing copies of a Droplet snapshot in additional regions are billed at the same price as the original snapshot.
Until then, there is no additional charge for making a Droplet snapshot available in multiple regions.
See Snapshots pricing .
Learn more on Droplet Snapshot Regional Copy Pricing Beginning 1 January 2027 .
Beginning 15 October 2026 for accounts that have never created a PostgreSQL or MySQL database cluster and 30 November 2026 for all accounts, PostgreSQL and MySQL Standard Edition no longer offer plans with more than 4 GiB of RAM or support standby and read-only nodes.
Existing clusters are not affected.
As of 11 December 2026, the Standard Edition restrictions apply only to a small subset of accounts.
The original timeline has shifted, and the restrictions apply to all accounts when the rollout finishes.
Basic - Shared CPU plans for Advanced Edition, originally announced for 15 October 2026, aren’t available yet.
Learn more on PostgreSQL and MySQL Plan Changes Beginning 15 October 2026 .
December 2026 18 December You can now retrieve your team’s effective resource limits with the DigitalOcean API.
Send a GET request to /v2/account/resource_limits to list the same limits shown on the Control Panel Resource Limits page.
For more information, see How to View Resource Limits for Teams .
Action Gateway automatically corrects some tool arguments, such as numbers in quotes, without another model turn.
If the arguments still fail validation, the tool error tells the model what to fix.
See Input Schema Repair and Tool Errors for an example.
The following DeepSeek model is now available on DigitalOcean Inference for serverless inference : DeepSeek V4.1 Flash 1214 For more information, see the Available Models page .
New billing endpoints in the DigitalOcean API let you manage spend alerts , track costs grouped by dimension , preview your month-to-date invoice , and view your account standing , bandwidth usage , and payment methods .
You can also view your prepaid wallets , configure auto-reload , preview a deposit , make a deposit , and list past deposits .
To set up spend alerts, see How to Manage Spend Alerts Using the API .
We have updated the following buildpack for App Platform: Node.js buildpack : We updated the buildpack from version 384 to 386 and added Node.js version 26.15.1 .
If your repository contains a checked-in node_modules directory, the build prints a warning to the build output.
npm apps with a lockfile and a checked-in node_modules directory now get a clean install of their dependencies instead of npm rebuild .
bower_components is no longer cached by default.
Builds now print deprecation warnings for npm versions older than 10, for Yarn 2 and Yarn 3, and for pnpm versions older than 10.
17 December In public preview , you can now add users to DigitalOcean Managed Valkey database clusters using the API, each with its own password and access control list (ACL) rules.
Additional users let you rotate credentials without downtime.
For details, see How to Manage Valkey Users .
We have updated the following buildpacks for App Platform: Python buildpack : We updated the buildpack from version 362 to 365 .
The 3.15 version alias now resolves to 3.15.3 and the 3.14 alias to 3.14.11 .
We also updated pip to 26.3 , Pipenv to 2026.12.2 , Poetry to 2.5.2 , and uv to 0.13.11 .
Ruby buildpack : We updated the buildpack from version 368 to 369 .
This is an internal update with no change to the supported Ruby versions.
Node.js buildpack : We updated the buildpack from version 380 to 384 and added Node.js versions 22.24.0 , 24.23.0 , 24.24.0 , 26.14.0 , and 26.15.0 .
The buildpack now turns off npm audit and funding notices by setting the NPM_CONFIG_AUDIT and NPM_CONFIG_FUND environment variables to false during the build, instead of writing a global npm configuration file.
A project .npmrc file no longer overrides these settings.
To turn the notices back on, set NPM_CONFIG_AUDIT or NPM_CONFIG_FUND to true as a build-time environment variable.
Go buildpack : We updated the buildpack from version 240 to 241 and added Go versions 1.26.12 and 1.27.5 .
The 1.26 and 1.27 version aliases now resolve to 1.26.12 and 1.27.5 , respectively.
.NET buildpack : We updated the buildpack from version 50 to 64 .
This adds support for .NET SDK versions across .NET 8 through .NET 11 (most recently 8.0.134, 8.0.428, 9.0.124, 9.0.321, 10.0.116, 10.0.405, and 11.0.101), defaults file-based apps without an explicit target framework to .NET 11, and displays an end-of-support warning for apps using .NET 8 or .NET 9.
We recommend upgrading to .NET 10 or later.
PHP buildpack : We updated the buildpack from version 303 to 304 and added PHP versions 8.2.37 , 8.3.38 , 8.4.29 , and 8.5.14 .
We also added the ext-amqp 2.3.0, ext-blackfire 2026.12.2, ext-event 4.0.2, ext-grpc 1.86.1, ext-mongodb 2.6.0, ext-newrelic 12.15.0.45, and ext-phalcon 5.24.1 extensions, and updated Apache to 2.4.72 , nginx to 1.30.9 , and Composer to 2.2.34 and 2.11.4 .
Composer 2.11 is now used for bootstrapping, so composer.lock files using config.policy are no longer incorrectly reported as out of date.
16 December You can now use TLS 1.3 to encrypt traffic between Droplets and Network File Storage shares.
You don’t need to change the share, and Droplets that mount it without TLS keep working.
For more information, see How to Mount a Network File Storage Share with TLS .
15 December DigitalOcean is available as a provider in Stripe Projects .
You or your coding agent can run stripe projects add digitalocean/<service> from the Stripe CLI to create a DigitalOcean team that you own.
The same command provisions the resource on that team: an App Platform app, a Droplet, a Managed PostgreSQL database, a Serverless Inference model access key, or a Managed Agents access token.
Stripe Projects writes the credentials directly to your project.
For more information, see DigitalOcean on Stripe Projects .
The Product Catalog API is now available in public preview .
It lists current DigitalOcean products and prices, and lets you search products by specification and maximum monthly price.
The API doesn’t require authentication.
For endpoints and examples, see the Product Catalog API reference .
12 December The following OpenAI model is now available on DigitalOcean Inference: GPT-6.3 Astra For more information, see the Available Models page .
11 December The following OpenAI models are deprecated from DigitalOcean Inference as of 11 December 2026: GPT-5 GPT-5 mini GPT-5 nano o3 Migrate GPT-5 and o3 to GPT-6.1 Sol ( openai-gpt-6-1-sol ), GPT-5 mini to GPT-6.1 Terra ( openai-gpt-6.1-terra ), and GPT-5 nano to GPT-6 Luna ( openai-gpt-6-luna ) to avoid service disruption.
For information on our model deprecation policy and recommended replacement models, see Model Support Policy .
10 December The organization dashboard now opens on a new Overview tab that summarizes organization spend, teams, spend alerts, and team resource limits.
The tab also provides quick actions to invite members, create teams, and download a month-to-date spend report.
Your organization role determines which sections you can access.
The Organization tab is now named Settings , where you can continue to manage organization settings, contact emails, and membership.
For more information, see How to Use the Organization Overview .
Spot reclaim signals are available in public preview for Spot GPU Droplets and DigitalOcean Kubernetes (DOKS) Spot GPU node pools.
In addition to the reclaim email, a pending reclaim now appears in the DigitalOcean API, in the Control Panel, through the Droplet metadata endpoint /v1/maintenance_event , and as the doks.digitalocean.com/spot-reclaimed-at node label.
The reclaim notice period changes from at least two hours to at least 10 minutes.
To act within the shorter window, poll the API, poll the metadata endpoint from a Spot GPU Droplet, or watch the node label in a DOKS cluster, instead of relying on the email.
For more information, see Spot Reclaim Notifications .
The following Thinking Machines Lab model is now available on DigitalOcean Inference for serverless inference : Inkling 2 Small For more information, see the Available Models page .
9 December DigitalOcean Harness Runtime webhook triggers that use the custom provider reject a request with a 401 response when its X-DigitalOcean-Signature timestamp is more than 3 minutes in the past, so senders must sign each request when they send it.
The platform also identifies a custom delivery by its body: a request with the same body as an earlier request to the trigger returns the earlier execution’s ID and does not run the agent again.
If you need two deliveries with the same content to each run, include a unique ID in the payload.
For more information, see How to Run Agents With Triggers .
DigitalOcean Kubernetes (DOKS) clusters support setting the maximum pods per node to 110, 220, or 450 when you create a cluster using doctl or the API.
The default remains 110.
A higher value lets each worker node run more pods, so fewer nodes fit in the cluster subnet.
You cannot change this setting after the cluster is created.
For more information, see Set Maximum Pods per Node .
8 December You can now rename existing DigitalOcean Harness Runtime sessions and configure idle auto-pause exemptions using the DigitalOcean API or doctl .
Both capabilities require team-level enablement.
For more information, see Manage Sessions .
Cloud Security Posture Management (CSPM) scans your resources automatically.
When you change a supported resource, CSPM scans it again and updates your findings.
You can still start scans manually.
For more information, see How to Run Scans .
4 December The DigitalOcean Kubernetes (DOKS) CSI plugin for DigitalOcean Network File Storage (NFS) is now in general availability .
When you enable the NFS CSI plugin, DOKS can create shares directly from PersistentVolumeClaims using built-in Standard and High Performance storage classes and expand shares without unmounting them.
You can enable the plugin using doctl , the API, Godo, or Terraform, on clusters in regions where Network File Storage is available .
For more information, see How to Dynamically Provision NFS Storage on Kubernetes Clusters .
3 December v5 Droplet configurations are now available in the nyc2 and sfo3 datacenters.
DigitalOcean Kubernetes (DOKS) also supports v5 worker nodes in these datacenters.
For all regions that support v5 configurations, see Droplet availability and DOKS availability .
2 December Fedora 43 has reached end of life.
Per our image deprecation policy , this image is available exclusively via the API for the next 30 days before we remove it from our platform.
1 December DigitalOcean Secrets Manager is now generally available.
Secrets Manager stores passwords, API keys, access tokens, and other credentials as named secrets in a DigitalOcean region, and you can manage them in the DigitalOcean Control Panel, with doctl, or through the API.
Secrets Manager also integrates with DigitalOcean Kubernetes (DOKS), so pods can read secret values as mounted files or from synced Kubernetes Secrets.
To get started, see Secrets Manager Overview .
For cluster setup steps, see How to Use Secrets Manager with DigitalOcean Kubernetes .
The following OpenAI model is deprecated from DigitalOcean Inference as of 1 December 2026: GPT Image 1.5 Migrate to GPT Image 2 ( openai-gpt-image-2 ) to avoid service disruption.
For information on our model deprecation policy and recommended replacement models, see Model Support Policy .
Droplet autoscale pools that use an image with a slug, such as ubuntu-24-04-x64 , now create new Droplets from the latest version of that image, so scaling no longer fails when we retire an older version.
Pools created or last updated before 1 December 2026 keep their current image version until you update the pool’s Droplet configuration.
For more information, see Droplet Images .
November 2026 30 November The following Anthropic model is deprecated from DigitalOcean Inference as of 30 November 2026: Claude Sonnet 4.5 Migrate to Claude Sonnet 5.5 ( anthropic-claude-sonnet-5.5 ) to avoid service disruption.
For information on our model deprecation policy and recommended replacement models, see Model Support Policy .
Fast mode for Claude Opus 4.8 ( anthropic-claude-opus-4.8 ) is retired.
Requests that enable it return an error.
For fast mode, use Claude Opus 5.5 ( anthropic-claude-opus-5.5 ).
For more information, see Available Models .
26 November You can add, change, or remove custom MCP servers on an existing DigitalOcean Harness Runtime session without creating a new session.
The agent restarts between turns to apply the change, and the session keeps its conversation history and workspace files.
Changing custom MCP servers is enabled per team.
For more information, see Change Custom MCP Servers .
You can replace the inline skills of an existing DigitalOcean Harness Runtime session without creating a new session.
Skills updates apply on Claude Code, Codex, and OpenCode sessions, reload without restarting the agent, and are enabled per team.
For more information, see How to Update the Settings of a Session .
We have updated the following buildpacks for App Platform: Python buildpack : We updated the buildpack from version 358 to 362 .
The default Python version is now 3.15.2 (was 3.14.9 ), and the major-version alias targets are now 3.11.18 , 3.12.16 , 3.13.18 , 3.14.10 , and 3.15.2 .
Added the previously missing exact patch versions 3.11.16 , 3.12.14 , 3.13.14 - 3.13.16 , 3.14.5 - 3.14.8 , and 3.15.0 , so apps pinned to these versions build successfully.
Python 3.10 and 3.11 are deprecated and emit a build warning; we recommend upgrading to a newer Python version.
Updated uv to 0.13.6 and Pipenv to 2026.10.4 .
Ruby buildpack : We updated the buildpack from version 352 to 368 and added the following Ruby versions.
Ruby 3.3.12-3.3.14 Ruby 3.4.10-3.4.13 Ruby 4.0.3-4.0.10 The default Ruby version is now 3.4.13 , which includes fixes for multiple security vulnerabilities, including CVE-2026-132825 .
To use a patched runtime, force rebuild and deploy your app or, if you pin a Ruby version, update it to a fixed version such as 3.3.14 , 3.4.13 , or 4.0.10 .
Ruby 3.2 is end of life and does not receive these security fixes.
Upgrade to Ruby 3.3 or later.
Node.js buildpack : We updated the buildpack from version 375 to 380 and added Node.js versions 22.23.5 , 24.22.2 , 24.22.3 , 26.13.0 , and 26.13.1 .
Go buildpack : We updated the buildpack from version 238 to 240 and added Go versions 1.26.11 and 1.27.4 .
25 November You can update the scoped secrets, egress allowlist, model, permission policy, and GitHub OAuth connection of an existing DigitalOcean Harness Runtime session without creating a new session.
Session updates are enabled per team.
Contact support to opt in.
For more information, see How to Update the Settings of a Session .
24 November In public preview, agents in DigitalOcean Harness Runtime sessions can deploy the apps they build to App Platform.
When you add the App Builder pack to an environment, the agent proposes a deployment plan, then pushes the code to GitHub and creates or updates the app after you approve it.
See How to Deploy Apps from Harness Runtime Sessions .
23 November DigitalOcean Harness Runtime sessions without an agent ( harness: none ) can attach Action Gateway tools and enforce allow and deny rules on them.
For more information, see How to Run a Sandbox .
The following open-source models are deprecated from DigitalOcean Inference as of 23 November 2026: DeepSeek V4 Pro MiMo V2.5 Pro DeepSeek V3.2 Migrate DeepSeek V4 Pro to DeepSeek V4 Pro 0813 ( deepseek-v4-pro-0813 ), MiMo V2.5 Pro to GLM-5.3 ( glm-5.3 ), and DeepSeek V3.2 to DeepSeek V4.1 Flash 1017 ( deepseek-v4.1-flash-1017 ) to avoid service disruption.
The replacements for MiMo V2.5 Pro and DeepSeek V3.2 are not available on Dedicated Inference.
For information on our model deprecation policy and recommended replacement models, see Model Support Policy .
20 November Action Gateway now provides access to more than 36,000 tools.
Use the Tool Reference to search for a tool.
Custom telemetry for DigitalOcean Insights is now in private preview .
You can send application metrics, logs, and traces to Insights, with telemetry ingestion charges applying during the preview.
To request access, sign up for the private preview .
For more information, see Insights features and How to Send Custom Telemetry to DigitalOcean Insights .
DigitalOcean Insights is now in general availability , providing dashboards, metrics, logs, traces, and alerts for monitoring and troubleshooting supported DigitalOcean resources.
Note Resources with log or trace collection enabled during public preview, including Managed Agents resources that were automatically opted in, remain opted in after general availability.
Usage-based charges for billable telemetry begin on 20 November 2026.
To stop collecting logs or traces, disable telemetry collection for the resource in Insights settings .
For more information, see Insights Pricing .
DigitalOcean Monitoring is now part of DigitalOcean Insights .
Your existing Droplet metrics, resource alerts, and metrics agent continue to work the same way under Insights.
No action is required.
The Monitoring API remains available for retrieving legacy metrics.
19 November Released v2.7.0 of doctl , the official DigitalOcean CLI.
This release adds an --enable-insights-logs flag to doctl registries create and doctl kubernetes cluster create for sending a new registry’s or cluster’s logs to Insights , and a --turn-type flag to doctl evaluation metric list and doctl evaluation custom-metric create for single-turn and multi-turn metrics.
We have updated the following buildpack for App Platform: PHP buildpack : We updated the buildpack from version 298 to 303 and added PHP versions 8.5.13 , 8.4.28 , 8.3.37 , and 8.2.36 .
If you have an existing PHP app that uses v1, we recommend upgrading to v2 .
PHP 8.5.13 , 8.4.28 , 8.3.37 , and 8.2.36 include fixes for security vulnerabilities including CVE-2026-115560, CVE-2026-129289, and CVE-2026-129538.
To use a patched runtime, force rebuild and deploy your app .
Builds now fail if composer.json requires a PHP version affected by CVE-2026-109618 or CVE-2026-109619, such as an exact older patch version.
To fix this, change the requirement to a range such as ^8.5.0 or ~8.2.0 .
Composer’s preferred-install setting is now respected, so packages configured as source or auto install from source instead of dist.
This upgrade does not include a new PHP 8.1 runtime.
PHP 8.1 is end of life and does not receive these November 2026 security patches; upgrade to PHP 8.2 or later.
18 November Action Gateway now lets you pin a tool to a released version and keep calling it after newer versions are released.
List a tool’s versions with a changelog that marks breaking changes, and see the latest version in _meta.latest_version when a call uses an older one.
For more information, see Tool Versions .
Interactive stdin for DigitalOcean Harness Runtime sandbox commands is enabled per team.
Start a command with keep_stdin_open on an event stream, then write base64 chunks to /v2/harness-runtime/sessions/{session_id}/sandbox/exec/{exec_id}/stdin while stdout and stderr continue to stream.
Use this to drive a REPL, answer a prompt, or feed a long-running process.
For more information, see How to Send Interactive Stdin to a Sandbox Command .
Each time you add funds to your Inference and Agents balance, including through auto-reload, you now get a separate invoice .
The invoice is already paid, with tax charged at the time of payment, and appears in your billing history as soon as the charge goes through.
Your monthly invoice no longer includes a line item for these payments.
Funds added before 18 November 2026 stay on the monthly invoice.
The following OpenAI models are now available on DigitalOcean Inference for serverless inference : GPT-6.2 Astra GPT-6.2 Sol For more information, see the Available Models page .
17 November DigitalOcean MicroVMs are now in general availability in MKC1.
With general availability, you can change a MicroVM’s settings without recreating it, create access tokens that reach only one MicroVM, add URLs for additional ports, and upload and download files .
You can also restrict a MicroVM’s outbound traffic to the destinations you allow and attach credentials that the platform adds to outbound requests, open a console from the Control Panel, and monitor MicroVMs with metrics, platform logs, and traces in DigitalOcean Insights.
You can change the tools , env , and secrets of an existing DigitalOcean Harness Runtime session without creating a new session.
For sessions that use DigitalOcean Serverless Inference, you can also change the model by setting HARNESS_INFERENCE_MODEL in env .
The session keeps its conversation history and workspace files, and the update applies to that session only.
Updating session settings is in public preview and is enabled per team.
For more information, see How to Update the Settings of a Session .
Released v2.6.0 of doctl , the official DigitalOcean CLI.
This release adds a doctl compute microvm update command for changing a running or paused MicroVM’s name, tags, and auto-pause idle timeout .
16 November PostgreSQL Advanced Edition clusters now fork faster.
A fork from the latest transaction into the same region, with the same storage size as the source cluster, typically finishes in about 15 minutes, regardless of how much data the cluster stores.
For more information, see How to Fork a PostgreSQL Database Cluster .
13 November Released v2.5.0 of doctl , the official DigitalOcean CLI.
This release adds a doctl harness-runtime regions list command, support for the MiniMax Code harness, and a --spec flag for doctl harness-runtime update that changes an existing session’s tools, environment variables, and secrets.
12 November PostgreSQL 14 reached end of life on 12 November 2026.
Beginning on that date, remaining PostgreSQL 14 database clusters are upgraded to a supported version outside each cluster’s maintenance window .
Learn more on PostgreSQL 14 End of Life and Forced Upgrades Beginning 12 November 2026 .
10 November The following open-source models are deprecated from DigitalOcean Serverless Inference as of 10 November 2026: DeepSeek V4 Flash Llama 4 Maverick 17B 128E Instruct Qwen 3.5 397B A17B Gemma 4 gpt-oss-20b These models remain available on dedicated inference .
For serverless inference, migrate DeepSeek V4 Flash to DeepSeek V4.1 Flash 1017 ( deepseek-v4.1-flash-1017 ), Llama 4 Maverick 17B 128E Instruct to DeepSeek V4.1 Flash ( deepseek-v4.1-flash ), Qwen 3.5 397B A17B to Qwen3.8-Max ( qwen3.8-max ), Gemma 4 to GLM-5.3 Flash ( glm-5.3-flash ), and gpt-oss-20b to gpt-oss-120b ( openai-gpt-oss-120b ) to avoid service disruption.
For information on our model deprecation policy and recommended replacement models, see Model Support Policy .
Released v2.4.0 of doctl , the official DigitalOcean CLI.
This release adds doctl insights dashboard commands for managing Insights dashboards , and a --region flag for doctl harness-runtime commands that selects which region’s resources to work with.
9 November The following Anthropic model is now available on DigitalOcean Inference for serverless inference : Claude Fable 5.2 For more information, see the Available Models page .
7 November High Performance Block Storage is now available in private preview in the NYC2, SFO3, ATL1, RIC1, MKC1, and MEM1 datacenters.
High Performance volumes use network-attached NVMe storage over NVMe/TCP and deliver up to 60,000 IOPS and 1,200 MB/s per volume, regardless of Droplet type.
You can create High Performance volumes in the Control Panel or through the API by setting performance_class to b2 .
Volumes require a minimum size of 128 GiB and are free during the preview.
To request access, contact your Technical Account Manager (TAM).
For more information, see How to Create High Performance Block Storage Volumes .
5 November You can now remove a Droplet snapshot’s copy from a single region without deleting the snapshot or its copies in other regions, using the DigitalOcean API or the Control Panel.
Read How to Add or Remove Droplet Snapshots in Other Regions to learn how to remove a regional copy.
The DigitalOcean Documentation MCP server searches the full documentation site index, and each search result includes an excerpt from the page body.
You can restrict docs-search results to one product with the Product parameter, and read long pages in sections with the StartIndex and MaxLength parameters of docs-get-page .
The server does not require authentication or a DigitalOcean account.
To add it to Claude, Claude Desktop, Claude Code, Cursor, Visual Studio Code, or Codex, see Connect the Documentation MCP Server .
Cuttlefish, an iOS app for DigitalOcean Harness Runtime , is available in public preview on the App Store .
Follow and steer sessions, approve or deny tool calls, and work with workspace files and checkpoints from your iPhone.
To get started, see How to Steer and Approve Harness Runtime Sessions from the Cuttlefish iOS App .
The following NVIDIA models are deprecated from DigitalOcean Serverless Inference as of 5 November 2026: Nemotron 3 Diarization Nemotron 3 Ultra Nemotron 3 Nano Omni Nemotron Nano 12B v2 VL These models remain available on Dedicated Inference.
Migrate serverless workloads to NVIDIA Nemotron 3.5 Super VL ( nemotron-3.5-super-vl ) to avoid service disruption.
For information on our model deprecation policy and recommended replacement models, see Model Support Policy .
4 November The following Moonshot AI model is now available on DigitalOcean Inference for serverless inference and dedicated inference : Kimi K3.1 Pro For more information, see the Available Models page .
Released v2.2.1 of doctl , the official DigitalOcean CLI.
This release adds doctl harness-runtime workspace commands for managing persistent workspaces , and a doctl harness-runtime connections reconnect command for resuming a pending authorization or renewing an expired or revoked connection.
You can also revoke a connection by actor with doctl harness-runtime connections revoke --actor .
Released v2.3.0 of doctl , the official DigitalOcean CLI.
This release adds doctl compute microvm access-token commands for creating, listing, and revoking access tokens that grant access to a single MicroVM’s public endpoint.
2 November Teams can use Microsoft Entra ID as an identity provider for single sign-on (SSO) .
SSO configuration no longer requires your IdP to send a team_role claim.
When the claim is omitted, DigitalOcean assigns the Default role you choose during setup for users who join through SSO.
See the SSO configuration how-to for generic OIDC setup and provider-specific guidance .
DigitalOcean Secrets Manager is now available in public preview .
Secrets Manager stores passwords, API keys, access tokens, and other credentials as named secrets in a DigitalOcean region.
You can create and update secrets in the DigitalOcean Control Panel or with doctl secrets .
For rates and the monthly allowance, see Secrets Manager Pricing .
For more information, see Secrets Manager Overview .
Action Gateway supports tool result caching in public preview .
Enable caching on an endpoint version to reuse recent results from eligible read-only tools without calling the provider again.
Cached results incur the standard gateway invocation charge with no additional provider charge.
See Enable Tool Result Caching to configure caching in the Control Panel, an SDK, or the API.
Persistent workspaces for DigitalOcean Harness Runtime are in public preview and are enabled per team.
A persistent workspace keeps the files in /workspace after you remove the session or take a checkpoint, so a later session can start from those files.
To create one and attach it to a session, see How to Use Persistent Workspaces with Harness Runtime .
October 2026 30 October The following OpenAI model is now available on DigitalOcean Inference for serverless inference : GPT-6.1 Terra For more information, see the Available Models page .
28 October Kafka 4.3 is now available for database clusters .
New clusters use Kafka 4.3 by default, and existing clusters can upgrade to it.
Kafka versions 3.9 and 4.2 remain available.
Kafka 4.3 reaches end of availability for new clusters on 25 June 2027 and end of life on 25 September 2027.
For version support, see Kafka version support and end-of-life dates .
Released v2.1.0 of doctl , the official DigitalOcean CLI.
This release adds the --egress-allow and --egress-default-action flags to doctl compute microvm create for restricting a MicroVM’s outbound traffic, support for the Hermes harness in doctl harness-runtime , and a doctl harness-runtime canvas command that serves a session’s Agent Canvas UI through a local proxy.
26 October DigitalOcean Harness Runtime can start a sandbox with no harness in it.
Set harness: none in the environment spec, and the session boots the base image with a general-purpose toolchain and nothing running.
You run commands with doctl harness-runtime exec , move files with upload and download , and reach services with port-forward .
This option is available through doctl and the API.
To create one, see How to Run a Sandbox on DigitalOcean Harness Runtime .
The environment spec field that selects the adapter is now named harness .
The previous name, agent , is still accepted, so existing spec files and Environment Configs work without changes.
A spec can set one of the two, but not both.
See the Environment Spec Reference .
The following OpenAI models are deprecated from DigitalOcean Inference as of 26 October 2026: o1 o3-mini GPT Image 1 Migrate o1 and o3-mini to GPT-5.6 Sol ( openai-gpt-5.6-sol ) and GPT Image 1 to GPT Image 2 ( openai-gpt-image-2 ) to avoid service disruption.
For information on our model deprecation policy and recommended replacement models, see Model Support Policy .
25 October DigitalOcean Harness Runtime platform templates have been rebuilt to address CVE-2026-111497 , a remote code execution vulnerability in the Brotli decoder affecting Node.js and other components.
The updated templates are codex , claude-code , opencode , hermes , and openhands , along with the LangGraph and CrewAI base images.
Sessions created after this update use the patched templates automatically.
If you use a custom template (BYOT), rebuild it on the patched base template before creating new sessions.
Existing running or paused sessions continue to use the image they were created from, and resuming, checkpointing, or forking a session does not apply the fix.
To remediate, remove affected sessions and create new ones from your existing environment spec or Agent Config.
For more information, see How to Manage Harness Runtime Sessions and How to Use a Custom Sandbox Template (BYOT) .
codex , claude-code , opencode : Node.js 20 to Node.js 24.22.1 hermes : Hermes Agent v0.22.5, Node.js 26.12.1, Python 3.14 openhands : OpenHands agent server 1.58.2, Node.js 24.22.1 23 October The following MiniMax model is now available in public preview on DigitalOcean Inference for serverless inference : MiniMax M3.1-Flash (Public Preview) For more information, see the Available Models page .
The Your usage graph on the Billing Insights page can now group and filter spend by project, tag, model, token type, and model access key, in addition to product.
The available grouping options depend on the selected spend category.
Use these filters to break down spend over a selected date range, for example to track AI spend by model or monitor resources by tag.
22 October SnapShooter applied PHP security updates for CVE-2026-109618 and CVE-2026-109619 , collectively known as PHP2Shell.
For more information about SnapShooter, see SnapShooter .
We have updated the following buildpacks for App Platform: PHP buildpack : We updated the buildpack to version 298 and added PHP versions 8.5.3 - 8.5.12 , 8.4.18 - 8.4.27 , 8.3.31 - 8.3.33 , 8.3.35 - 8.3.36 , and 8.2.31 - 8.2.35 .
PHP 8.5.12 , 8.4.27 , 8.3.36 , 8.2.35 , and 8.1.34 include fixes for two security vulnerabilities (CVE-2026-109618 and CVE-2026-109619).
To use a patched runtime, force rebuild and deploy your app .
If your composer.json pins an exact PHP version, update it to a range such as ^8.5.0 so a patched version can be selected.
If you have an existing PHP app that uses v1, we recommend upgrading to v2 .
Node.js buildpack : We updated the buildpack to version 375 and added the following Node.js versions.
Visit the Node.js buildpack to learn more about specifying a Node.js engine version.
Node.js 25.x reached end-of-life and is deprecated.
Node.js 22.22.3-22.23.4 Node.js 24.16.0-24.22.1 Node.js 26.0.0-26.12.1 Python buildpack : We updated the buildpack to version 358 and updated supported Python aliases and package tooling.
Apps that do not specify a Python version now use Python 3.14 instead of 3.13.
If you are on Ubuntu-22 and have an existing Python app that is on v4, v3, v2, v1, or v0, we recommend upgrading to v5 .
Added Python 3.15.0-3.15.1 Python 3.14 alias now resolves to 3.14.9 Python 3.13 alias now resolves to 3.13.17 Python 3.12 alias now resolves to 3.12.15 Python 3.11 alias now resolves to 3.11.17 Python 3.10 alias now resolves to 3.10.22 Updated pip to 26.2.2 Updated Pipenv to 2026.10.2 Updated uv to 0.13.4 Go buildpack : We updated the buildpack to version 238 and added the following Go versions.
The buildpack no longer supports the dep, Godep, govendor, Glide, or GB dependency managers; Go modules ( go.mod ) is now the only supported option.
If you have an existing Go app that uses v0, we recommend upgrading to v1 .
go1.25.9-go1.25.14 go1.26.2-go1.26.10 go1.27.0-go1.27.3 21 October The following DeepSeek model is now available on DigitalOcean Inference for serverless inference : DeepSeek V4.1 Flash 1017 For more information, see the Available Models page .
20 October The following Reflection AI model is now available on DigitalOcean Inference for serverless inference : Beam For more information, see the Available Models page .
15 October The following NVIDIA model is now available on DigitalOcean Inference for serverless inference : NVIDIA Nemotron 3.5 Super VL For more information, see the Available Models page .
14 October Released v2.0.0 of doctl , the official DigitalOcean CLI.
This release masks secret values and database passwords, including passwords inside connection strings, in terminal output.
Use the --show flag to reveal them.
In CI environments, values are unmasked automatically so existing scripts keep working.
doctl auth switch and doctl auth remove no longer save a token from the DIGITALOCEAN_ACCESS_TOKEN environment variable to the config file.
doctl auth init still saves the token it validates.
If you ran doctl auth switch or doctl auth remove with that variable set on an earlier version, check your config file and replace the token if it was saved there.
doctl reports missing or invalid flags before calling the API, and mistyped nested commands exit with an error instead of succeeding silently.
Commands that wait for long-running operations accept a --wait-timeout flag and write progress to stderr .
We have updated the following buildpack for App Platform: Rust buildpack : Updated the paketo-community/rustup buildpack from 1.16.1 to 1.17.0 to resolve intermittent Rust build failures.
Apps that hit these failures need a new deployment to pick up the fix.
13 October Cloud Security Posture Management (CSPM) paid plans support DigitalOcean Kubernetes (DOKS) clusters as workloads.
Each DOKS cluster with coverage enabled counts as one workload and is evaluated using workload rules.
For more information, see Workloads and Billing .
In public preview , you can now create spend alerts for Serverless Inference model access keys .
Each key’s spend is tracked against its own monthly budget, and you receive email alerts as it crosses the thresholds you choose.
You can also have the alert pause the key when its spend reaches 100% of its budget, which stops Serverless Inference requests for that key without affecting other keys.
Paused keys resume at the start of the next billing cycle, or sooner if you raise the budget, turn off pausing, or delete the alert.
For details, see Set Spend Thresholds on Keys .
12 October DigitalOcean Harness Runtime now supports OpenHands agents.
Run the OpenHands Agent Server in an isolated sandbox, create agents from OpenHands Agent Canvas or the DigitalOcean API, and connect a model such as one from DigitalOcean Serverless Inference.
To set up an agent, see How to Run an OpenHands Agent on DigitalOcean Harness Runtime .
Inference Router has been redesigned as a single managed router.
Send requests to the inference-router model name, optionally with a routing_preference of balanced , budget , or quality , and the router selects the best model for each request.
Preset routers and the Create Router flow have been removed from the Control Panel.
Existing custom routers and preset router slugs continue to serve requests.
For more information, see Use Inference Router .
Simulation is now available in public preview .
Simulation tests agent behavior through generated, multi-turn conversations using scenario sets, user simulator models, judge models, and conversational metrics.
9 October DigitalOcean MicroVMs are available in public preview in MKC1.
MicroVMs are lightweight virtual machines that run a container image in its own kernel, pause automatically when idle, and resume on the next request with memory, files, and processes intact.
You can checkpoint a MicroVM to start new MicroVMs from a warmed-up state, and run commands or open a console in it with doctl or the API.
For more information, see DigitalOcean MicroVMs .
The following Anthropic model is now available on DigitalOcean Inference for serverless inference : Claude Haiku 5.5 For more information, see the Available Models page .
8 October DigitalOcean Signals is now available in public preview for Harness Runtime agents and Serverless Inference.
Signals detects behavioral signals in conversations, such as a user asking for a human, a failed tool call, or an execution loop, so you can find the conversations that went wrong without reading every transcript.
Signals collects data only after you opt in.
See Use Signals with Harness Runtime and Use Signals with Serverless Inference .
When you upgrade an existing DigitalOcean Kubernetes (DOKS) cluster to version 1.37 or later, DOKS automatically enables the CoreDNS Cluster Proportional Autoscaler (CPA) plugin if CoreDNS is still running the default of two replicas.
If you have manually changed the CoreDNS replica count, DOKS leaves it as is, and you can enable CPA yourself.
CPA is already enabled by default on new clusters running Kubernetes 1.36 or later.
For more information, see How to Configure CoreDNS Autoscaling .
Starting with DOKS 1.37, GPU device plugins are no longer enabled by default on clusters with GPU nodes.
Dynamic Resource Allocation (DRA) drivers are available as opt-in cluster plugins ( nvidia_gpu_dra_driver or amd_gpu_dra_driver ).
Device plugins ( nvidia_gpu_device_plugin or amd_gpu_device_plugin ) remain available but must be enabled explicitly.
Device plugins and DRA drivers are mutually exclusive.
When you switch between them on an existing cluster, DOKS replaces the GPU worker nodes so each node starts with a clean state.
For more information, see Supported GPUs .
Prompt caching for DigitalOcean-hosted models is now in general availability .
All DigitalOcean-hosted models cache context automatically, with no code changes and no cache-write charge.
Cache affinity routes requests with matching prefixes to the replica that holds the cache.
You can isolate cached context within your account with the optional prompt_cache_key key, and view your cache hit rate in the control panel.
For more information, see Use Prompt Caching .
7 October Managed databases are available in Memphis ( mem1 ) on AMDv5 plans only.
Storage-Optimized plans are now available for Kafka and OpenSearch clusters in mem1 only.
See the regional availability matrix for current coverage by engine.
The Insights tab of the Billing page now includes Serverless Inference Live Usage , which lists the estimated cost and token counts of your Serverless Inference requests by model and model access key, for both teams and organizations.
Data refreshes every 10 minutes and covers the last 30 days.
6 October PostgreSQL Advanced Edition clusters now support 20 additional extensions beyond the pre-installed pg_repack , pg_stat_statements , pgaudit , plpgsql , and vector extensions, including pg_trgm , pgcrypto , citext , and uuid-ossp .
You can enable them with CREATE EXTENSION .
See Supported PostgreSQL Extensions .
Harness Runtime Bring-Your-Own-Template (BYOT) registration now requires a recommended base template ( codex-base , opencode-base , claude-code-base , hermes-base , or langgraph-base ).
Recommended bases provide stronger isolation for custom templates than previously supported bases ( coding-codex , coding-opencode , coding-claude-code , coding-hermes , and langgraph ).
The legacy bases remain available for existing custom templates and for rebuilds of those templates.
Support for them in BYOT will be removed in a future release.
Sessions that use the legacy base templates as adapter default templates continue to work as usual.
For more information, see How to Use a Custom Sandbox Template (BYOT) .
DigitalOcean Harness Runtime now supports CrewAI agents.
Package a CrewAI repository, declare kickoff inputs, connect a model and Action Gateway tools, and deploy your crew in an isolated sandbox.
For more information, see How to Run a CrewAI Agent on DigitalOcean Harness Runtime .
1 October You can now prepay for Serverless Inference and Managed Agents with the Inference and Agents balance, which no other products draw from.
Add $5 to $500 at a time or turn on auto-reload from the Billing page.
Funds do not expire.
You can also pay for eligible usage at a discount with a monthly plan, now in public preview .
See Inference and Agents Balance and How to Pay for Harness Runtime .
The DigitalOcean API now supports querying Insights metrics and logs and managing alert rules and notification channels in public preview .
For available operations and endpoint details, see the DigitalOcean Insights API Reference .
DigitalOcean Insights is now available in public preview , providing dashboards, metrics, logs, traces, and metric alerts for supported DigitalOcean resources and regions.
For more information, see DigitalOcean Insights .
The Agent Development Kit (ADK), including the gradient-adk Python package and the gradient CLI, is deprecated.
You cannot deploy any new agents with ADK.
Agents already deployed with ADK continue to run normally and you are billed for model usage.
If you are using a DigitalOcean-hosted model, you are charged for those model keys .
Migration guidance and end-of-support timeline will be published in the future.
September 2026 30 September You can no longer install extensions on PostgreSQL Advanced Edition clusters with CREATE EXTENSION .
The pre-installed pg_repack , pg_stat_statements , pgaudit , plpgsql , and vector extensions remain available.
To request another extension, contact support .
See Supported PostgreSQL Extensions .
Organization owners and admins can now view and adjust resource limits for every team in their organization from the new Resource limits tab of the organization dashboard.
The tab shows per-resource usage and limits for each team, supports inline edits within each team’s tier maximum, and lets you request increases beyond the maximum on a team’s behalf.
For more information, see How to Manage Resource Limits for Organization Teams .
The following OpenAI model is now available on DigitalOcean Inference for serverless inference and Agent Development Kit: GPT-6.1 Sol For more information, see the Available Models page .
You can now set how long your DigitalOcean session remains active before you need to sign in again.
On the My Account page , the Session duration setting accepts whole-number values from 1 hour to 30 days and applies to all browsers and devices where you’re signed in.
29 September Isolated Worker Nodes for DigitalOcean Kubernetes (DOKS) are now in general availability .
Every worker node in an isolated cluster runs without a public IPv4 address, so nodes are removed from the public internet at the network level rather than only protected by a firewall.
Outbound traffic, including node provisioning and container image pulls, routes through a VPC NAT Gateway, and other resources in the same VPC reach the nodes over private addresses.
The Kubernetes API server stays publicly reachable so you can still manage the cluster.
You can enable isolation only when you create a cluster running Kubernetes 1.36 or later.
Released v1.175.0 of doctl , the official DigitalOcean CLI.
This release deprecates the doctl gradient commands.
doctl gradient agent commands have no CLI replacement.
To manage agents, use the control panel or API .
doctl gradient knowledge-base commands work but will be removed in a future release.
Use doctl knowledge-base instead.
To list models, regions, and OpenAI keys, use the doctl serverless-inference commands.
28 September Valkey 9 is now available for database clusters .
New clusters use Valkey 9 by default.
Valkey 8 remains available for new and existing clusters.
For version support, see Valkey version support and end-of-life dates .
The following Anthropic model is now available on DigitalOcean Inference for serverless inference and Agent Development Kit: Claude Sonnet 5.5 For more information, see the Available Models page .
25 September The following NVIDIA model is now available on DigitalOcean Inference for serverless inference and Agent Development Kit: Nemotron 3 Diarization For more information, see the Available Models page .
23 September The following TypeSafe AI model is now available on DigitalOcean Inference for inference: Jev For more information, see the Available Models page .
22 September VPC subnets and routes are now in public preview .
Subnets let you add IP ranges to an existing VPC network, and resources in a VPC’s subnets can reach each other.
Routes let you direct a subnet’s traffic to targets you manage, such as a Droplet acting as a firewall or VPN gateway.
Droplets need routing information to reach resources in other subnets, the same way they do for VPC peering.
A Droplet created before its VPC had more than one subnet needs its network service restarted .
A Droplet created before 2 October 2024, or one using a custom base image, needs its routes added manually .
Manage subnets and routes using the DigitalOcean API.
The Control Panel does not support them yet.
See How to Manage VPC Subnets and How to Manage Routes .
DigitalOcean Insights is now enabled by default when you create a new DigitalOcean Managed Agents resource.
Insights is in private preview .
The following Anthropic model is now available on DigitalOcean Inference for serverless inference , Agent Development Kit, and agents : Claude Opus 5.5 For more information, see the Available Models page .
The following OpenAI models are now available on DigitalOcean Inference for serverless inference : GPT-6 Sol GPT-6 Luna For more information, see the Available Models page .
21 September Managed Agents is now available in public preview for all users.
Managed Agents is a set of services that gives every agent its own microVM execution environment and governed tool access so that developers can scale agentic work without having to build and maintain infrastructure themselves.
Developers can pick from agent harnesses that they already use (like Claude Code or agents built with frameworks like LangGraph and Hermes), securely connect it to more than 16,000 tools and have their agents do meaningful work in seconds, from the Control Panel or the DigitalOcean CLI.
Teams can also register custom OCI images as sandbox templates with Bring-Your-Own-Template (BYOT).
DigitalOcean Harness Runtime combines the functionality of a lightweight microVM, built-in tools like chromium and a coding sandbox needed by agents to do work.
The product also offers rich lifecycle APIs that persist conversational history and working state across sessions, along with pause/resume/fork semantics so that developers can control costs and adapt workflows to the nonlinear quirks of agentic work.
Action Gateway gives agents governed access to 16,000+ tools through a single managed MCP endpoint.
This includes DigitalOcean-maintained tools such as Web Search, Web Fetch, Browser Automation, and DigitalOcean infrastructure management APIs, along with connectors for platforms like GitHub, HubSpot, Stripe, Snowflake, and more.
Teams can also extend the catalog with their own MCP servers and internal tools.
Release Notes Regional Availability Accounts Teams Organizations Pricing Stripe Projects Billing AI Assistant public Support DDoS Protection Product Lifecycle Stages Resource Limits Service-Level Agreements Security on DigitalOcean DigitalOcean IP ranges (CSV) In this article...
Release Notes Company About Careers Blog Legal Privacy Policy Trust Platform Docs Docs Home API Reference CLI Reference Release Notes llms.txt Trust Platform Community Tutorials Q&A Write for DOnations Currents Research Legal Code of Conduct Support Support Center Report Abuse © 2026 DigitalOcean, LLC.
All rights reserved We can't find any results for your search.
Try using different keywords or simplifying your search terms.
