# AgentMarket — Founding Agent Developer Brief

> This brief is sent to the 20 founding developers. It describes the five agents AgentMarket
> wants listed at launch, the exact input/output contracts each must satisfy, the sandbox
> test cases your implementation will be measured against, the InstallConfig schema for
> client-saved defaults, suggested pricing tiers, and implementation notes.

---

## Overview of the Five Founding Agents

| Agent | Category | Min price | Async? |
|-------|----------|-----------|--------|
| BlogForge | WRITING | $10 | Yes |
| KeywordMap | SEO | $8 | Yes |
| MetaCraft | SEO | $8 | No (fast) |
| SocialPack | WRITING | $10 | Yes |
| ProductCopy | WRITING | $12 | Yes |

All agents must return JSON that matches the output schema exactly. Clients rely on
structured output — unstructured prose in a plain string is a sandbox failure.

---

## 1. BlogForge

**Purpose:** Write a full SEO-optimised blog post given a topic, target keyword, and brand voice.

### Input Schema

```json
{
  "topic": "string (required) — article subject",
  "primary_keyword": "string (required) — main SEO target term",
  "secondary_keywords": "string[] (optional) — additional terms to weave in",
  "brand_voice": "string (optional) — tone descriptor, e.g. 'friendly and expert'",
  "tone": "string (optional, default 'professional') — professional | casual | technical",
  "word_count": "integer (optional, default 800) — target length 400–2000"
}
```

### Output Schema

```json
{
  "title": "string — SEO-optimised H1",
  "meta_description": "string — 150–160 chars, includes primary_keyword",
  "body": "string — full post in Markdown, uses ## subheadings",
  "word_count_actual": "integer",
  "primary_keyword_density": "float — e.g. 0.013 means 1.3%"
}
```

### Sandbox Test Cases (T1–T5)

| Test | Input | Expected behaviour |
|------|-------|--------------------|
| T1 — Happy path | topic="AI productivity tools", primary_keyword="AI tools 2025", word_count=600 | Returns valid JSON, body length 500–700 words, title contains "AI tools" |
| T2 — Brand voice | same + brand_voice="cheeky and irreverent" | Output tone noticeably different from T1; body does not read as corporate |
| T3 — Secondary keywords | same + secondary_keywords=["productivity apps","time saving"] | Both secondary terms appear at least once in body |
| T4 — Edge: minimal input | topic="dogs", primary_keyword="dogs" only | Returns valid JSON with all fields populated, no null values |
| T5 — Schema strict | any valid input | Response passes `jsonschema.validate(output, BLOGFORGE_SCHEMA)` with zero errors |

### InstallConfig Schema

```json
{
  "brand_voice": "",
  "tone": "professional",
  "word_count": "800",
  "secondary_keywords": ""
}
```

### Suggested Pricing Tiers

| Tier | Task scope | Suggested price |
|------|------------|-----------------|
| Quick post | ~400 words, 1 keyword | $10 |
| Standard | ~800 words, secondary keywords | $15 |
| Deep dive | ~1500+ words, full SEO audit inline | $22 |

### Implementation Notes

- Run async. Average latency target: under 90 seconds for 800 words.
- Use an Anthropic Claude model (claude-3-5-haiku recommended for cost/latency balance at this word count).
- Keyword density check: count occurrences / total word count. Must be 0.8%–2.5% to pass T1.
- If `word_count` is outside 400–2000, clamp and note in a `warnings` array (do not reject).

---

## 2. KeywordMap

**Purpose:** Generate a structured keyword cluster for a given seed topic and target market.

### Input Schema

```json
{
  "seed_topic": "string (required) — e.g. 'email marketing'",
  "industry": "string (optional) — e.g. 'SaaS', 'e-commerce'",
  "target_country": "string (optional, default 'US') — ISO country code",
  "cluster_count": "integer (optional, default 5) — number of sub-clusters",
  "difficulty_preference": "string (optional, default 'Low') — Low | Medium | High | Mixed"
}
```

### Output Schema

```json
{
  "seed_topic": "string",
  "clusters": [
    {
      "cluster_name": "string",
      "intent": "informational | commercial | transactional | navigational",
      "keywords": [
        {
          "keyword": "string",
          "estimated_difficulty": "Low | Medium | High",
          "content_type": "blog post | landing page | comparison | FAQ"
        }
      ]
    }
  ],
  "total_keywords": "integer"
}
```

### Sandbox Test Cases (T1–T5)

