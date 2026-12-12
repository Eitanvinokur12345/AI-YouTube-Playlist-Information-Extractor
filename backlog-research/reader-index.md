# Frozen backlog reader index

Run `python backlog-research/reader-index.py` from a checkout of main to produce a TSV covering all 42,280 frozen IDs. Filter by stable ID, category, finding status or publisher readiness. Finding paths are relative to this directory. The fragment is a zero-based JSON array offset. Frozen locators refer to the revision documented in [the ledger](README.md). An exact archive peer is an identity link. Both IDs still need a finding or an explicit reconciliation. Review [source exceptions](exceptions.json) and [batch-specific exceptions](exceptions/) for evidence gaps.

## Throughput pilot, run 1 of 3

The recent baseline (batches 110–112) was 30 distinct analyses per run, 90 catalog records, zero spoken sources and seven publisher-ready IDs across three runs. This run adds 36 distinct analyses: 18 spoken transcripts and 18 extracted tool records. Zero new exact aliases and zero publisher-ready IDs were credited. The index exposes 670 previously established exact archive pairs. No newly adjudicated unreadable cases were added. Playlist intake is tracked separately. The latest checked snapshot for December 12 lists 2,233 distinct current video IDs, 89 inaccessible entries and 88 pages. It records up to four transient retries per page. See [playlist snapshot](subsequent/live-PLXbmhggI_-KI.json).

The 18 spoken-source findings use acquired text pinned to its main revision with a text digest. The catalog findings point to the exact frozen fields. Catalog analysis supplies zero video credit. No publisher code or packages were scanned or run in these batches. Total with findings after publication: 4,590 of 42,280. Open: 37,690.

- [Spoken transcript findings](batches/113-spoken-transcript-findings.json)
- [Catalog provenance findings](batches/114-catalog-provenance-findings.json)
