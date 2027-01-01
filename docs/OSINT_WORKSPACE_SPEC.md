# B33KO OSINT Workspace and Capability Specification

Status: product requirements
Branch: feat/unified-agent-gateway

## Mission
Give B33KO a serious open-source intelligence workspace for lawful public-source investigations. OSINT means collecting and analysing publicly accessible information or information the requester is authorized to assess. It does not mean bypassing access controls, tracking private people or building dossiers on ordinary individuals.

Support organizations, brands, domains, websites, public infrastructure, cybersecurity exposure, public-interest events and claim verification.

## Workspace
Navigation: Intelligence / OSINT.
Tabs: New Investigation; Cases; Entity and Domain Profiles; Source Explorer; Findings and Evidence; Reports; Watchlists and Alerts; Integrations and Data-source Health.

Each case records objective, scope, requester, subject type, allowed/excluded sources, collection timestamps, analyst/tool versions, findings, confidence, provenance, limitations, evidence URLs, publication dates, retrieval timestamps, and review/export history.

## Supported investigation types
- Organization and brand intelligence: official websites, public filings, registries, public leadership relevant to the organization, press releases, procurement/tenders, public news, market footprint and public contact channels.
- Domain and website intelligence: DNS, RDAP/WHOIS, certificate transparency, HTTP/TLS metadata, passive subdomain discovery for owned/authorized domains, URL reputation and public scan results.
- Public IP/infrastructure: ASN, network owner, coarse provider-reported geolocation, routing, reputation, public exposure indexes for authorized assets, CVE/advisory correlation.
- News/events/claims: multi-source search, primary-source-first verification, timelines, statement comparison, corroboration and contradiction analysis.
- Public social/web research: official organization accounts and public-interest statements, respecting platform terms, rate limits and access controls.

## Data-source adapters
Optional connectors with explicit health, quota, last-success and terms:
- Web search provider.
- DNS and RDAP.
- crt.sh / Certificate Transparency.
- URLhaus and urlscan.io; VirusTotal only with a user-supplied key and accepted terms/quota.
- AbuseIPDB and RIPEstat.
- Shodan and Censys only for authorized asset investigations and within their terms.
- NVD, CISA Known Exploited Vulnerabilities and vendor advisories.
- GDELT and reputable news search.
- Official company, procurement and gazette registries.
- Official government/intergovernmental sanctions lists for compliance research.

A catalogue entry is not a live connector. Each adapter requires implementation, credentials where required, health checks and integration tests.

## Tool interface
Expose through existing Hark ToolRegistry/MCP architecture with narrow schemas.

Read-only:
- osint.web_search(query, domains, date_range)
- osint.fetch_public_page(url)
- osint.extract_page_metadata(url)
- osint.dns_lookup(domain, record_types)
- osint.rdap_lookup(domain_or_ip)
- osint.ct_search(domain)
- osint.url_reputation(url)
- osint.ip_reputation(ip)
- osint.asn_lookup(ip_or_asn)
- osint.cve_search(product_or_cve)
- osint.news_search(query, date_range, domains)
- osint.timeline_build(case_id)
- osint.compare_claims(claim_ids)
- osint.entity_resolve(public_organization_name, jurisdiction)
- osint.report_export(case_id, format)

Scoped/approval-required:
- osint.authorized_asset_inventory(domain_or_cidr, proof_of_control_reference)
- osint.passive_subdomain_discovery(domain, proof_of_control_reference)
- osint.active_surface_check(asset, scope_id, rate_limit_profile)
- osint.create_watch(case_id, sources, cadence)
- osint.send_report(recipients, report_id)

Never add tools for private-person doxxing, tracking a person's location, facial recognition/identification, credential theft, password guessing, account takeover, access-control bypass, unauthorized exploitation/scanning, private contact/family data aggregation, sensitive-trait inference or covert surveillance.

## Evidence standards
Every finding has an ID, concise claim, classification (fact/allegation/inference/hypothesis/unknown), confidence with rationale, sources, source tier, publication date, collection timestamp, URL and relevant locator, contradictions, gaps and analyst notes separated from source text. Critical claims require independent corroboration. Never fabricate citations, dates, results or confidence. Distinguish domain registration country from server location and IP geolocation estimates from a person's location.

## Workflow
1. Intake objective, subject, authority and scope.
2. Safety gate; reject prohibited personal targeting and require scope for active security checks.
3. Plan questions, source types, output and limits.
4. Collect read-only public sources first.
5. Normalize, deduplicate, timestamp and preserve provenance.
6. Analyse organization/asset relationships, timelines and claims.
7. Corroborate with primary sources and contradictory evidence.
8. Review confidence and privacy; obtain approval for active checks and distribution.
9. Report methodology, findings, evidence, confidence, gaps and recommendations.
10. Retain/delete case material under policy.

## Reports
Executive intelligence brief; company/brand profile; domain/website exposure; authorized external attack-surface report; event timeline; claim verification; competitor/market landscape; source register/evidence appendix. Include scope, collection date, limitations and confidence. Never present OSINT as proof of wrongdoing.

## Permissions and audit
Viewer reads approved cases. Analyst creates cases and uses read-only sources. Senior analyst approves scope and scheduled collection. Security operator requests authorized active checks. Admin manages connectors, secrets, access and retention.

Record actor, case, purpose, tool, target, redacted arguments, source URLs, timestamps, result and approval. Keep API keys server-side. Public read-only collection is quota-limited. Active checks, scheduled watchlists, external sharing and high-volume collection require explicit approval. No active collection without verified scope.

## UI
Premium case workspace with case list, evidence canvas and findings panel; organization/domain/asset entity graph only; source-linked timeline; evidence cards with source tier, timestamp, confidence and contradiction marker; filters, deduplication, saved queries and export. Show connector states accurately: live, configured but untested, quota exhausted, unavailable. No fake progress, invented risk scores or fabricated live statuses.

## Delivery sequence
1. Case schema, permissions and audit log.
2. Safe read-only web, DNS, RDAP and CT adapters with tests.
3. URL/IP reputation and CVE/advisory connectors.
4. Case UI, evidence store, timeline and reports.
5. News/event, public registry and organization research.
6. Authorized asset scope and passive attack-surface checks.
7. Approval-gated watchlists and active checks after security review.

Acceptance: no private-person profiling tools; every finding traces to a source or is labelled inference; connector health/quotas visible and tested; active checks require verified scope and approval; cases persist across restart; reports include provenance/confidence/limitations; existing features pass regression tests.

## References
- https://nvd.nist.gov/
- https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- https://urlhaus.abuse.ch/
- https://urlscan.io/
- https://www.virustotal.com/
- https://www.abuseipdb.com/
- https://stat.ripe.net/
- https://crt.sh/
- https://www.gdeltproject.org/
- https://github.com/Vexillon-ai/MIRA
- https://github.com/NousResearch/hermes-agent
- https://github.com/openclaw/openclaw
- https://github.com/OpenHands/OpenHands
