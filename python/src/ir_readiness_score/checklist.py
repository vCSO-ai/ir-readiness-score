"""
NIST SP 800-61 Rev. 2 Incident Response checklist items and lookup tables.

28 checklist items across 6 phases, MTTC benchmarks, and remediation estimates.
"""

# ---------------------------------------------------------------------------
# Checklist: 28 items across 6 NIST SP 800-61 phases
# Each item scored 0-3:
#   0 = none        - not implemented
#   1 = partial     - started but incomplete
#   2 = implemented - in place but not regularly tested
#   3 = tested      - in place and validated through exercises
# ---------------------------------------------------------------------------

PHASES = [
    "preparation",
    "detection_and_analysis",
    "containment",
    "eradication",
    "recovery",
    "lessons_learned",
]

PHASE_LABELS = {
    "preparation": "Preparation",
    "detection_and_analysis": "Detection & Analysis",
    "containment": "Containment",
    "eradication": "Eradication",
    "recovery": "Recovery",
    "lessons_learned": "Lessons Learned",
}

SCORE_LABELS = {
    0: "None",
    1: "Partial",
    2: "Implemented",
    3: "Tested",
}

CHECKLIST = [
    # --- Preparation (5 items) ---
    {
        "id": "prep-01",
        "phase": "preparation",
        "title": "Incident Response Policy",
        "description": "Formal IR policy approved by management, defining authority, scope, and objectives.",
        "scoring": {
            0: "No IR policy exists",
            1: "Draft policy exists but is not approved or distributed",
            2: "Approved policy distributed to all stakeholders",
            3: "Policy reviewed and updated within the last 12 months; validated via tabletop exercise",
        },
    },
    {
        "id": "prep-02",
        "phase": "preparation",
        "title": "Incident Response Team",
        "description": "Designated IR team with defined roles, responsibilities, and 24/7 contact information.",
        "scoring": {
            0: "No designated IR team",
            1: "Informal team with unclear roles",
            2: "Formal team with documented roles and contact list",
            3: "Team regularly conducts exercises; on-call rotation tested and functional",
        },
    },
    {
        "id": "prep-03",
        "phase": "preparation",
        "title": "Communication Plan",
        "description": "Pre-defined communication channels and escalation paths for incident notification.",
        "scoring": {
            0: "No communication plan",
            1: "Ad-hoc escalation; no documented channels",
            2: "Documented escalation matrix with internal and external contacts",
            3: "Communication plan tested in exercises; includes legal, PR, and regulatory contacts",
        },
    },
    {
        "id": "prep-04",
        "phase": "preparation",
        "title": "Incident Response Toolkit",
        "description": "Pre-built jump bag or toolkit with forensic tools, documentation templates, and access credentials.",
        "scoring": {
            0: "No IR toolkit prepared",
            1: "Some tools available but not organized or documented",
            2: "Complete toolkit with documented procedures and access credentials",
            3: "Toolkit regularly updated, tested, and includes offline copies of critical tools",
        },
    },
    {
        "id": "prep-05",
        "phase": "preparation",
        "title": "Training and Awareness",
        "description": "Regular IR training for the team and security awareness for the broader organization.",
        "scoring": {
            0: "No IR training program",
            1: "Occasional informal training",
            2: "Scheduled annual training for IR team members",
            3: "Regular tabletop exercises, red team engagements, and organization-wide awareness",
        },
    },
    # --- Detection & Analysis (5 items) ---
    {
        "id": "detect-01",
        "phase": "detection_and_analysis",
        "title": "Monitoring and Logging",
        "description": "Centralized log collection and real-time monitoring across critical systems.",
        "scoring": {
            0: "No centralized logging or monitoring",
            1: "Logging on some systems; no centralized collection",
            2: "Centralized SIEM with logs from critical systems; basic alert rules",
            3: "Comprehensive SIEM coverage with tuned alerts, threat intelligence feeds, and 24/7 monitoring",
        },
    },
    {
        "id": "detect-02",
        "phase": "detection_and_analysis",
        "title": "Threat Intelligence Integration",
        "description": "Active consumption and operationalization of threat intelligence feeds.",
        "scoring": {
            0: "No threat intelligence program",
            1: "Manual review of public threat reports",
            2: "Subscribed to threat feeds integrated into detection tools",
            3: "Threat intelligence automated into detection rules; regular threat landscape briefings",
        },
    },
    {
        "id": "detect-03",
        "phase": "detection_and_analysis",
        "title": "Incident Classification",
        "description": "Defined severity levels and classification criteria for prioritizing incidents.",
        "scoring": {
            0: "No classification scheme",
            1: "Informal severity assessment",
            2: "Documented severity matrix with response time SLAs per level",
            3: "Classification scheme tested and refined based on historical incident data",
        },
    },
    {
        "id": "detect-04",
        "phase": "detection_and_analysis",
        "title": "Analysis Procedures",
        "description": "Documented procedures for initial triage, evidence collection, and root cause analysis.",
        "scoring": {
            0: "No documented analysis procedures",
            1: "Informal triage process",
            2: "Written playbooks for common incident types with evidence handling guidelines",
            3: "Playbooks regularly tested; includes forensic chain-of-custody procedures",
        },
    },
    {
        "id": "detect-05",
        "phase": "detection_and_analysis",
        "title": "Indicator Management",
        "description": "Systematic tracking and sharing of indicators of compromise (IOCs).",
        "scoring": {
            0: "No IOC tracking",
            1: "Ad-hoc IOC documentation",
            2: "Structured IOC database with sharing via STIX/TAXII or similar",
            3: "Automated IOC ingestion, correlation, and bi-directional sharing with ISACs",
        },
    },
    # --- Containment (5 items) ---
    {
        "id": "contain-01",
        "phase": "containment",
        "title": "Containment Strategy",
        "description": "Pre-defined containment strategies for different incident types (malware, insider, DDoS, etc.).",
        "scoring": {
            0: "No pre-defined containment strategies",
            1: "General containment concept but no incident-type-specific plans",
            2: "Documented containment playbooks for top incident types",
            3: "Containment strategies tested via tabletop and live exercises; decision trees documented",
        },
    },
    {
        "id": "contain-02",
        "phase": "containment",
        "title": "Network Segmentation",
        "description": "Ability to rapidly isolate affected network segments to prevent lateral movement.",
        "scoring": {
            0: "Flat network with no segmentation capability",
            1: "Basic VLANs but no rapid isolation procedures",
            2: "Segmented network with documented isolation procedures",
            3: "Micro-segmentation with automated quarantine capabilities tested regularly",
        },
    },
    {
        "id": "contain-03",
        "phase": "containment",
        "title": "Evidence Preservation",
        "description": "Procedures for preserving forensic evidence during containment without destroying artifacts.",
        "scoring": {
            0: "No evidence preservation procedures",
            1: "Awareness of evidence needs but no formal process",
            2: "Documented evidence collection and preservation procedures",
            3: "Forensic imaging procedures tested; chain-of-custody validated with legal",
        },
    },
    {
        "id": "contain-04",
        "phase": "containment",
        "title": "Short-term vs Long-term Containment",
        "description": "Distinct approaches for immediate containment and sustained containment while preparing eradication.",
        "scoring": {
            0: "No distinction between containment phases",
            1: "Informal understanding of containment phases",
            2: "Documented short-term and long-term containment procedures",
            3: "Both containment phases exercised; includes business continuity considerations",
        },
    },
    {
        "id": "contain-05",
        "phase": "containment",
        "title": "Containment Decision Authority",
        "description": "Clear authority matrix for who can authorize containment actions (e.g., taking systems offline).",
        "scoring": {
            0: "No defined decision authority",
            1: "Informal understanding of who decides",
            2: "Documented authority matrix with escalation thresholds",
            3: "Authority matrix tested in exercises; includes after-hours and holiday coverage",
        },
    },
    # --- Eradication (5 items) ---
    {
        "id": "erad-01",
        "phase": "eradication",
        "title": "Root Cause Identification",
        "description": "Capability to identify and document the root cause of incidents before remediation.",
        "scoring": {
            0: "No root cause analysis capability",
            1: "Basic root cause analysis on major incidents only",
            2: "Structured RCA process for all significant incidents",
            3: "RCA integrated with threat intelligence; findings feed back into detection improvements",
        },
    },
    {
        "id": "erad-02",
        "phase": "eradication",
        "title": "Malware Removal and System Hardening",
        "description": "Procedures for removing threats and hardening systems to prevent re-infection.",
        "scoring": {
            0: "No documented removal procedures",
            1: "Ad-hoc removal using available tools",
            2: "Documented removal playbooks with post-removal hardening checklist",
            3: "Automated remediation where possible; hardening validated against benchmarks (CIS, etc.)",
        },
    },
    {
        "id": "erad-03",
        "phase": "eradication",
        "title": "Vulnerability Remediation",
        "description": "Process to patch or mitigate the vulnerabilities exploited during the incident.",
        "scoring": {
            0: "No vulnerability remediation process",
            1: "Reactive patching after incidents",
            2: "Structured vulnerability management program with SLAs",
            3: "Vulnerability remediation integrated with IR; exploited vulns get emergency SLA",
        },
    },
    {
        "id": "erad-04",
        "phase": "eradication",
        "title": "Credential Reset and Access Review",
        "description": "Procedures for resetting compromised credentials and reviewing access permissions.",
        "scoring": {
            0: "No credential reset procedures",
            1: "Password resets on known compromised accounts only",
            2: "Comprehensive credential reset plan with scope-based access review",
            3: "Automated credential rotation capabilities; privileged access reviewed post-incident",
        },
    },
    {
        "id": "erad-05",
        "phase": "eradication",
        "title": "Eradication Verification",
        "description": "Validation that threats have been fully removed before moving to recovery.",
        "scoring": {
            0: "No eradication verification process",
            1: "Basic antivirus scan after removal",
            2: "Multi-tool verification with documented sign-off process",
            3: "Independent verification by separate team; includes persistence mechanism checks",
        },
    },
    # --- Recovery (4 items) ---
    {
        "id": "recov-01",
        "phase": "recovery",
        "title": "System Restoration Plan",
        "description": "Documented procedures for restoring systems from clean backups or rebuilding from scratch.",
        "scoring": {
            0: "No system restoration plan",
            1: "Backups exist but restoration procedures are undocumented",
            2: "Documented restoration procedures with prioritized system recovery order",
            3: "Restoration procedures tested quarterly; RTO/RPO validated and met",
        },
    },
    {
        "id": "recov-02",
        "phase": "recovery",
        "title": "Backup Integrity Validation",
        "description": "Regular verification that backups are complete, uncorrupted, and recoverable.",
        "scoring": {
            0: "No backup validation process",
            1: "Backups exist but are never tested",
            2: "Periodic backup restoration tests with documented results",
            3: "Automated backup integrity checks; immutable backup copies maintained offline",
        },
    },
    {
        "id": "recov-03",
        "phase": "recovery",
        "title": "Monitoring During Recovery",
        "description": "Enhanced monitoring of restored systems to detect signs of re-compromise.",
        "scoring": {
            0: "No enhanced monitoring during recovery",
            1: "Manual spot-checks after restoration",
            2: "Enhanced monitoring rules activated during recovery period",
            3: "Automated elevated monitoring with defined observation period and sign-off criteria",
        },
    },
    {
        "id": "recov-04",
        "phase": "recovery",
        "title": "Business Continuity Integration",
        "description": "IR recovery aligned with business continuity and disaster recovery plans.",
        "scoring": {
            0: "IR and BC/DR plans are not integrated",
            1: "Informal awareness of BC/DR during recovery",
            2: "Documented integration points between IR and BC/DR plans",
            3: "Joint IR/BC/DR exercises conducted; mutual dependencies tested and validated",
        },
    },
    # --- Lessons Learned (4 items) ---
    {
        "id": "lessons-01",
        "phase": "lessons_learned",
        "title": "Post-Incident Review Process",
        "description": "Formal after-action review conducted after every significant incident.",
        "scoring": {
            0: "No post-incident review process",
            1: "Informal discussion after major incidents",
            2: "Structured post-incident review with documented findings and action items",
            3: "Blameless post-mortems with tracked action items; review template standardized",
        },
    },
    {
        "id": "lessons-02",
        "phase": "lessons_learned",
        "title": "Metrics and Reporting",
        "description": "IR metrics tracked and reported to management (MTTD, MTTC, incident counts by type).",
        "scoring": {
            0: "No IR metrics tracked",
            1: "Ad-hoc reporting after major incidents",
            2: "Regular metrics reporting with defined KPIs (MTTD, MTTC, etc.)",
            3: "Metrics drive continuous improvement; benchmarked against industry data",
        },
    },
    {
        "id": "lessons-03",
        "phase": "lessons_learned",
        "title": "Process Improvement Cycle",
        "description": "Findings from incidents systematically fed back into IR plan updates and control improvements.",
        "scoring": {
            0: "No feedback loop from incidents to improvements",
            1: "Occasional updates based on incidents",
            2: "Formal change management process for IR plan updates based on findings",
            3: "Continuous improvement cycle with tracked implementation of all post-incident recommendations",
        },
    },
    {
        "id": "lessons-04",
        "phase": "lessons_learned",
        "title": "Knowledge Base and Documentation",
        "description": "Searchable repository of past incidents, playbooks, and lessons learned.",
        "scoring": {
            0: "No incident knowledge base",
            1: "Some incident records but no organized repository",
            2: "Structured knowledge base with searchable incident records and playbooks",
            3: "Knowledge base actively maintained; referenced in training and used to update detection rules",
        },
    },
]


