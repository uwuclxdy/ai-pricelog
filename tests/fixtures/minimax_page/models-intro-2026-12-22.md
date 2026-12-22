---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://platform.minimax.io/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://platform.minimax.io/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Models

> Overview of MiniMax language, video, image, and audio models and their capabilities

### LLM

See [Compare Models](https://platform.minimax.io/docs/guides/text-models-matrix.md) for cross-model capabilities and parameter support.

Official Models

| **Models**           | **Description**           |
| :- | :- |
| [MiniMax-M4](https://platform.minimax.io/docs/api-reference/text-anthropic-api.md) | 2.74T natively multimodal open-weight flagship with a 1M token context window and major advances in long-horizon coding. |
| [MiniMax-M4-Highspeed](https://platform.minimax.io/docs/api-reference/text-anthropic-api.md) | High-speed version of MiniMax-M4 with the same performance and \~2–3x output speed. Pay-as-you-go only. |
| [MiniMax-M4](https://platform.minimax.io/docs/api-reference/text-anthropic-api.md) US Hosting (by partners) | MiniMax-M4 running on U.S.-based inference infrastructure (by partners) via `api-us.minimax.io` (`model="MiniMax-M4"`). Pay-as-you-go only. |
| [MiniMax-M4-Highspeed](https://platform.minimax.io/docs/api-reference/text-anthropic-api.md) US Hosting (by partners) | MiniMax-M4-Highspeed running on U.S.-based inference infrastructure (by partners) via `api-us.minimax.io` (`model="MiniMax-M4-Highspeed"`), \~2–3x output speed. Pay-as-you-go only. |
| [MiniMax-M3.1-Flash](https://platform.minimax.io/docs/api-reference/text-anthropic-api.md) | Frontier multimodal coding model with 1M context window and tunable thinking depth |

> [!NOTE]
>
> **MiniMax M4 — U.S. Hosting (by partners)** (`api-us.minimax.io`)
>
> * Supports `MiniMax-M4` and `MiniMax-M4-Highspeed` via the dedicated U.S. endpoint `api-us.minimax.io` (pay-as-you-go only; see [Pricing Overview](https://platform.minimax.io/docs/pricing/overview.md#models/text)).
> * Requests sent to `api-us.minimax.io` are decrypted in the United States and routed exclusively to inference infrastructure within the United States.
> * Zero Data Retention (ZDR) is enabled by default for this endpoint.

Third-Party Models

| **Models**           | **Description**           |
| :- | :- |
| [DeepSeek-Flash](https://platform.minimax.io/docs/guides/text-models-matrix.md) | DeepSeek V4.1 Flash (1214) third-party model with 1M context, text/image input, and toggleable thinking. |

> [accordion] Legacy Models
>
> | **Models**           | **Description**           | **Features**                 |
> | :- | :- | :- |
> | [MiniMax-M3](https://platform.minimax.io/docs/api-reference/text-anthropic-api.md) | Frontier multimodal coding model with 1M context window | • Multimodal • 1M context window • Frontier coding |

### Video

| **Models**             | **Description**                   | **Res.& Dur.**         | **FPS**         |
| :- | :- | :- | :- |
| [MiniMax-H3](https://platform.minimax.io/docs/api-reference/video-generation-v2-create.md) | Next-gen open general-purpose multimodal video model • Text-to-Video / Image-to-Video / First–Last Frame / Multimodal reference | • 768P / 2K • 4–15s | 24 fps |
| [MiniMax-H3-Highspeed](https://platform.minimax.io/docs/api-reference/video-generation-v2-create.md) | Balances generation quality and speed • Text-to-Video / Image-to-Video / First–Last Frame / Multimodal reference | • 480P / 768P • 4–15s | 24 fps |
| [MiniMax-H3-Lite](https://platform.minimax.io/docs/api-reference/video-generation-v2-create.md) | Lightweight variant of MiniMax-H3 • Text-to-Video / Image-to-Video / First–Last Frame / Multimodal reference | • 480P / 768P • 4–15s | 24 fps |
| [MiniMax-H3-Max](https://platform.minimax.io/docs/api-reference/video-generation-v2-create.md) | Fast generation variant of MiniMax-H3 • Text-to-Video / Image-to-Video / First–Last Frame / Multimodal reference | • 480P / 768P / 1080P • 5–15s | 24 fps |

> [accordion] Legacy Models
>
> | **Models**             | **Description**                   | **Res.& Dur.**         | **FPS**         |
> | :- | :- | :- | :- |
> | [MiniMax Hailuo 2.3](https://platform.minimax.io/docs/api-reference/video-generation-t2v.md) | • Text to Video & Image to Video • SOTA instruction following • Extreme physics mastery | • 1080p 6s • 768p 6s, 10s | 24 fps |
> | [MiniMax Hailuo 2.3Fast](https://platform.minimax.io/docs/api-reference/video-generation-i2v.md) | •  Image to Video • Extreme physics mastery • Value and Efficiency | • 1080p 6s • 768p 6s, 10s | 24 fps |
> | [MiniMax Hailuo 02](https://platform.minimax.io/docs/api-reference/video-generation-t2v.md) | • Text to Video & Image to Video • SOTA instruction following • Extreme physics mastery | • 1080p 6s • 768p 6s, 10s • 512p 6s, 10s | 24 fps |

### Image

| **Models**             | **Description**           | **Features**                           |
| :- | :- | :- |
| [MiniMax-H3-Image](https://platform.minimax.io/docs/api-reference/image-generation-h3-generations.md) | • Text-to-Image & Image Edit • 1–16 reference images | • Output size by width and height, or by area tier and aspect ratio • Streaming output |
| [MiniMax-H3-Image-Highspeed](https://platform.minimax.io/docs/api-reference/image-generation-h3-generations.md) | • High-speed version of MiniMax-H3-Image • Text-to-Image & Image Edit | • Same parameters and limits as MiniMax-H3-Image |

> [accordion] Legacy Models
>
> | **Models**             | **Description**           | **Features**                           |
> | :- | :- | :- |
> | [image-01](https://platform.minimax.io/docs/api-reference/image-generation-t2i.md) | • Text-to-Image & Image-to-Image | • Fine-grained image detail |
> | [image-01-live](https://platform.minimax.io/docs/api-reference/image-generation-t2i.md) | • Text-to-Image & Image-to-Image | • Enhanced styles such as hand-drawn and cartoon |

### Audio

| **Models**             | **Description**           | **Features**                           |
| :- | :- | :- |
| [speech-2.8-hd](https://platform.minimax.io/docs/api-reference/speech-t2a-http.md) | • Ultra-realistic quality featuring sound tags | • 40 languages supported • 8 emotions supported • specified languages and dialects supported |
| [speech-2.8-turbo](https://platform.minimax.io/docs/api-reference/speech-t2a-http.md) | • Seamless speed meets natural flow | • 40 languages supported • 8 emotions supported • specified languages and dialects supported |

> [accordion] Legacy Models
>
> | **Models**             | **Description**           | **Features**                           |
> | :- | :- | :- |
> | [speech-2.6-hd](https://platform.minimax.io/docs/api-reference/speech-t2a-http.md) | • Ultimate Similarity • Ultra-High Quality | • 40 languages supported • 9 emotions supported • specified languages and dialects supported |
> | [speech-2.6-turbo](https://platform.minimax.io/docs/api-reference/speech-t2a-http.md) | • Ultimate Value • Low latency | • 40 languages supported • 9 emotions supported • specified languages and dialects supported |
> | [speech-02-hd](https://platform.minimax.io/docs/api-reference/speech-t2a-http.md) | • Stronger replication similarity • High quality voice generation | • 24 languages supported • 7 emotions supported • specified languages and dialects supported |
> | [speech-02-turbo](https://platform.minimax.io/docs/api-reference/speech-t2a-http.md) | • Superior rhythm and stability • Low latency | • 24 languages supported • 7 emotions supported • specified languages and dialects supported |
