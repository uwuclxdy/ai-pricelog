Novita Sandbox: Access Authentication Update - Novita AI Docs Documentation Index Fetch the complete documentation index at: /llms.txt Use this file to discover all available pages before exploring further.
Skip to main content Assistant Responses are generated using AI and may contain mistakes.
Contact support inclusionai/ling-3.0-flash-vl retires Dec 22, 2026, 16:00 UTC; Kimi K2 and legacy open-source LLMs retire Dec 31, 2026, 10:00 UTC.
Dec 22 notice · Kimi K2 notice · Dec 31 LLM notice Novita AI Docs home page Guides API Reference Changelog Go to Console Go to Console Search...
Navigation Changelog Novita Sandbox: Access Authentication Update Search...
⌘ K Changelog Dec 22, 2026 Sandbox Access Authentication Update Dec 22, 2026 Sandbox Token Rotation Dec 31, 2026 LLM Deprecation Dec 8, 2026 Security Advisory Dec 31, 2026 Model Deprecation Dec 22, 2026 Model Deprecation Nov 30, 2026 Sandbox Resource Update Nov 29, 2026 Fish Audio Model Deprecation Nov 29 and Dec 6, 2026 Model Deprecation Nov 11, 2026 Sandbox Upgrade Notice Nov 5, 2026 Sandbox Upgrade Notice Nov 26, 2026 Model Deprecation Nov 3, 2026 API Key Security Notice Nov 2, 2026 Sandbox Upgrade Notice Oct 28, 2026 New Sandbox Console Oct 23, 2026 Model Deprecation Oct 26, 2026 GPUs
Access Authentication Upgrade Oct 29, 2026 Model Deprecation Oct 9, 2026 Model Deprecation Sep 23, 2026 Sandbox Agent Skills Update Sep 29 & Oct 9, 2026 Model Deprecations Sep 18, 2026 Sandbox Upgrade Notice Sep 8, 2026 Sandbox Upgrade Notice Sep 30, 2026 Model Deprecations Aug 28, 2026 Updates Aug 14, 2026 Updates Aug 12, 2026 Updates Aug 11, 2026 Updates Aug 3, 2026 Updates Jul 7, 2026 Updates Jun 25, 2026 Updates Jun 23, 2026 Updates Jun 22, 2026 Updates Jun 17, 2026 Updates Sandbox SDK / CLI Upgrade Notice Sandbox SDK / CLI Upgrade Advance Notice LLM Serverless Model Deprecation Notice LLM
Serverless Model Deprecation Notice May 25, 2026 LLM Serverless Model Deprecation Notice April 17, 2026 LLM API Billing Rules Explained GPU Pricing Update Notice January 19, 2026 Product Updates LLM Serverless Model Deprecation Notice Nov 11, 2025 Updates Nov 3, 2025 Updates September 28, 2025 Updates September 19, 2025 Updates September 12, 2025 Updates September 5, 2025 Updates August 29, 2025 Updates August 22, 2025 Updates August 15, 2025 Updates August 8, 2025 Updates August 1, 2025 Updates July 31, 2025 Updates July 25, 2025 Updates July 18, 2025 Updates July 11, 2025 Updates July 4,
2025 Updates July 03, 2025 Notice June 20, 2025 Updates June 6, 2025 Updates May 30, 2025 Updates May 23, 2025 Updates May 16, 2025 Updates May 14, 2025 Notice May 9, 2025 Updates April 30, 2025 Updates April 25, 2025 Updates April 18, 2025 Updates April 11, 2025 Updates April 04, 2025 Updates March 28, 2025 Updates March 26, 2025 Notice March 21, 2025 Updates March 14, 2025 Updates February 14, 2025 February 6, 2025 January 24, 2025 January 22, 2025 January 16, 2025 January 9, 2025 December 26, 2024 December 19, 2024 December 7, 2024 November 27, 2024 November 11, 2024 October 19, 2024
September 6, 2024 July 24, 2024 July 19, 2024 June 2, 2024 May 28, 2024 May 9, 2024 April 29, 2024 April 19, 2024 April 11, 2024 April 7, 2024 March 20, 2024 March 14, 2024 February 29, 2024 English Changelog Novita Sandbox: Access Authentication Update Copy page Copy page Starting Jan 9, 2027, new sandboxes default to secure envd access and private port mapping.
Rotate tokens or update your SDK and API calls to keep services working.
Copy page Copy page 1.
Timeline and scope Starting January 9, 2027, 23:59:59 (UTC) , new sandboxes must use the secure configuration: secure on the system channel (envd) defaults to True , and allow_public_traffic on port mapping defaults to False .
Sandboxes created before the effective date are not affected.
Change Effective Scope Without a valid token System channel envd (secure) January 9, 2027, 23:59:59 (UTC) New sandboxes default to secure=True ; the system channel (commands, files, uploads and downloads) requires a credential 401 Port mapping (allow_public_traffic) January 9, 2027, 23:59:59 (UTC) New sandboxes default to allow_public_traffic=False ; the public URL requires a credential 403 1.1 System channel (envd secure) envd is the sandbox system channel (port 49983).
It carries command execution, file reads and writes, and uploads and downloads.
The secure parameter controls whether this channel requires a credential.
From the effective date, new sandboxes default to secure=True .
The create response carries envdAccessToken , and requests to the system channel must send X-Access-Token: <envdAccessToken> , otherwise they return 401.
Sandboxes created before the effective date are not affected; to enable authentication on one, rotate its tokens as described in 1.3.
1.2 Port mapping (allow_public_traffic) The port mapping exposes a service on the sandbox’s public URL, in the form 8000-<sandbox_id>.us-phx-1.sandbox.novita.ai .
allow_public_traffic controls whether that port allows anonymous access.
From the effective date, new sandboxes default to allow_public_traffic=False , so requests to their public URLs must carry trafficAccessToken in the Sandbox-Traffic-Access-Token header, otherwise they return 403.
Sandboxes created before the effective date are not affected and their existing public URLs remain accessible; to enable authentication on one, rotate its tokens as described in 1.3.
Credentials The two credentials are independent and must not be used interchangeably.
envdAccessToken ( X-Access-Token ) authenticates the system channel and confers control of the sandbox.
trafficAccessToken ( Sandbox-Traffic-Access-Token ) is used only for the service ports exposed on the public URL.
It is the only credential that may be shared with frontend applications or third parties.
Neither can substitute for the other.
1.3 Rotate credentials periodically (recommended) To strengthen sandbox security, the platform supports rotating the envd access token and the traffic access token on a running sandbox: no pause, resume or rebuild is required, the new token takes effect immediately and the old token is invalidated.
We recommend rotating both credentials periodically, and immediately if a credential may have been disclosed.
The two tokens are independent; rotating one does not affect the other.
Rotating the envd access token sets secure on the sandbox to true .
Rotation does not change your Novita API key.
With the official SDK 2.1.7 or later, connect to the sandbox and call the following methods: sandbox = Sandbox.connect(sandbox_id) envd_token = sandbox.rotate_access_token() traffic_token = sandbox.rotate_traffic_access_token() const sandbox = await Sandbox.connect(sandboxId) const envdToken = await sandbox.rotateAccessToken() const trafficToken = await sandbox.rotateTrafficAccessToken() After rotation the SDK uses the new envd token automatically.
When calling the public URL, replace the Sandbox-Traffic-Access-Token header with the new traffic token, and update any token cached in other services or scripts.
See Rotate envd Access Token and Traffic Access Token .
2.
How to adapt 2.1 Official SDK (Novita Sandbox SDK) Required version: novita-sandbox 2.1.7 or later (Python and JavaScript).
This version adds token rotation, and Sandbox.create defaults secure to True (no need to pass it).
If allow_public_traffic is omitted, it is not sent and the platform default applies ( False from the effective date).
The system channel credential is attached automatically by the SDK; the port mapping credential must be passed explicitly.
New sandbox: secure defaults to True .
Set allow_public_traffic=False explicitly and read the returned token.
sandbox = Sandbox.create(network={ "allow_public_traffic" : False }) token = sandbox.traffic_access_token # JS/TS: sandbox.trafficAccessToken Existing sandbox: no pause or rebuild is required.
Rotate the tokens as described in 1.3 to enable authentication.
Calling a service in the sandbox: host = sandbox.get_host(8000) requests.get( f "https://{host}/api/health" , headers={ "Sandbox-Traffic-Access-Token" : sandbox.traffic_access_token}, ) 2.2 E2B SDK Novita Sandbox is compatible with the E2B SDK.
If you connect through the E2B SDK rather than the Novita SDK, apply the following.
Required versions: Python 2.29.1 to 2.50.0 , JavaScript 2.30.1 to 2.50.0 ; 2.50.0 is recommended.
Versions 2.51.0 and later are not supported yet: since 2.51.0 the E2B SDK creates sandboxes via POST /v2/sandboxes , which the Novita API does not provide, and calls return 404 method not allowed .
Also set the environment variable E2B_VALIDATE_API_KEY=false : Novita API keys do not use the E2B key format, and without it the SDK fails during client-side validation.
New sandboxes: secure defaults to True .
Set allow_public_traffic=False explicitly: sandbox = Sandbox.create(network={ "allow_public_traffic" : False }) System channel authentication is handled by the SDK and needs no code change.
Existing sandboxes: the E2B SDK does not provide token rotation.
Use the Novita Sandbox SDK 2.1.7 or later and rotate the tokens as described in 2.1, then use the new trafficAccessToken for HTTP requests from the E2B SDK.
Calling a service in the sandbox: send the traffic token in the Sandbox-Traffic-Access-Token header, the same as with the Novita SDK.
2.3 API adaptation When calling the platform API directly, handle the credentials as follows.
The API address is https://api.<domain> (for example https://api.us-phx-1.sandbox.novita.ai ), with the header X-API-Key: <API key> .
This key authenticates the platform API only and cannot reach services inside a sandbox.
Create a sandbox: POST /sandboxes X-API-Key : <API key> Content-Type : application/json { "templateID" : "<template id>" , "secure" : true , "network" : { "allowPublicTraffic" : false } } The response carries envdAccessToken and trafficAccessToken .
Existing sandboxes: to enable authentication and rotate tokens, use the Novita Sandbox SDK 2.1.7 or later (see 2.1).
Rotate tokens: POST /sandboxes/{sandboxID}/rotate-token X-API-Key : <API key> Content-Type : application/json { "scope" : "envd" } POST /sandboxes/{sandboxID}/rotate-token X-API-Key : <API key> Content-Type : application/json { "scope" : "traffic" } The response returns envdAccessToken or trafficAccessToken , the new token.
The old token is invalidated immediately.
Accessing the sandbox: Target Address Header System channel (envd) https://49983-<sandbox_id>.<domain> X-Access-Token: <envdAccessToken> HTTP service https://<port>-<sandbox_id>.<domain> Sandbox-Traffic-Access-Token: <trafficAccessToken> Last modified on December 22, 2026 Sandbox Token Rotation Next ⌘ I On this page Back to top 1.
Timeline and scope 1.1 System channel (envd secure) 1.2 Port mapping (allow_public_traffic) Credentials 1.3 Rotate credentials periodically (recommended) 2.
How to adapt 2.1 Official SDK (Novita Sandbox SDK) 2.2 E2B SDK 2.3 API adaptation Novita AI Docs home page discord github x Community Discord Support Resources Pricing Models Agent Skill Company Novita AI Console discord github x Powered by This documentation is built and hosted on Mintlify, a developer documentation platform
