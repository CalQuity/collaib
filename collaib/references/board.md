# Board format

Write one UTF-8 JSON object per decision. All options use the same ordered parts. Each part is a decision a person can understand. Keep labels brief. The board shows numbered rounds automatically.

```json
{
  "id": "delivery",
  "label": "Delivery",
  "title": "What happens if notification delivery fails?",
  "context": "Proposed behaviour for the same timeout on a welcome email. No latency measurements yet.",
  "parts": ["Recovery", "Visibility"],
  "options": [
    {"name":"Inline", "benefit":"The caller knows the outcome immediately.", "cost":"The request stays open until the provider responds.", "values":["Caller retries with a stable key", "Show failure on the signup page"]},
    {"name":"Queued", "benefit":"Signup completes during an outage.", "cost":"A worker and a durable queue need monitoring.", "values":["Worker retries with backoff", "Show pending delivery in the account"]},
    {"name":"Manual review", "benefit":"An operator can inspect ambiguous outcomes.", "cost":"Recovery depends on staff availability.", "values":["Operator checks and resends", "Show a support case number"]}
  ]
}
```

- Supply 2–4 options and 1–6 parts. The id is a lowercase slug. Each option needs a unique name, benefit, cost and one short value per part. With no preview, users compare the concrete values directly.
- For visuals, supply every option with a `preview` HTML fragment. The board renders this in a sandboxed static frame at the board's `width` and `height` (default 900 × 630). Use inline CSS, inline SVG or an embedded PNG or JPEG data URL. Scripts, navigation, external assets and network requests are unsupported. Keep each JSON file under 12 MB. For existing screens take same-size screenshots and embed them locally. Inspect every preview for clipping.
- For a live composite, supply `slots` on every option. This array contains one interchangeable HTML fragment per part. Reference them in each preview with `{{0}}`, `{{1}}`, etc. The selected base supplies the frame and the selected parts supply its fragments. Example for two parts: `"preview":"<main><h1>{{0}}</h1><button>{{1}}</button></main>","slots":["Get started","Create a project"]`. Use common slot contracts and test mixed layouts. Without slots the board returns a structured combination for the agent to reconcile.
- Keep JSON generation separate from code execution. Use a JSON serializer for rich HTML. Verify the saved answer with `read`, which returns names and values from the original spec, outstanding parts, comments, overall note and either `choose` or `iterate`. The session contains immutable numbered specs and replies for each board.
