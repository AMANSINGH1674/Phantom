"""Sample documents for 5 data silos — 10 documents each, 50 total."""

from __future__ import annotations

SAMPLE_DOCUMENTS: dict[str, list[dict[str, str]]] = {
    "medical": [
        {"id": "med-001", "content": "Randomized controlled trial showed 23% reduction in HbA1c levels with GLP-1 receptor agonist therapy over 52 weeks in type 2 diabetes patients."},
        {"id": "med-002", "content": "CRISPR-Cas9 gene editing successfully corrected sickle cell disease mutations in patient-derived hematopoietic stem cells with 89% efficiency."},
        {"id": "med-003", "content": "Meta-analysis of 47 studies confirms that Mediterranean diet reduces cardiovascular mortality risk by 31% compared to standard Western diet."},
        {"id": "med-004", "content": "Novel mRNA vaccine platform achieved 94.1% efficacy against respiratory syncytial virus in adults over 60 years old in Phase III trial."},
        {"id": "med-005", "content": "Deep learning model for retinal fundus image analysis detected diabetic retinopathy with 97.3% sensitivity and 93.2% specificity."},
        {"id": "med-006", "content": "Gut microbiome transplant from healthy donors restored Clostridioides difficile infection remission in 91% of recurrent cases."},
        {"id": "med-007", "content": "CAR-T cell therapy targeting CD19 produced complete remission in 73% of relapsed B-cell acute lymphoblastic leukemia patients."},
        {"id": "med-008", "content": "Longitudinal study of 12,000 patients found that sleep duration below 6 hours increases all-cause mortality risk by 12%."},
        {"id": "med-009", "content": "Robotic-assisted laparoscopic surgery reduced post-operative recovery time by 40% compared to open surgery for prostatectomy."},
        {"id": "med-010", "content": "Alzheimer's disease biomarker panel combining plasma p-tau217 and amyloid PET achieved 96% diagnostic accuracy in early detection."},
    ],
    "legal": [
        {"id": "leg-001", "content": "Supreme Court ruling established that AI-generated content is not eligible for copyright protection under current intellectual property law."},
        {"id": "leg-002", "content": "GDPR Article 22 requires that automated decision-making systems provide meaningful explanation of the logic involved to affected data subjects."},
        {"id": "leg-003", "content": "Class action settlement of $725 million resolved claims that social media company violated user privacy through unauthorized data sharing with third parties."},
        {"id": "leg-004", "content": "Employment discrimination case established precedent that algorithmic hiring tools must undergo disparate impact analysis under Title VII."},
        {"id": "leg-005", "content": "Cross-border data transfer framework requires standard contractual clauses and supplementary technical measures for EU-US data flows."},
        {"id": "leg-006", "content": "Patent eligibility for machine learning methods requires demonstration of technical improvement beyond mere automation of mental processes."},
        {"id": "leg-007", "content": "Antitrust investigation found that dominant cloud provider engaged in self-preferencing by privileging its own AI services on its marketplace."},
        {"id": "leg-008", "content": "Regulatory guidance mandates that financial institutions using AI for credit scoring must maintain model explainability and auditability."},
        {"id": "leg-009", "content": "Data breach notification laws now require disclosure within 72 hours and must include assessment of risk to affected individuals."},
        {"id": "leg-010", "content": "Landmark ruling determined that training AI models on publicly available data constitutes fair use under certain conditions of transformative purpose."},
    ],
    "financial": [
        {"id": "fin-001", "content": "Q4 earnings report shows 18% YoY revenue growth driven by cloud services, with operating margin expanding to 34.2% from 31.7%."},
        {"id": "fin-002", "content": "Federal Reserve raised interest rates by 25 basis points, citing persistent core inflation at 3.2% above the 2% target."},
        {"id": "fin-003", "content": "Portfolio stress testing under adverse scenario projects maximum drawdown of 28% with recovery period of 14 months."},
        {"id": "fin-004", "content": "Algorithmic trading system achieved Sharpe ratio of 2.4 over 36-month backtest period using momentum and mean-reversion signals."},
        {"id": "fin-005", "content": "ESG fund inflows reached $42 billion in Q3, representing 35% of total mutual fund net new assets."},
        {"id": "fin-006", "content": "Credit risk model using gradient boosting achieved AUC of 0.89 for predicting 90-day delinquency on consumer loan portfolio."},
        {"id": "fin-007", "content": "Cryptocurrency market capitalization declined 22% following regulatory enforcement action against major exchange for commingling customer funds."},
        {"id": "fin-008", "content": "Monte Carlo simulation of retirement portfolio with 60/40 allocation shows 92% probability of sustaining 4% withdrawal rate over 30 years."},
        {"id": "fin-009", "content": "Real-time fraud detection system using graph neural networks reduced false positive rate by 45% while maintaining 99.1% true positive rate."},
        {"id": "fin-010", "content": "Sovereign wealth fund increased allocation to private equity to 22%, targeting infrastructure and renewable energy with 15-year investment horizon."},
    ],
    "engineering": [
        {"id": "eng-001", "content": "Kubernetes cluster autoscaler reduced infrastructure costs by 37% through predictive pod scheduling based on historical traffic patterns."},
        {"id": "eng-002", "content": "Distributed tracing implementation across 200 microservices reduced mean-time-to-detection from 45 minutes to 3 minutes for cascading failures."},
        {"id": "eng-003", "content": "Database migration from PostgreSQL to CockroachDB achieved 99.999% availability during zero-downtime schema migration of 4TB dataset."},
        {"id": "eng-004", "content": "WebAssembly compilation of ML inference model reduced client-side prediction latency from 200ms to 12ms compared to REST API approach."},
        {"id": "eng-005", "content": "Chaos engineering experiments revealed that circuit breaker timeout of 500ms provides optimal balance between failure detection and false positive rate."},
        {"id": "eng-006", "content": "gRPC migration from REST reduced API payload sizes by 68% and p99 latency by 42% for internal service communication."},
        {"id": "eng-007", "content": "Feature flag system processes 50,000 evaluations per second with p99 latency under 2ms using bloom filter pre-check and local cache."},
        {"id": "eng-008", "content": "CI/CD pipeline optimization reduced build times from 28 minutes to 7 minutes through dependency caching and parallel test execution."},
        {"id": "eng-009", "content": "Edge computing deployment of TensorFlow Lite models on IoT devices achieved 15ms inference time with 94% accuracy on anomaly detection."},
        {"id": "eng-010", "content": "Service mesh implementation with Istio reduced cross-service authentication overhead by 60% through mutual TLS certificate rotation."},
    ],
    "hr": [
        {"id": "hr-001", "content": "Annual employee engagement survey shows 78% satisfaction rate, with work-life balance scoring lowest at 62% across engineering teams."},
        {"id": "hr-002", "content": "Diversity hiring initiative increased underrepresented group representation in technical roles from 18% to 27% over two fiscal years."},
        {"id": "hr-003", "content": "Remote work policy allows up to 3 days per week work-from-home with mandatory in-office presence on Tuesday and Thursday."},
        {"id": "hr-004", "content": "Performance review calibration process requires manager agreement within 5% distribution targets for each rating tier across departments."},
        {"id": "hr-005", "content": "Employee retention analysis found that career development opportunities are the strongest predictor of 2-year retention, outweighing compensation by 1.4x."},
        {"id": "hr-006", "content": "Parental leave policy updated to 20 weeks paid leave for all parents regardless of gender, with optional 4-week gradual return program."},
        {"id": "hr-007", "content": "Internal mobility program facilitated 340 role transfers last year, with 89% of transferred employees reporting higher job satisfaction."},
        {"id": "hr-008", "content": "Compensation benchmarking analysis indicates 8% below-market positioning for senior engineers, recommending targeted equity refresh grants."},
        {"id": "hr-009", "content": "Onboarding program redesign reduced new hire time-to-productivity from 90 days to 45 days through structured mentorship and milestone tracking."},
        {"id": "hr-010", "content": "Workplace safety audit identified 12 ergonomic risk factors in open office layout, recommending adjustable standing desks and monitor arm installations."},
    ],
}