# ---------------------------------------------------------------------------
# MTTC (Mean Time to Contain) benchmarks by readiness band
# Source: industry benchmark composites from IBM X-Force, Ponemon, and
# SANS IR surveys, normalized to readiness percentage bands.
# ---------------------------------------------------------------------------

MTTC_BENCHMARKS = [
    {"min_score": 90, "max_score": 100, "mttc_hours": 24,  "label": "Excellent"},
    {"min_score": 80, "max_score": 89,  "mttc_hours": 48,  "label": "Strong"},
    {"min_score": 70, "max_score": 79,  "mttc_hours": 96,  "label": "Moderate"},
    {"min_score": 60, "max_score": 69,  "mttc_hours": 168, "label": "Weak"},
    {"min_score": 0,  "max_score": 59,  "mttc_hours": 336, "label": "Critical"},
]


# ---------------------------------------------------------------------------
# Remediation effort estimates per checklist item
# effort_days: estimated calendar days to go from score 0 to score 3
# impact: high / medium / low  — relative impact on overall readiness
# ---------------------------------------------------------------------------

REMEDIATION_EFFORTS = {
    "prep-01":    {"effort_days": 10, "impact": "high"},
    "prep-02":    {"effort_days": 14, "impact": "high"},
    "prep-03":    {"effort_days": 7,  "impact": "high"},
    "prep-04":    {"effort_days": 5,  "impact": "medium"},
    "prep-05":    {"effort_days": 14, "impact": "high"},
    "detect-01":  {"effort_days": 30, "impact": "high"},
    "detect-02":  {"effort_days": 21, "impact": "medium"},
    "detect-03":  {"effort_days": 5,  "impact": "high"},
    "detect-04":  {"effort_days": 14, "impact": "high"},
    "detect-05":  {"effort_days": 14, "impact": "medium"},
    "contain-01": {"effort_days": 10, "impact": "high"},
    "contain-02": {"effort_days": 30, "impact": "high"},
    "contain-03": {"effort_days": 7,  "impact": "medium"},
    "contain-04": {"effort_days": 7,  "impact": "medium"},
    "contain-05": {"effort_days": 3,  "impact": "medium"},
    "erad-01":    {"effort_days": 10, "impact": "high"},
    "erad-02":    {"effort_days": 14, "impact": "high"},
    "erad-03":    {"effort_days": 21, "impact": "high"},
    "erad-04":    {"effort_days": 7,  "impact": "high"},
    "erad-05":    {"effort_days": 7,  "impact": "medium"},
    "recov-01":   {"effort_days": 14, "impact": "high"},
    "recov-02":   {"effort_days": 10, "impact": "high"},
    "recov-03":   {"effort_days": 7,  "impact": "medium"},
    "recov-04":   {"effort_days": 14, "impact": "high"},
    "lessons-01": {"effort_days": 5,  "impact": "high"},
    "lessons-02": {"effort_days": 10, "impact": "medium"},
    "lessons-03": {"effort_days": 7,  "impact": "high"},
    "lessons-04": {"effort_days": 14, "impact": "medium"},
}
