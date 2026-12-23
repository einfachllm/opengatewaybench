//! A deterministic fake LLM for load tests, speaking OpenAI Chat Completions,
//! OpenAI Responses, and Anthropic Messages (both non-streamed and SSE streamed).
//!
//! The gateway sends its `upstream_model` as the request's `model`; that name
//! selects a *profile* (timing, length, error/brownout/mid-stream injection,
//! tool calls) from a JSON file, so one fake serves fast, realistic, slow,
//! flaky, brownout, and tool-calling models side by side.
//!
//! Timing model (all dialects):
//! - `ttft_ms` (or `brownout_ttft_ms` on brownout hits): wait before response
//!   headers, so upstream TTFB and client TTFB measure time-to-first-token.
//! - `tokens` x `inter_token_ms`: generation time. Streams emit one SSE chunk
//!   per token at that pace; non-streamed answers wait the same total before
//!   returning the JSON body.
//!
//! Response IDs are unique per request (`chatcmpl-fake-<seq>`, `msg-fake-<seq>`,
//! `resp-fake-<seq>`): gateways that key request/spend logs on the upstream ID
//! (such as LiteLLM's `LiteLLM_SpendLogs`) would otherwise collide or collapse
//! rows onto a single primary key.

use std::collections::BTreeMap;
use std::net::SocketAddr;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use std::time::Duration;

use axum::body::{Body, Bytes};
use axum::extract::State;
use axum::http::{header, HeaderValue, StatusCode};
use axum::response::{IntoResponse, Response};
use axum::routing::{get, post};
use axum::{Json, Router};
use serde::Deserialize;
use serde_json::{json, Value};

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
struct Profile {
    /// Wait before the response headers, in ms.
    #[serde(default)]
    ttft_ms: u64,
    /// Wait between two tokens, in ms.
    #[serde(default)]
    inter_token_ms: u64,
    /// Completion length in tokens (= stream token chunks).
    #[serde(default = "default_tokens")]
    tokens: u64,
    /// Fraction of requests answered with `error_status` (0.0 - 1.0).
    #[serde(default)]
    error_rate: f64,
    /// The status an injected error answers with (500, 429, 503, ...).
    #[serde(default = "default_error_status")]
    error_status: u16,
    /// `"prng"` (default: seeded SplitMix64, avoids retry/LB lock-step) or `"periodic"`.
    #[serde(default = "default_error_mode")]
    error_mode: String,
    /// Fraction of requests experiencing tail-latency brownouts (0.0 - 1.0).
    #[serde(default)]
    brownout_rate: f64,
    /// TTFT in ms applied when a request hits a brownout.
    #[serde(default = "default_brownout_ttft_ms")]
    brownout_ttft_ms: u64,
    /// Fraction of streaming requests aborted mid-stream after headers + partial tokens.
    #[serde(default)]
    mid_stream_error_rate: f64,
    /// Number of token chunks emitted before aborting a mid-stream error request.
    #[serde(default = "default_mid_stream_tokens")]
    mid_stream_error_tokens: u64,
    /// Emit structured tool_calls / tool_use responses when tools are provided.
    #[serde(default)]
    emit_tool_calls: bool,
}

fn default_tokens() -> u64 {
    16
}
fn default_error_status() -> u16 {
    500
}
fn default_error_mode() -> String {
    "prng".to_owned()
}
fn default_brownout_ttft_ms() -> u64 {
    3000
}
fn default_mid_stream_tokens() -> u64 {
    8
}

#[derive(Default)]
struct Counters {
    requests: AtomicU64,
    succeeded: AtomicU64,
    errors: AtomicU64,
    mid_stream_errors: AtomicU64,
    brownouts: AtomicU64,
    prompt_tokens: AtomicU64,
    completion_tokens: AtomicU64,
    bytes_received: AtomicU64,
}

struct ProfileState {
    profile: Profile,
    counters: Counters,
}

struct AppState {
    /// Sorted, so `/stats` is stable and diffable.
    profiles: BTreeMap<String, ProfileState>,
    /// The profile an unknown model name falls back to.
    default: String,
    seed: u64,
    id_seq: AtomicU64,
    unknown: AtomicU64,
}

