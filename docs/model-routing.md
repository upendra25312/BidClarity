# Development model routing and billing boundary

The delivery plan's section 16 is the task matrix: Luna High for focused repetitive work, Sol Medium for routine implementation, and Astra Medium for bounded complex architecture/security review, where actually available. This session continues on the current capable model, identified by the environment as GPT-6. The client model picker and effort setting were not exposed; no model switch occurred. No parallel agents or paid runtime provider calls were used. Token, credit and billing telemetry were not exposed.

Backend model inference is a separate integration requiring explicit provider, data processing policy, region and budget approval. The fixture application has no live inference configuration. A development subscription does not grant backend API spend. If a concrete quality or capability blocker arises, record it at a phase boundary before proposing a model change; do not change billing mode automatically.

The plan cites official [model documentation](https://learn.chatgpt.com/docs/models) and [credit pricing](https://learn.chatgpt.com/docs/pricing), checked there on 2026-12-19. Those rates were not reverified in this implementation and are not used to estimate runtime cost.
