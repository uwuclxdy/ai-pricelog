Web Search | DeepSeek API Docs Skip to main content The Search API now supports image search: text-to-image and image-to-image search.
Click to view the guide .
DeepSeek API Docs Resources Integrations API Status FAQ English English 中文（中国） DeepSeek Platform 中 Quick Start API Guides API Reference News Change Log Model Capabilities Thinking Mode Multi-round Conversation Chat Prefix Completion (Beta) FIM Completion (Beta) JSON Output Tool Calls Context Caching Vision Files API Computer Use Tool APIs Web Search Web Fetch OCR Text to Speech Speech to Text Build a Chatbot Overview Web Tools File Parsing Conversation Title User Metadata Marker Model Content Safety Protocols Using the Responses API Using the Anthropic API Tool APIs Web Search On this page
Copy Markdown Copy Markdown Open Markdown Web Search The Search API returns structured search results and supports text search and image search, powered by DeepSeek's in-house search engine.
Search type Results Text search text (default) Web pages Image search text_to_image (search by text) or image_to_image (search by image) Results containing images and text The Search API is a raw JSON API and uses the same bearer authentication as the DeepSeek API.
POST https://api.deepseek.com/v1/tools/search See the Search API Reference for the complete request and response schemas.
Authentication ​ Send your API key and the JSON content type in the request headers: Header Required Value Authorization Yes Bearer <DeepSeek API Key> Content-Type Yes application/json Text Search ​ Request ​ Request fields: Field Type Required Default Description type string No text The search type.
Defaults to text for text search.
query string Yes - The search query.
Must contain 1 to 10000 Unicode characters and cannot be all whitespace.
Supports the query operators listed below.
count integer No 10 The number of results to return, between 1 and 50.
ori_question string No - The user's original question that triggered the search, between 1 and 10000 characters, to improve query understanding, with null treated as not provided.
localization string No "" An optional IP address used to localize search results.
need_content boolean No false Whether to return page content in content , which is always an empty string when false .
Unknown fields in the request body are ignored.
curl python curl https://api.deepseek.com/v1/tools/search \ -H "Authorization: Bearer <DeepSeek API Key>" \ -H "Content-Type: application/json" \ -d '{ "query": "DeepSeek V4 release", "count": 5, "need_content": true }' import requests response = requests .
post ( "https://api.deepseek.com/v1/tools/search" , headers = { "Authorization" : "Bearer <DeepSeek API Key>" , } , json = { "query" : "DeepSeek V4 release" , "count" : 5 , "need_content" : True , } , ) response .
raise_for_status ( ) for result in response .
json ( ) [ "results" ] : print ( result [ "title" ] , result [ "url" ] ) print ( result [ "summary" ] ) Query Operators ​ The query is forwarded with its search syntax intact.
The examples below combine operators with a search term; you can combine multiple operators in one query.
Operator Example Description site: DeepSeek site:github.com Restrict results to the given site, and to target multiple sites, separate the site: clauses with spaces and join them with OR , for example DeepSeek site:github.com OR site:huggingface.co .
-site: DeepSeek -site:example.com Exclude the given site, and separate multiple sites with spaces.
- DeepSeek -advertisement Exclude pages containing the term, and separate multiple terms with spaces.
-"..." DeepSeek -"release notes" Exclude pages containing the exact phrase, which can contain spaces, and separate multiple phrases with spaces.
"..." DeepSeek "exact phrase" Match an exact phrase, and separate multiple phrases with spaces.
lang: DeepSeek lang:zh,en Restrict results to the given language codes, separating multiple codes with commas, for example lang:zh,en .
after: DeepSeek after:2025 or DeepSeek after:2025-01-01 Restrict results to pages published after a date.
before: DeepSeek before:2026 or DeepSeek before:2026-06-01 Restrict results to pages published before a date.
For example: { "query": "DeepSeek site:github.com OR site:huggingface.co lang:en after:2025", "count": 10 } Response ​ A successful request returns HTTP 200 with type set to text and a results array.
A normal search with no matches returns an empty array.
Each item in results contains: Field Type Description rerank_score number A relevance score from 0 to 3 that combines signals such as relevance, authority, and freshness, with scores of 1.5 or above considered high-quality results.
title string The title of the result.
url string The URL of the result.
snippet string A short summary related to the query, typically 100 to 200 characters, intended for display in a UI.
summary string A long summary related to the query, typically 600 to 800 characters, intended to be read by a model.
content string The page content, which is empty when need_content is false or when the content is unavailable.
site_name string or null The name of the site, or null when unavailable.
site_icon string or null The URL of the site icon, or null when unavailable.
date string or null The publication time in UTC+8, formatted as RFC 3339 ( +08:00 ), or null when unknown.
authority integer The authority tier of the page, 0 to 4 ( -1 means unknown), with values of 3 or above indicating highly authoritative sources.
{ "type": "text", "results": [ { "rerank_score": 2.4, "title": "DeepSeek V4 model released", "url": "https://example.com/deepseek-v4", "snippet": "DeepSeek V4 is now available, with tool calling and long-context support.", "summary": "DeepSeek has released the V4 model.
The release adds improved tool calling and long-context support for agent workflows.", "content": "DeepSeek V4 is now generally available...", "site_name": "Example News", "site_icon": "https://example.com/favicon.ico", "date": "2026-06-01T08:00:00+08:00", "authority": 3 } ] } Image Search ​ Image search finds images with text or an image: text-to-image search uses type: text_to_image , and image-to-image search uses type: image_to_image .
Both return results that contain images and text.
Request (text-to-image) ​ Search with text.
Request fields: Field Type Required Default Description type string Yes - Set to text_to_image .
query string Yes - The search query.
Must contain 1 to 10000 Unicode characters and cannot be all whitespace.
count integer No 10 The number of results to return, between 1 and 50.
ori_question string No - The user's original question that triggered the search, between 1 and 10000 characters, to improve query understanding, with null treated as not provided.
localization string No "" An optional IP address used to localize search results.
need_content boolean No false Whether to return page content in content .
When false , content is an empty array.
Unknown fields in the request body are ignored.
image is not accepted for text_to_image and returns a 400 error.
curl https://api.deepseek.com/v1/tools/search \ -H "Authorization: Bearer <DeepSeek API Key>" \ -H "Content-Type: application/json" \ -d '{ "type": "text_to_image", "query": "DeepSeek V4 release poster", "count": 5 }' Request (image-to-image) ​ Search with an image, optionally with a text query.
Request fields: Field Type Required Default Description type string Yes - Set to image_to_image .
query string No - An optional auxiliary text query.
If provided, must contain 1 to 10000 Unicode characters and cannot be all whitespace.
image object Yes - The query image.
Must contain exactly one of url and base64 .
image.url string No - The URL of the query image: at most 8192 characters, an HTTP or HTTPS URL with a host, without a username or password.
image.base64 string No - The query image in standard base64, without a data: prefix.
The decoded image must be at most 32 MiB.
image.region object No Whole image The region of the query image to search, in relative coordinates [0, 1] .
x_min and y_min default to 0 , x_max and y_max default to 1 ; x_max must be greater than x_min , and y_max greater than y_min .
When set, only the cropped region is used for the search.
count integer No 10 The number of results to return, between 1 and 50.
ori_question string No - The user's original question that triggered the search, between 1 and 10000 characters, to improve query understanding, with null treated as not provided.
localization string No "" An optional IP address used to localize search results.
need_content boolean No false Whether to return page content in content .
When false , content is an empty array.
Unknown fields in the request body are ignored.
curl https://api.deepseek.com/v1/tools/search \ -H "Authorization: Bearer <DeepSeek API Key>" \ -H "Content-Type: application/json" \ -d '{ "type": "image_to_image", "image": { "url": "https://api-docs.deepseek.com/img/chatbot_response_blocks_en.webp", "region": {"x_min": 0.15, "y_min": 0.10, "x_max": 0.85, "y_max": 0.90} }, "query": "same style poster", "count": 5 }' To send the query image inline, use image.base64 instead of image.url : { "type": "image_to_image", "image": {"base64": "<BASE64_DATA>"} } Image Input Limits ​ Limit Value Supported formats JPEG, PNG, GIF (first frame), WebP Max
image size ( image.url / image.base64 ) 32 MiB Image dimensions 10 px to 8192 px per side image.url length 8192 characters Request body size 48 MiB Response ​ A successful request returns HTTP 200 with type echoing the search type and a results array.
A normal search with no matches returns an empty array.
Note: text search returns content as a string, and image search returns content as an array of interleaved text and image segments.
Each item in results contains: Field Type Description image object The best matching image on the page.
image.originurl string The URL of the original image on the source page.
It may be omitted and is not guaranteed to be reachable.
image.image_alt string Alternative text of the best matching image (the alt of the image at originurl ).
Empty string when missing or unmatched.
image.url string or null A temporary link to the original image, or null when unavailable.
See Image Links .
image.thumbnail_url string or null A temporary link to the thumbnail, or null when unavailable.
See Image Links .
rerank_score number A relevance score from 0 to 3 that combines signals such as relevance, authority, and freshness, with scores of 1.5 or above considered high-quality results.
title string The title of the result.
url string The URL of the page where the image appears.
snippet string A short summary related to the query, typically 100 to 200 characters, intended for display in a UI.
summary string A long summary related to the query, typically 600 to 800 characters, intended to be read by a model.
content array The page content as ordered text and image segments.
An empty array when need_content is false .
Each item is {"type": "text", "text": "..."} or {"type": "image", "img_url": "...", "img_alt": "..."} .
site_name string or null The name of the site, or null when unavailable.
site_icon string or null The URL of the site icon, or null when unavailable.
date string or null The publication time in UTC+8, formatted as RFC 3339 ( +08:00 ), or null when unknown.
authority integer The authority tier of the page, 0 to 4 ( -1 means unknown), with values of 3 or above indicating highly authoritative sources.
{ "type": "text_to_image", "results": [ { "image": { "originurl": "https://img.example.com/deepseek-v4-poster.png", "image_alt": "DeepSeek V4 release poster", "url": "https://example.com/image/<token>", "thumbnail_url": "https://example.com/image/<thumbnail-token>" }, "rerank_score": 2.1, "title": "DeepSeek V4 release poster", "url": "https://example.com/posters/deepseek-v4", "snippet": "DeepSeek V4 release poster with the model name and version.", "summary": "A poster for the DeepSeek V4 release, with the model name and version.", "content": [ {"type": "text", "text": "DeepSeek V4 is now
available."}, {"type": "image", "img_url": "https://img.example.com/deepseek-v4-poster.png", "img_alt": "DeepSeek V4 release poster"}, {"type": "text", "text": "See the official announcement for details."} ], "site_name": "Example News", "site_icon": "https://example.com/favicon.ico", "date": "2026-06-01T08:00:00+08:00", "authority": 2 } ] } Image Links ​ image.url and image.thumbnail_url are temporary links served by DeepSeek's image service.
They can be used directly, for example in an <img> tag, without an API key, and are not billed.
Links expire after 7 days; an expired link returns HTTP 410 , and an invalid or modified link returns HTTP 404 .
Run the search again to get new links.
The link format is not part of the API contract.
Treat a link as an opaque string and do not parse or modify it.
Accessing a link returns the image bytes as stored, without transcoding.
The Content-Type is the detected image type (JPEG, PNG, GIF or WebP), or application/octet-stream when the type cannot be detected.
Errors ​ Errors follow the OpenAI-compatible error format.
The param field is always null .
{ "error": { "message": "'count' must be between 1 and 50", "type": "invalid_request_error", "param": null, "code": "invalid_request_error" } } An input or query image blocked by content review returns 400 with message Content Exists Risk .
HTTP Status Description 400 The request headers or body are invalid, including malformed JSON or an invalid field value.
For image search, the query image may be unavailable, invalid or unsupported.
401 The API key is missing or invalid.
402 The account has insufficient balance.
408 Reading the request body timed out.
413 The request body is too large.
429 The Search QPS limit was exceeded.
500 An internal server error occurred.
503 The image preprocessing service is busy.
Retry later.
504 A downstream request timed out.
The Search API is read-only.
For HTTP 408, 429, or 5xx errors, wait and retry.
For HTTP 402, top up your account before retrying.
Do not retry other 4xx errors without changing the request.
Billing ​ The Search API is billed per successful request, not by tokens or by the number of returned results: API Unit Price Search API (text and image search) Per 1,000 successful requests $0.75 A request is billable only when it returns HTTP 200 and a non-empty results array.
Failed requests, empty results, timeouts, and image search requests that fail before the search (for example, an unavailable or invalid query image) are not billed.
count only controls how many results are returned and does not affect the per-request price.
Text search and image search share the same price and QPS quota.
Searches performed by the model through server-side tools are not billed (text search, image search and page fetch).
Only model token usage is billed.
Server-side tools include the web tools , the web_search tool in the Responses API, Web Search in Claude Code, and search in DeepSeek Harness when Web search provider is set to DeepSeek server-side search or Auto (the default).
Searches that call the Search API directly from the client are billed at the price above, such as search in DeepSeek Harness when Web search provider is DeepSeek Search API , and Codex Alpha Search .
Rate Limits ​ For each account, the Search QPS limit is: API QPS Limit Search 100 Text search and image search share the same quota.
The QPS (requests per second) limit is calculated at the account level, regardless of which API key is used, and is separate from the model concurrency limits.
Requests above the account-level QPS limit receive HTTP 429.
Previous Computer Use Next Web Fetch Authentication Text Search Request Response Image Search Request (text-to-image) Request (image-to-image) Response Errors Billing Rate Limits WeChat Official Account Community Email Discord Twitter More GitHub Copyright © 2026 DeepSeek, Inc.