const BUILTIN_PROFILES: &str = r#"{
  "default": "fake-fast",
  "profiles": {
    "fake-fast":                 {"ttft_ms": 0,   "inter_token_ms": 0,  "tokens": 16},
    "fake-realistic":            {"ttft_ms": 300, "inter_token_ms": 20, "tokens": 100},
    "claude-haiku-4-5":            {"ttft_ms": 300, "inter_token_ms": 20, "tokens": 100},
    "fake-slow":                 {"ttft_ms": 500, "inter_token_ms": 50, "tokens": 200},
    "fake-flaky":                {"ttft_ms": 20,  "inter_token_ms": 0,  "tokens": 16, "error_rate": 0.2,  "error_status": 500, "error_mode": "prng"},
    "fake-ratelimited-upstream": {"ttft_ms": 5,   "inter_token_ms": 0,  "tokens": 16, "error_rate": 0.25, "error_status": 429, "error_mode": "prng"},
    "fake-brownout":             {"ttft_ms": 15,  "inter_token_ms": 0,  "tokens": 16, "brownout_rate": 0.1, "brownout_ttft_ms": 3000},
    "fake-stream-drop":          {"ttft_ms": 50,  "inter_token_ms": 10, "tokens": 40, "mid_stream_error_rate": 0.2, "mid_stream_error_tokens": 8},
    "fake-tools":                {"ttft_ms": 0,   "inter_token_ms": 0,  "tokens": 24, "emit_tool_calls": true}
  }
}"#;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct ProfileFile {
    default: String,
    profiles: BTreeMap<String, Profile>,
}

fn load_profiles() -> Result<ProfileFile, String> {
    let path = std::env::var("FAKE_PROFILES").ok();
    let raw = match &path {
        Some(p) => std::fs::read_to_string(p).map_err(|e| format!("read {p}: {e}"))?,
        None => BUILTIN_PROFILES.to_owned(),
    };
    let file: ProfileFile =
        serde_json::from_str(&raw).map_err(|e| format!("parse profiles: {e}"))?;
    if !file.profiles.contains_key(&file.default) {
        return Err(format!("default profile {:?} is not defined", file.default));
    }
    for (name, p) in &file.profiles {
        for (field, rate) in [
            ("error_rate", p.error_rate),
            ("brownout_rate", p.brownout_rate),
            ("mid_stream_error_rate", p.mid_stream_error_rate),
        ] {
            if !(0.0..=1.0).contains(&rate) {
                return Err(format!("{name}: {field} must be within 0.0..=1.0"));
            }
        }
        if !matches!(p.error_mode.as_str(), "prng" | "periodic") {
            return Err(format!(
                "{name}: error_mode must be \"prng\" or \"periodic\", got {:?}",
                p.error_mode
            ));
        }
        if StatusCode::from_u16(p.error_status).is_err() {
            return Err(format!("{name}: bad error_status {}", p.error_status));
        }
    }
    Ok(file)
}

impl AppState {
    fn profile(&self, model: &str) -> &ProfileState {
        match self.profiles.get(model) {
            Some(p) => p,
            None => {
                self.unknown.fetch_add(1, Ordering::Relaxed);
                &self.profiles[&self.default]
            }
        }
    }

    fn next_id(&self, prefix: &str) -> String {
        let id = self.id_seq.fetch_add(1, Ordering::Relaxed) + 1;
        format!("{prefix}-{id}")
    }
}

