# Capability Ontology

The deterministic catalog contains 20 curated concepts and 36 exact aliases across software, cloud, cybersecurity, data, AI, compliance, project management, design, training, and professional services.

Each concept supports a canonical name, category, description, parent, related technologies, NAICS, and PSC. Profile links preserve the original user language, fact status, verification state, source, and evidence.

Resolution is conservative: normalized exact canonical names and curated aliases resolve; fuzzy semantic guesses do not. For example, `AWS` resolves to `Amazon Web Services`, while an unsupported phrase such as `generic cloud magic` remains unresolved. This avoids manufacturing capability claims.

The ontology is used by requirement extraction, profile matching, gap analysis, collaborator contribution, and team completeness evaluation. Extend `fixtures/capability_ontology.json`, add an explicit alias only when equivalence is defensible, and add regression tests for both intended matches and prohibited overclaiming.