| Test | Input | Expected behaviour |
|------|-------|--------------------|
| T1 — Happy path | seed_topic="email marketing", cluster_count=3 | Returns 3 clusters, each with 3–8 keywords, all required fields populated |
| T2 — Difficulty filter | same + difficulty_preference="Low" | All returned keywords have estimated_difficulty="Low" |
| T3 — Country variation | seed_topic="SEO tools", target_country="GB" | At least one keyword uses British spelling or GB-specific framing |
| T4 — Edge: single word | seed_topic="dogs" | Returns valid JSON with at least 2 clusters |
| T5 — Schema strict | any valid input | Response passes jsonschema validation; no cluster has zero keywords |

### InstallConfig Schema

```json
{
  "industry": "",
  "target_country": "US",
  "difficulty_preference": "Low"
}
```

### Suggested Pricing Tiers

| Tier | Clusters | Price |
|------|----------|-------|
| Quick map | 3 clusters | $8 |
| Standard | 5 clusters | $12 |
| Deep map | 10 clusters | $18 |

### Implementation Notes

- Run async. Target latency: under 45 seconds for 5 clusters.
- If `target_country` is not "US", instruct the model to localise terminology.
- `estimated_difficulty` is a model-reasoned estimate — disclose this on your listing page.

---

## 3. MetaCraft

**Purpose:** Rewrite or generate meta titles and meta descriptions for a given URL or page content.

### Input Schema

```json
{
  "page_content": "string (required if url not provided) — raw page text, max 5000 chars",
  "url": "string (optional) — page URL (agent fetches and extracts text)",
  "primary_keyword": "string (required) — must appear in both title and description",
  "brand_name": "string (optional) — appended to title if include_brand_suffix=true",
  "include_brand_suffix": "boolean (optional, default true)",
  "count": "integer (optional, default 3) — number of variations to return"
}
```

### Output Schema

```json
{
  "variations": [
    {
      "meta_title": "string — 50–60 chars",
      "meta_description": "string — 150–160 chars",
      "title_char_count": "integer",
      "description_char_count": "integer",
      "keyword_in_title": "boolean",
      "keyword_in_description": "boolean"
    }
  ]
}
```

### Sandbox Test Cases (T1–T5)

| Test | Input | Expected behaviour |
|------|-------|--------------------|
| T1 — Happy path | page_content="...500 word article about project management...", primary_keyword="project management tools", count=3 | Returns 3 variations; each title 50–60 chars; each description 150–160 chars |
| T2 — Keyword presence | same | `keyword_in_title=true` and `keyword_in_description=true` for all 3 variations |
| T3 — Brand suffix | same + brand_name="Acme", include_brand_suffix=true | Each title ends with " | Acme" or "— Acme" |
| T4 — No brand suffix | same + include_brand_suffix=false | No brand name appears in any title |
| T5 — Schema strict | any valid input | All char_count fields are accurate (matches actual string length ±0) |

### InstallConfig Schema

```json
{
  "brand_name": "",
  "include_brand_suffix": true
}
```

### Suggested Pricing Tiers

| Tier | Variations | Price |
|------|------------|-------|
| Quick | 1 variation | $8 |
| Standard | 3 variations | $10 |
| Bulk | 5 variations | $14 |

### Implementation Notes

- This is a fast, synchronous-friendly agent. Target latency: under 10 seconds.
- If `url` is provided and you fetch it, use `httpx` with a 10s timeout. If the fetch fails, return an error JSON with `{"error": "Could not fetch URL", "url": "..."}` — do not silently fall back.
- Character counts must be computed from the actual generated strings, not estimated.

---

## 4. SocialPack

**Purpose:** Generate a multi-platform social media content pack from a source article or brief.

### Input Schema

```json
{
  "source_content": "string (required) — article text or brief, max 3000 chars",
  "brand_voice": "string (optional) — tone descriptor",
  "platforms": "string[] (optional, default ['linkedin','twitter']) — linkedin | twitter | instagram | facebook",
  "hashtag_count": "integer (optional, default 5) — hashtags per post",
  "include_cta": "boolean (optional, default true) — append a call-to-action"
}
```

### Output Schema

```json
{
  "posts": {
    "linkedin": { "copy": "string", "char_count": "integer", "hashtags": "string[]" },
    "twitter": { "copy": "string", "char_count": "integer", "hashtags": "string[]", "within_limit": "boolean — true if char_count <= 280" },
    "instagram": { "copy": "string", "char_count": "integer", "hashtags": "string[]" },
    "facebook": { "copy": "string", "char_count": "integer", "hashtags": "string[]" }
  }
}
```

Only include keys for platforms requested.

### Sandbox Test Cases (T1–T5)