/// Deterministic SplitMix64 mixer mapping `(seed, domain, n)` -> `[0.0, 1.0)`.
fn splitmix_unit(seed: u64, domain: u64, n: u64) -> f64 {
    let mut z = seed
        .wrapping_add(domain.wrapping_mul(0x9e37_79b9_7f4a_7c15))
        .wrapping_add(n.wrapping_mul(0xbf58_476d_1ce4_e5b9));
    z = (z ^ (z >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
    z ^= z >> 31;
    ((z >> 11) as f64) * (1.0 / ((1u64 << 53) as f64))
}

fn injects_periodic(n: u64, rate: f64) -> bool {
    if rate <= 0.0 {
        return false;
    }
    if rate >= 1.0 {
        return true;
    }
    ((n + 1) as f64 * rate).floor() > (n as f64 * rate).floor()
}

fn injects_event(seed: u64, domain: u64, n: u64, rate: f64, mode: &str) -> bool {
    if rate <= 0.0 {
        return false;
    }
    if rate >= 1.0 {
        return true;
    }
    if mode == "periodic" {
        injects_periodic(n, rate)
    } else {
        splitmix_unit(seed, domain, n) < rate
    }
}

fn openai_usage(prompt_tokens: u64, completion_tokens: u64) -> Value {
    json!({
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
    })
}

fn chat_chunk(id: &str, model: &str, delta: Value, finish: Option<&str>) -> Bytes {
    let obj = json!({
        "id": id,
        "object": "chat.completion.chunk",
        "created": 1_700_000_000,
        "model": model,
        "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
    });
    Bytes::from(format!("data: {obj}\n\n"))
}

fn first_tool_name(req: &Value) -> Option<String> {
    let tools = req.get("tools")?.as_array()?;
    let first = tools.first()?;
    if let Some(name) = first
        .get("function")
        .and_then(|f| f.get("name"))
        .and_then(Value::as_str)
    {
        return Some(name.to_owned());
    }
    first
        .get("name")
        .and_then(Value::as_str)
        .map(ToOwned::to_owned)
}

fn error_response(status_code: u16, anthropic: bool) -> Response {
    let status = StatusCode::from_u16(status_code).unwrap_or(StatusCode::INTERNAL_SERVER_ERROR);
    let payload = if anthropic {
        json!({
            "type": "error",
            "error": {
                "type": if status == StatusCode::TOO_MANY_REQUESTS { "rate_limit_error" } else { "api_error" },
                "message": "injected upstream error"
            }
        })
    } else {
        json!({
            "error": {
                "message": "injected upstream error",
                "type": if status == StatusCode::TOO_MANY_REQUESTS { "rate_limit_error" } else { "server_error" }
            }
        })
    };
    let mut resp = (status, Json(payload)).into_response();
    if status == StatusCode::TOO_MANY_REQUESTS {
        resp.headers_mut()
            .insert(header::RETRY_AFTER, HeaderValue::from_static("1"));
    }
    resp
}

// ---------- OpenAI Chat Completions (/v1/chat/completions) ----------

async fn chat_completions(State(state): State<Arc<AppState>>, body: Bytes) -> Response {
    let request: Value = match serde_json::from_slice(&body) {
        Ok(v) => v,
        Err(_) => {
            return (
                StatusCode::BAD_REQUEST,
                Json(json!({"error": {"message": "invalid JSON", "type": "invalid_request_error"}})),
            )
                .into_response()
        }
    };
    let model = request
        .get("model")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_owned();
    let stream = request
        .get("stream")
        .and_then(Value::as_bool)
        .unwrap_or(false);
    let include_usage = request
        .get("stream_options")
        .and_then(|o| o.get("include_usage"))
        .and_then(Value::as_bool)
        .unwrap_or(false);
    let prompt_tokens = (body.len() as u64 / 4).max(1);
    let tool_name = first_tool_name(&request);

    let ps = state.profile(&model);
    let p = ps.profile.clone();
    let n = ps.counters.requests.fetch_add(1, Ordering::Relaxed);
    ps.counters
        .bytes_received
        .fetch_add(body.len() as u64, Ordering::Relaxed);

    let is_brownout = injects_event(state.seed, 1, n, p.brownout_rate, &p.error_mode);
    if is_brownout {
        ps.counters.brownouts.fetch_add(1, Ordering::Relaxed);
    }
    let ttft = if is_brownout {
        p.brownout_ttft_ms
    } else {
        p.ttft_ms
    };
    if ttft > 0 {
        tokio::time::sleep(Duration::from_millis(ttft)).await;
    }

    if injects_event(state.seed, 2, n, p.error_rate, &p.error_mode) {
        ps.counters.errors.fetch_add(1, Ordering::Relaxed);
        return error_response(p.error_status, false);
    }

    let resp_id = state.next_id("chatcmpl-fake");
    let use_tool_call = p.emit_tool_calls && tool_name.is_some();

    if !stream {
        if p.tokens > 0 && p.inter_token_ms > 0 {
            tokio::time::sleep(Duration::from_millis(p.tokens * p.inter_token_ms)).await;
        }
        ps.counters.succeeded.fetch_add(1, Ordering::Relaxed);
        ps.counters
            .prompt_tokens
            .fetch_add(prompt_tokens, Ordering::Relaxed);
        ps.counters
            .completion_tokens
            .fetch_add(p.tokens, Ordering::Relaxed);

        let choice = if let (true, Some(tname)) = (use_tool_call, tool_name) {
            json!({
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": Value::Null,
                    "tool_calls": [{
                        "id": format!("call_{resp_id}"),
                        "type": "function",
                        "function": {
                            "name": tname,
                            "arguments": "{\"query\":\"benchmark\",\"limit\":5}"
                        }
                    }]
                },
                "finish_reason": "tool_calls",
            })
        } else {
            let content = "tok ".repeat(p.tokens as usize);
            json!({
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            })
        };

        return Json(json!({
            "id": resp_id,
            "object": "chat.completion",
            "created": 1_700_000_000,
            "model": model,
            "choices": [choice],
            "usage": openai_usage(prompt_tokens, p.tokens),
        }))
        .into_response();
    }

    let mid_drop = injects_event(state.seed, 3, n, p.mid_stream_error_rate, &p.error_mode);
    let drop_at = p.mid_stream_error_tokens.min(p.tokens).max(1);
    if mid_drop {
        ps.counters
            .mid_stream_errors
            .fetch_add(1, Ordering::Relaxed);
    } else {
        ps.counters.succeeded.fetch_add(1, Ordering::Relaxed);
        ps.counters
            .prompt_tokens
            .fetch_add(prompt_tokens, Ordering::Relaxed);
        ps.counters
            .completion_tokens
            .fetch_add(p.tokens, Ordering::Relaxed);
    }

    let total = p.tokens;
    let inter = Duration::from_millis(p.inter_token_ms);
    let events = futures_util::stream::unfold(0u64, move |i| {
        let model = model.clone();
        let resp_id = resp_id.clone();
        let tool_name = tool_name.clone();
        async move {
            if mid_drop && i > drop_at {
                if i == drop_at + 1 {
                    return Some((
                        Err(std::io::Error::new(
                            std::io::ErrorKind::ConnectionReset,
                            "injected mid-stream reset",
                        )),
                        i + 1,
                    ));
                }
                return None;
            }
            let frame = if i == 0 {
                if let (true, Some(tname)) = (use_tool_call, tool_name.as_deref()) {
                    chat_chunk(
                        &resp_id,
                        &model,
                        json!({
                            "role": "assistant",
                            "tool_calls": [{
                                "index": 0,
                                "id": format!("call_{resp_id}"),
                                "type": "function",
                                "function": {"name": tname, "arguments": ""}
                            }]
                        }),
                        None,
                    )
                } else {
                    chat_chunk(&resp_id, &model, json!({"role": "assistant"}), None)
                }
            } else if i <= total {
                if !inter.is_zero() {
                    tokio::time::sleep(inter).await;
                }
                if use_tool_call {
                    let piece = if i == 1 {
                        "{\"query\":\""
                    } else if i == total {
                        "ok\",\"limit\":5}"
                    } else {
                        "x"
                    };
                    chat_chunk(
                        &resp_id,
                        &model,
                        json!({"tool_calls": [{"index": 0, "function": {"arguments": piece}}]}),
                        None,
                    )
                } else {
                    chat_chunk(&resp_id, &model, json!({"content": "tok "}), None)
                }
            } else if i == total + 1 {
                let reason = if use_tool_call { "tool_calls" } else { "stop" };
                chat_chunk(&resp_id, &model, json!({}), Some(reason))
            } else if i == total + 2 && include_usage {
                let obj = json!({
                    "id": resp_id,
                    "object": "chat.completion.chunk",
                    "created": 1_700_000_000,
                    "model": model,
                    "choices": [],
                    "usage": openai_usage(prompt_tokens, total),
                });
                Bytes::from(format!("data: {obj}\n\n"))
            } else if i == total + 2 || (i == total + 3 && include_usage) {
                Bytes::from_static(b"data: [DONE]\n\n")
            } else {
                return None;
            };
            Some((Ok::<_, std::io::Error>(frame), i + 1))
        }
    });
    (
        [
            (header::CONTENT_TYPE, "text/event-stream"),
            (header::CACHE_CONTROL, "no-cache"),
        ],
        Body::from_stream(events),
    )
        .into_response()
}

// ---------- OpenAI Responses API (/v1/responses) ----------

fn responses_object(resp_id: &str, item_id: &str, model: &str, status: &str, text: Option<&str>, prompt_tokens: u64, completion_tokens: u64) -> Value {
    let mut obj = json!({
        "id": resp_id,
        "object": "response",
        "created_at": 1_700_000_000,
        "model": model,
        "status": status,
        "output": [],
    });
    if let Some(t) = text {
        obj["output"] = json!([{
            "type": "message",
            "id": item_id,
            "role": "assistant",
            "status": "completed",
            "content": [{
                "type": "output_text",
                "text": t,
                "annotations": [],
                "logprobs": [],
            }]
        }]);
        obj["usage"] = json!({
            "input_tokens": prompt_tokens,
            "input_tokens_details": {"cached_tokens": 0},
            "output_tokens": completion_tokens,
            "output_tokens_details": {"reasoning_tokens": 0},
            "total_tokens": prompt_tokens + completion_tokens,
        });
    }
    obj
}

fn responses_sse(event: &str, seq: u64, mut payload: Value) -> Bytes {
    if let Some(map) = payload.as_object_mut() {
        map.insert("type".to_owned(), Value::String(event.to_owned()));
        map.insert("sequence_number".to_owned(), json!(seq));
    }
    Bytes::from(format!("event: {event}\ndata: {payload}\n\n"))
}

async fn responses_api(State(state): State<Arc<AppState>>, body: Bytes) -> Response {
    let request: Value = match serde_json::from_slice(&body) {
        Ok(v) => v,
        Err(_) => {
            return (
                StatusCode::BAD_REQUEST,
                Json(json!({"error": {"message": "invalid JSON", "type": "invalid_request_error"}})),
            )
                .into_response()
        }
    };
    let model = request
        .get("model")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_owned();
    let stream = request
        .get("stream")
        .and_then(Value::as_bool)
        .unwrap_or(false);
    let prompt_tokens = (body.len() as u64 / 4).max(1);

    let ps = state.profile(&model);
    let p = ps.profile.clone();
    let n = ps.counters.requests.fetch_add(1, Ordering::Relaxed);
    ps.counters
        .bytes_received
        .fetch_add(body.len() as u64, Ordering::Relaxed);

    let is_brownout = injects_event(state.seed, 1, n, p.brownout_rate, &p.error_mode);
    if is_brownout {
        ps.counters.brownouts.fetch_add(1, Ordering::Relaxed);
    }
    let ttft = if is_brownout {
        p.brownout_ttft_ms
    } else {
        p.ttft_ms
    };
    if ttft > 0 {
        tokio::time::sleep(Duration::from_millis(ttft)).await;
    }

    if injects_event(state.seed, 2, n, p.error_rate, &p.error_mode) {
        ps.counters.errors.fetch_add(1, Ordering::Relaxed);
        return error_response(p.error_status, false);
    }

    let resp_id = state.next_id("resp-fake");
    let item_id = state.next_id("msg-item");
    let full_text = "tok ".repeat(p.tokens as usize);

    if !stream {
        if p.tokens > 0 && p.inter_token_ms > 0 {
            tokio::time::sleep(Duration::from_millis(p.tokens * p.inter_token_ms)).await;
        }
        ps.counters.succeeded.fetch_add(1, Ordering::Relaxed);
        ps.counters
            .prompt_tokens
            .fetch_add(prompt_tokens, Ordering::Relaxed);
        ps.counters
            .completion_tokens
            .fetch_add(p.tokens, Ordering::Relaxed);
        return Json(responses_object(
            &resp_id,
            &item_id,
            &model,
            "completed",
            Some(&full_text),
            prompt_tokens,
            p.tokens,
        ))
        .into_response();
    }

    let mid_drop = injects_event(state.seed, 3, n, p.mid_stream_error_rate, &p.error_mode);
    let drop_at = p.mid_stream_error_tokens.min(p.tokens).max(1);
    if mid_drop {
        ps.counters
            .mid_stream_errors
            .fetch_add(1, Ordering::Relaxed);
    } else {
        ps.counters.succeeded.fetch_add(1, Ordering::Relaxed);
        ps.counters
            .prompt_tokens
            .fetch_add(prompt_tokens, Ordering::Relaxed);
        ps.counters
            .completion_tokens
            .fetch_add(p.tokens, Ordering::Relaxed);
    }

    let total = p.tokens;
    let inter = Duration::from_millis(p.inter_token_ms);
    let events = futures_util::stream::unfold(0u64, move |i| {
        let model = model.clone();
        let resp_id = resp_id.clone();
        let item_id = item_id.clone();
        let full_text = full_text.clone();
        async move {
            // Indices: 0..=3 preamble, 4..=total+3 token deltas, total+4..=total+7 closing frames.
            if mid_drop && i > drop_at + 3 {
                if i == drop_at + 4 {
                    return Some((
                        Err(std::io::Error::new(
                            std::io::ErrorKind::ConnectionReset,
                            "injected mid-stream reset",
                        )),
                        i + 1,
                    ));
                }
                return None;
            }
            let frame = if i == 0 {
                responses_sse(
                    "response.created",
                    i,
                    json!({"response": responses_object(&resp_id, &item_id, &model, "in_progress", None, prompt_tokens, 0)}),
                )
            } else if i == 1 {
                responses_sse(
                    "response.in_progress",
                    i,
                    json!({"response": responses_object(&resp_id, &item_id, &model, "in_progress", None, prompt_tokens, 0)}),
                )
            } else if i == 2 {
                responses_sse(
                    "response.output_item.added",
                    i,
                    json!({
                        "output_index": 0,
                        "item": {"type": "message", "id": item_id, "role": "assistant", "status": "in_progress", "content": []}
                    }),
                )
            } else if i == 3 {
                responses_sse(
                    "response.content_part.added",
                    i,
                    json!({
                        "item_id": item_id,
                        "output_index": 0,
                        "content_index": 0,
                        "part": {"type": "output_text", "text": "", "annotations": [], "logprobs": []}
                    }),
                )
            } else if i <= total + 3 {
                if !inter.is_zero() {
                    tokio::time::sleep(inter).await;
                }
                responses_sse(
                    "response.output_text.delta",
                    i,
                    json!({
                        "item_id": item_id,
                        "output_index": 0,
                        "content_index": 0,
                        "delta": "tok ",
                        "logprobs": []
                    }),
                )
            } else if i == total + 4 {
                responses_sse(
                    "response.output_text.done",
                    i,
                    json!({
                        "item_id": item_id,
                        "output_index": 0,
                        "content_index": 0,
                        "text": full_text,
                        "logprobs": []
                    }),
                )
            } else if i == total + 5 {
                responses_sse(
                    "response.content_part.done",
                    i,
                    json!({
                        "item_id": item_id,
                        "output_index": 0,
                        "content_index": 0,
                        "part": {"type": "output_text", "text": full_text, "annotations": [], "logprobs": []}
                    }),
                )
            } else if i == total + 6 {
                responses_sse(
                    "response.output_item.done",
                    i,
                    json!({
                        "output_index": 0,
                        "item": {
                            "type": "message",
                            "id": item_id,
                            "role": "assistant",
                            "status": "completed",
                            "content": [{"type": "output_text", "text": full_text, "annotations": [], "logprobs": []}]
                        }
                    }),
                )
            } else if i == total + 7 {
                responses_sse(
                    "response.completed",
                    i,
                    json!({"response": responses_object(&resp_id, &item_id, &model, "completed", Some(&full_text), prompt_tokens, total)}),
                )
            } else {
                return None;
            };
            Some((Ok::<_, std::io::Error>(frame), i + 1))
        }
    });
    (
        [
            (header::CONTENT_TYPE, "text/event-stream"),
            (header::CACHE_CONTROL, "no-cache"),
        ],
        Body::from_stream(events),
    )
        .into_response()
}

// ---------- Anthropic Messages API (/v1/messages) ----------

async fn messages(State(state): State<Arc<AppState>>, body: Bytes) -> Response {
    let request: Value = match serde_json::from_slice(&body) {
        Ok(v) => v,
        Err(_) => {
            return (
                StatusCode::BAD_REQUEST,
                Json(json!({
                    "type": "error",
                    "error": {"type": "invalid_request_error", "message": "invalid JSON"}
                })),
            )
                .into_response()
        }
    };
    let model = request
        .get("model")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_owned();
    let stream = request
        .get("stream")
        .and_then(Value::as_bool)
        .unwrap_or(false);
    let prompt_tokens = (body.len() as u64 / 4).max(1);
    let tool_name = first_tool_name(&request);

    let ps = state.profile(&model);
    let p = ps.profile.clone();
    let n = ps.counters.requests.fetch_add(1, Ordering::Relaxed);
    ps.counters
        .bytes_received
        .fetch_add(body.len() as u64, Ordering::Relaxed);

    let is_brownout = injects_event(state.seed, 1, n, p.brownout_rate, &p.error_mode);
    if is_brownout {
        ps.counters.brownouts.fetch_add(1, Ordering::Relaxed);
    }
    let ttft = if is_brownout {
        p.brownout_ttft_ms
    } else {
        p.ttft_ms
    };
    if ttft > 0 {
        tokio::time::sleep(Duration::from_millis(ttft)).await;
    }

    if injects_event(state.seed, 2, n, p.error_rate, &p.error_mode) {
        ps.counters.errors.fetch_add(1, Ordering::Relaxed);
        return error_response(p.error_status, true);
    }

    let msg_id = state.next_id("msg-fake");
    let use_tool_call = p.emit_tool_calls && tool_name.is_some();

    if !stream {
        if p.tokens > 0 && p.inter_token_ms > 0 {
            tokio::time::sleep(Duration::from_millis(p.tokens * p.inter_token_ms)).await;
        }
        ps.counters.succeeded.fetch_add(1, Ordering::Relaxed);
        ps.counters
            .prompt_tokens
            .fetch_add(prompt_tokens, Ordering::Relaxed);
        ps.counters
            .completion_tokens
            .fetch_add(p.tokens, Ordering::Relaxed);

        let (content, stop_reason) = if let (true, Some(tname)) = (use_tool_call, tool_name) {
            (
                json!([{
                    "type": "tool_use",
                    "id": format!("toolu_{msg_id}"),
                    "name": tname,
                    "input": {"query": "benchmark", "limit": 5}
                }]),
                "tool_use",
            )
        } else {
            (
                json!([{"type": "text", "text": "tok ".repeat(p.tokens as usize)}]),
                "end_turn",
            )
        };

        return Json(json!({
            "id": msg_id,
            "type": "message",
            "role": "assistant",
            "model": model,
            "content": content,
            "stop_reason": stop_reason,
            "stop_sequence": null,
            "usage": {"input_tokens": prompt_tokens, "output_tokens": p.tokens},
        }))
        .into_response();
    }

    let mid_drop = injects_event(state.seed, 3, n, p.mid_stream_error_rate, &p.error_mode);
    let drop_at = p.mid_stream_error_tokens.min(p.tokens).max(1);
    if mid_drop {
        ps.counters
            .mid_stream_errors
            .fetch_add(1, Ordering::Relaxed);
    } else {
        ps.counters.succeeded.fetch_add(1, Ordering::Relaxed);
        ps.counters
            .prompt_tokens
            .fetch_add(prompt_tokens, Ordering::Relaxed);
        ps.counters
            .completion_tokens
            .fetch_add(p.tokens, Ordering::Relaxed);
    }

    let total = p.tokens;
    let inter = Duration::from_millis(p.inter_token_ms);
    let events = futures_util::stream::unfold(0u64, move |i| {
        let model = model.clone();
        let msg_id = msg_id.clone();
        async move {
            if mid_drop && i > drop_at + 1 {
                if i == drop_at + 2 {
                    return Some((
                        Err(std::io::Error::new(
                            std::io::ErrorKind::ConnectionReset,
                            "injected mid-stream reset",
                        )),
                        i + 1,
                    ));
                }
                return None;
            }
            let frame = if i == 0 {
                let ev = json!({
                    "type": "message_start",
                    "message": {
                        "id": msg_id,
                        "type": "message",
                        "role": "assistant",
                        "model": model,
                        "content": [],
                        "stop_reason": null,
                        "stop_sequence": null,
                        "usage": {"input_tokens": prompt_tokens, "output_tokens": 0}
                    }
                });
                Bytes::from(format!("event: message_start\ndata: {ev}\n\n"))
            } else if i == 1 {
                let ev = json!({
                    "type": "content_block_start",
                    "index": 0,
                    "content_block": {"type": "text", "text": ""}
                });
                Bytes::from(format!("event: content_block_start\ndata: {ev}\n\n"))
            } else if i <= total + 1 {
                if !inter.is_zero() {
                    tokio::time::sleep(inter).await;
                }
                let ev = json!({
                    "type": "content_block_delta",
                    "index": 0,
                    "delta": {"type": "text_delta", "text": "tok "}
                });
                Bytes::from(format!("event: content_block_delta\ndata: {ev}\n\n"))
            } else if i == total + 2 {
                let ev = json!({"type": "content_block_stop", "index": 0});
                Bytes::from(format!("event: content_block_stop\ndata: {ev}\n\n"))
            } else if i == total + 3 {
                let ev = json!({
                    "type": "message_delta",
                    "delta": {"stop_reason": "end_turn", "stop_sequence": null},
                    "usage": {"output_tokens": total}
                });
                Bytes::from(format!("event: message_delta\ndata: {ev}\n\n"))
            } else if i == total + 4 {
                let ev = json!({"type": "message_stop"});
                Bytes::from(format!("event: message_stop\ndata: {ev}\n\n"))
            } else {
                return None;
            };
            Some((Ok::<_, std::io::Error>(frame), i + 1))
        }
    });
    (
        [
            (header::CONTENT_TYPE, "text/event-stream"),
            (header::CACHE_CONTROL, "no-cache"),
        ],
        Body::from_stream(events),
    )
        .into_response()
}

async fn models(State(state): State<Arc<AppState>>) -> Json<Value> {
    let data: Vec<Value> = state
        .profiles
        .keys()
        .map(|id| json!({"id": id, "object": "model", "created": 1_700_000_000, "owned_by": "fake-llm"}))
        .collect();
    Json(json!({"object": "list", "data": data}))
}

/// Per-profile request, error, brownout, and ground-truth token counts since
/// start: lets a run prove how many requests reached upstream and reconcile
/// recorded gateway usage against actual upstream tokens served.
async fn stats(State(state): State<Arc<AppState>>) -> Json<Value> {
    let mut profiles = serde_json::Map::new();
    let mut total_prompt = 0u64;
    let mut total_completion = 0u64;
    let mut total_succeeded = 0u64;
    for (name, ps) in &state.profiles {
        let p_tok = ps.counters.prompt_tokens.load(Ordering::Relaxed);
        let c_tok = ps.counters.completion_tokens.load(Ordering::Relaxed);
        let succ = ps.counters.succeeded.load(Ordering::Relaxed);
        total_prompt += p_tok;
        total_completion += c_tok;
        total_succeeded += succ;
        profiles.insert(
            name.clone(),
            json!({
                "requests": ps.counters.requests.load(Ordering::Relaxed),
                "succeeded": succ,
                "errors": ps.counters.errors.load(Ordering::Relaxed),
                "mid_stream_errors": ps.counters.mid_stream_errors.load(Ordering::Relaxed),
                "brownouts": ps.counters.brownouts.load(Ordering::Relaxed),
                "prompt_tokens": p_tok,
                "completion_tokens": c_tok,
                "total_tokens": p_tok + c_tok,
                "bytes_received": ps.counters.bytes_received.load(Ordering::Relaxed),
            }),
        );
    }
    Json(json!({
        "profiles": profiles,
        "totals": {
            "succeeded": total_succeeded,
            "prompt_tokens": total_prompt,
            "completion_tokens": total_completion,
            "total_tokens": total_prompt + total_completion,
        },
        "unknown_model_requests": state.unknown.load(Ordering::Relaxed),
    }))
}

async fn health() -> &'static str {
    "ok"
}

