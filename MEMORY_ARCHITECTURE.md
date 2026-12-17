# Shared memory across machines and projects

## Recommendation: start with a governed shared knowledge repository

Use a dedicated private Git repository (for example, `project-memory`) as the human-readable source of truth. Store concise Markdown or YAML records, not raw chat transcripts. Each record should include an ID, scope, owner, creation/update dates, source links, confidence, sensitivity, and review status. Projects read it through a small service or MCP server with read-only access by default; writes go through pull requests or an append-only proposal queue.

This fits multiple machines and projects because it is model-agnostic, versioned, reviewable, and recoverable. It allows a project to use Isengard's model without granting that model authority to silently rewrite shared truth.

## Retrieval and write policy

1. Each client identifies itself with `project_id`, a logical machine alias, user, and requested scope.
2. Retrieval applies exact metadata filters before full-text search. Add embeddings/vector search only when the corpus exceeds reliable lexical retrieval.
3. Responses include record IDs and source links. Treat retrieved material as evidence, not unquestioned fact.
4. An agent writes a proposal with evidence and a TTL. A human or deterministic validator promotes it to durable memory. Conflicting facts remain versioned claims.
5. Keep secrets, credentials, private file content, and hardware identifiers out of the shared store. Enforce access rules in the service, not only prompts.

## Alternatives

| Need | Suitable approach | Trade-off |
| --- | --- | --- |
| Curated shared project knowledge | Private Git repo + schema + MCP/read API | Lowest operational complexity; requires curation |
| Semantic recall over many documents | Self-hosted vector store plus metadata filters | Embeddings, ingestion, evaluation, and access control required |
| Selectively shared, agent-specific persistent state | Letta shared memory blocks/repositories | Another agent platform and memory model |
| Time-varying entities and relationships | Zep/Graphiti temporal knowledge graph | Highest ingestion and maintenance complexity |
| Drop-in long-term memory API | Self-hosted Mem0 | Still requires provenance and admission governance |

## Why not share raw chat history?

Raw history mixes tentative reasoning, stale facts, secrets, and task-local detail. Sharing it broadly produces noisy retrieval and lets one project's errors propagate. Persist reviewed conclusions with evidence; keep raw traces inside the originating project under its own retention and access rules.

## Sources

- [Letta shared memory blocks](https://docs.letta.com/tutorials/attaching-detaching-blocks/)
- [Mem0 open-source overview](https://github.com/mem0ai/mem0/blob/main/docs/open-source/overview.mdx)
- [Zep temporal graph documentation](https://help.getzep.com/v2/understanding-the-graph)