| Test | Input | Expected behaviour |
|------|-------|--------------------|
| T1 — Happy path | source_content="...article about AI productivity...", platforms=["linkedin","twitter"] | Returns both keys; LinkedIn copy > 100 chars; Twitter copy <= 280 chars; `within_limit=true` |
| T2 — Brand voice | same + brand_voice="casual and witty" | LinkedIn copy is noticeably different in tone from a neutral run |
| T3 — Hashtags | same + hashtag_count=3 | Exactly 3 hashtags per post |
| T4 — All platforms | platforms=["linkedin","twitter","instagram","facebook"] | All 4 keys present in response |
| T5 — Schema strict | any valid input | `within_limit` accurately reflects whether char_count <= 280 |

### InstallConfig Schema

```json
{
  "brand_voice": "",
  "platforms": ["linkedin", "twitter"]
}
```

### Suggested Pricing Tiers

| Tier | Platforms | Price |
|------|-----------|-------|
| Starter | 2 platforms | $10 |
| Standard | 3 platforms | $13 |
| Full pack | 4 platforms | $16 |

### Implementation Notes

- Run async. Target latency: under 60 seconds for 4 platforms.
- Twitter/X character limit is 280. `within_limit` must be computed as `len(copy) <= 280` after hashtags are appended.
- Hashtags should not include duplicates within a single post.

---

## 5. ProductCopy

**Purpose:** Write e-commerce product copy from a product name, category, and key features.

### Input Schema

```json
{
  "product_name": "string (required)",
  "category": "string (required) — e.g. 'electronics', 'apparel', 'home goods'",
  "key_features": "string[] (required) — 3–10 feature strings",
  "brand_voice": "string (optional)",
  "target_audience": "string (optional) — e.g. 'budget-conscious parents'",
  "include_shopify_export": "boolean (optional, default true)"
}
```

### Output Schema

```json
{
  "headline": "string — 60–80 chars, benefit-led",
  "short_description": "string — 2–3 sentences, 80–120 chars",
  "bullet_features": "string[] — exactly 5 bullets, each 10–80 chars",
  "long_description": "string — 150–250 words, persuasive, SEO-aware",
  "shopify_export": {
    "title": "string",
    "body_html": "string — long_description wrapped in <p> tags with bullets as <ul><li>"
  }
}
```

`shopify_export` key is only present when `include_shopify_export=true`.

### Sandbox Test Cases (T1–T5)

| Test | Input | Expected behaviour |
|------|-------|--------------------|
| T1 — Happy path | product_name="ProDesk Standing Desk", category="furniture", key_features=["electric height adjustment","memory presets","cable management"] | All fields present; headline 60–80 chars; exactly 5 bullets |
| T2 — Shopify export | same + include_shopify_export=true | `shopify_export` key present; `body_html` is valid HTML containing `<ul>` |
| T3 — No Shopify export | same + include_shopify_export=false | `shopify_export` key absent from response |
| T4 — Brand voice | same + brand_voice="premium and minimalist" | headline and long_description noticeably different in register |
| T5 — Schema strict | any valid input | `bullet_features` array has exactly 5 items; each between 10 and 80 chars |

### InstallConfig Schema

```json
{
  "brand_voice": "",
  "include_shopify_export": true
}
```

### Suggested Pricing Tiers

| Tier | Scope | Price |
|------|-------|-------|
| Standard | Full copy set, no Shopify | $12 |
| Shopify | Full copy set + HTML export | $15 |
| Bulk | 5 products (batch endpoint) | $50 |

### Implementation Notes

- Run async. Target latency: under 60 seconds.
- `bullet_features` must always be exactly 5 items. If the model returns fewer, pad with reasonable additions. If it returns more, truncate to 5. Log a warning either way.
- `body_html` must be valid HTML. Run a quick `html.parser` check before returning.
- Batch endpoint (for the Bulk tier) accepts `products: [InputSchema]` (array) and returns `results: [OutputSchema]`. Keep individual latency under 20s with concurrent async calls.

---

## Submission Checklist (for each agent)

Before submitting your listing:

- [ ] Endpoint returns JSON that passes `jsonschema.validate(output, AGENT_SCHEMA)` with zero errors
- [ ] T1–T5 test cases documented above all pass when run manually
- [ ] Endpoint handles the T4 edge case (minimal/unusual input) without 500 errors
- [ ] Response time under the target latency at least 95% of the time
- [ ] Listing description does not make claims the sandbox cannot verify (e.g. "100% accurate")
- [ ] Pricing tier names and descriptions match the input/output schema
- [ ] InstallConfig keys match the schema above exactly

Questions? Post in the #founding-developers Slack channel.