async fn shutdown_signal() {
    let ctrl_c = async {
        let _ = tokio::signal::ctrl_c().await;
    };
    let term = async {
        if let Ok(mut s) = tokio::signal::unix::signal(tokio::signal::unix::SignalKind::terminate())
        {
            s.recv().await;
        }
    };
    tokio::select! { _ = ctrl_c => {}, _ = term => {} }
}

#[tokio::main]
async fn main() {
    let file = match load_profiles() {
        Ok(f) => f,
        Err(e) => {
            eprintln!("fake-llm: {e}");
            std::process::exit(2);
        }
    };
    let port: u16 = std::env::var("FAKE_PORT")
        .ok()
        .and_then(|p| p.parse().ok())
        .unwrap_or(9000);
    let seed: u64 = std::env::var("FAKE_SEED")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(0x06B0_2026_5EED_0001);
    for (name, p) in &file.profiles {
        eprintln!("fake-llm: profile {name}: {p:?}");
    }
    let state = Arc::new(AppState {
        profiles: file
            .profiles
            .into_iter()
            .map(|(name, profile)| {
                (
                    name,
                    ProfileState {
                        profile,
                        counters: Counters::default(),
                    },
                )
            })
            .collect(),
        default: file.default,
        seed,
        id_seq: AtomicU64::new(0),
        unknown: AtomicU64::new(0),
    });
    // Expose both `/v1/...` and bare `/...` paths because some gateways append
    // the endpoint onto a `/v1` base URL while others strip `/v1`.
    let app = Router::new()
        .route("/v1/chat/completions", post(chat_completions))
        .route("/chat/completions", post(chat_completions))
        .route("/v1/responses", post(responses_api))
        .route("/responses", post(responses_api))
        .route("/v1/messages", post(messages))
        .route("/messages", post(messages))
        .route("/v1/models", get(models))
        .route("/models", get(models))
        .route("/stats", get(stats))
        .route("/health", get(health))
        .with_state(state);
    let addr = SocketAddr::from(([0, 0, 0, 0], port));
    let listener = tokio::net::TcpListener::bind(addr).await.expect("bind");
    eprintln!("fake-llm: listening on {addr} (seed={seed:#x})");
    axum::serve(listener, app)
        .with_graceful_shutdown(shutdown_signal())
        .await
        .expect("serve");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn periodic_error_injection_is_exact_and_spread() {
        let fails: Vec<u64> = (0..20).filter(|&n| injects_periodic(n, 0.2)).collect();
        assert_eq!(fails, vec![4, 9, 14, 19]);
        assert_eq!((0..1000).filter(|&n| injects_periodic(n, 0.37)).count(), 370);
        assert!(!(0..100).any(|n| injects_periodic(n, 0.0)));
        assert!((0..100).all(|n| injects_periodic(n, 1.0)));
    }

    #[test]
    fn prng_error_injection_is_reproducible_and_non_periodic() {
        let seed = 0x06B0_2026_5EED_0001;
        let a: Vec<bool> = (0..10_000)
            .map(|n| injects_event(seed, 2, n, 0.2, "prng"))
            .collect();
        let b: Vec<bool> = (0..10_000)
            .map(|n| injects_event(seed, 2, n, 0.2, "prng"))
            .collect();
        assert_eq!(a, b);
        let count = a.iter().filter(|&&x| x).count();
        assert!((1850..=2150).contains(&count), "expected ~2000, got {count}");
        let mod5_hits = (0..100).filter(|&k| a[k * 5 + 4]).count();
        assert!(mod5_hits < 45, "PRNG must not lock-step with stride 5");
    }

    #[test]
    fn unique_response_ids_never_collide() {
        let f: ProfileFile = serde_json::from_str(BUILTIN_PROFILES).unwrap();
        let state = AppState {
            profiles: f
                .profiles
                .into_iter()
                .map(|(k, p)| (k, ProfileState { profile: p, counters: Counters::default() }))
                .collect(),
            default: f.default,
            seed: 1,
            id_seq: AtomicU64::new(0),
            unknown: AtomicU64::new(0),
        };
        let id1 = state.next_id("chatcmpl-fake");
        let id2 = state.next_id("chatcmpl-fake");
        let id3 = state.next_id("msg-fake");
        assert_eq!(id1, "chatcmpl-fake-1");
        assert_eq!(id2, "chatcmpl-fake-2");
        assert_eq!(id3, "msg-fake-3");
    }

    #[test]
    fn builtin_and_disk_profiles_parse() {
        let f: ProfileFile = serde_json::from_str(BUILTIN_PROFILES).unwrap();
        assert!(f.profiles.contains_key(&f.default));
        let disk = std::fs::read_to_string("profiles.json").unwrap();
        let df: ProfileFile = serde_json::from_str(&disk).unwrap();
        assert!(df.profiles.contains_key(&df.default));
        assert!(df.profiles.contains_key("fake-tools"));
        assert!(df.profiles.contains_key("fake-brownout"));
    }
}
