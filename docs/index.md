# AgnosAI Documentation

## Getting Started

- [Getting Started Guide](guides/getting-started.md)
- [Contributing](../CONTRIBUTING.md)

## Architecture

- [Architecture Overview](architecture/overview.md) -- system context, crate graph, data flows

## Guides

- [Adding LLM Providers](guides/adding-providers.md)
- [Adding Native Tools](guides/adding-tools.md)
- [Testing](guides/testing.md) -- running the tests and the release gate, and writing a test that fails only for a bug
- [Crew Execution Patterns](guides/crew-patterns.md) -- sequential, parallel, DAG, and hierarchical modes
- [API Reference](guides/api-reference.md) -- REST endpoints, request/response shapes

## Architecture Decision Records

- [ADR-001: Separate Repository](adr/001-separate-repo.md)
- [ADR-002: Ecosystem Tools](adr/002-ecosystem-tools.md)
- [ADR-003: Native HTTP for LLM](adr/003-llm-native-http.md)
- [ADR-004: Concurrency Model](adr/004-concurrency-model.md)
- [ADR-005: ai-hwaccel Integration](adr/005-ai-hwaccel-integration.md)

## Development

- [Roadmap](development/roadmap.md)
- [Performance & Benchmarks](development/performance.md)
- [AgnosAI vs CrewAI Comparison](development/comparison-crewai.md)
- [Threat Model](development/threat-model.md)
- [Known-unreachable Code](development/known-unreachable.md)
- [Changelog](../CHANGELOG.md)

## Audits

- [M7 audit, 2026-08-04](audit/m7-audit-2026-08-04.md)
- [M12 benchmark audit, 2026-08-10](audit/m12-bench-audit-2026-08-10.md)