# Ground truth relevance for evaluation queries
EVALUATION_QUERIES: list[dict] = [
    {
        "query": "What are the latest advances in gene therapy and genetic disease treatment?",
        "relevant_docs": ["med-002", "med-007"],
        "silo": "medical",
    },
    {
        "query": "How does AI regulation impact automated decision making?",
        "relevant_docs": ["leg-001", "leg-002", "leg-004", "leg-006", "leg-008", "leg-010"],
        "silo": "legal",
    },
    {
        "query": "What machine learning methods are used in financial risk assessment?",
        "relevant_docs": ["fin-003", "fin-004", "fin-006", "fin-009"],
        "silo": "financial",
    },
    {
        "query": "How can infrastructure costs be reduced in cloud deployments?",
        "relevant_docs": ["eng-001", "eng-006", "eng-008"],
        "silo": "engineering",
    },
    {
        "query": "What factors influence employee retention and satisfaction?",
        "relevant_docs": ["hr-001", "hr-005", "hr-007", "hr-008"],
        "silo": "hr",
    },
    {
        "query": "What is the efficacy of new vaccine technologies?",
        "relevant_docs": ["med-004"],
        "silo": "medical",
    },
    {
        "query": "How do data privacy laws affect cross-border data transfers?",
        "relevant_docs": ["leg-002", "leg-003", "leg-005", "leg-009"],
        "silo": "legal",
    },
    {
        "query": "What are the performance benchmarks for AI inference at the edge?",
        "relevant_docs": ["eng-004", "eng-009"],
        "silo": "engineering",
    },
    {
        "query": "How is deep learning applied in medical diagnostics?",
        "relevant_docs": ["med-005", "med-010"],
        "silo": "medical",
    },
    {
        "query": "What are current trends in ESG and sustainable investing?",
        "relevant_docs": ["fin-005", "fin-010"],
        "silo": "financial",
    },
]
