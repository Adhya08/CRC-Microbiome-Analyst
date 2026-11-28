# Deployment Architecture and Operations Guide — DEPLOYMENT.md

**Document ID:** DEP-001  
**Target:** DevOps, Clinical Researchers, and Reviewers  
**Effective Date:** 2026-11-28  
**Status:** ACTIVE  

---

## 1. Hosting Architecture & Stack Recommendations

The CRC Microbiome Analyst is packaged as a portable Python 3.10+ application suitable for containerized deployment across secure cloud and on-premise environments.

### Recommended Production Stack:
- **Container Runtime:** Docker (Alpine/Debian-slim base).
- **Orchestration / Hosting Target:**
  - *Option A (Recommended for Cloud):* Google Cloud Run or AWS ECS Fargate (stateless, auto-scaling to zero, managed TLS).
  - *Option B (Recommended for Research Demo):* Hugging Face Spaces (Docker SDK) or Streamlit Community Cloud.
  - *Option C (Institutional On-Prem):* Docker Compose behind an Nginx reverse proxy within hospital intranet.

```mermaid
flowchart LR
    Client["User Browser"] -->|HTTPS (TLS 1.3)| Proxy["Nginx / Cloud Run Load Balancer"]
    Proxy -->|/robots.txt| StaticRobots["robots.txt (Disallow: /)"]
    Proxy -->|All Other Routes| Streamlit["Streamlit Service (:8501)"]
    Streamlit --> InMem["In-Memory Inference & Rules Engine"]
    Streamlit -.-> Artifacts["models/final/ (Read-Only)"]
```

---

## 2. Model Artifact Shipping & Zero-Data Guarantees

> [!IMPORTANT]
> **No Raw Data Redistribution:** Deployment images MUST NOT contain `data/raw/` or any raw patient-level sequencing files.

- **Shipped Artifacts:**
  - `models/final/final_model_pipeline.joblib` (SHA-256: `efa558cce78fc647dcf3d5ab9c24c0d40c2a2a1c531e2f2cd19f5f316094d3d5`)
  - `models/final/feature_schema.json` (SHA-256: `ad9e68ef332b5134fcae5748b024bc769c8936a15b117f6ab9aba5247175b747`)
  - `models/final/artifact_manifest.json`
  - `content/sources.yaml`, `content/symptom_rules.yaml`, `content/faq.yaml`, `content/education/`
  - `data/demo_profiles/*.csv` (3 de-identified sample profiles)
- **Image Size:** The complete production Docker image is $< 450 \text{ MB}$.

---

## 3. Environment Variables Configuration

| Variable | Recommended Value | Purpose |
| :--- | :--- | :--- |
| `GLOBAL_SEED` | `42` | Deterministic random seed initialization |
| `APP_ENV` | `production` | Disables debug traces and dev reloaders |
| `STREAMLIT_SERVER_PORT` | `8501` | Listening port |
| `STREAMLIT_SERVER_HEADLESS`| `true` | Headless execution mode |
| `STREAMLIT_BROWSER_GATHER_USAGE_STATS` | `false` | Disables telemetry to protect patient privacy |

---

## 4. Reverse Proxy & robots.txt Configuration

### The Root File Serving Constraint:
Streamlit is designed as a single-page WebSocket application and **does not serve arbitrary static root files** (such as `/robots.txt` or `/security.txt`) directly from the document root.

### Resolution Architecture:
A reverse proxy (Nginx, Caddy, or Traefik) or cloud edge rule must intercept `/robots.txt` and serve it directly before routing other traffic to Streamlit:

#### Nginx Configuration Snippet:
```nginx
server {
    listen 443 ssl http2;
    server_name crc-analyst.research.org;

    ssl_certificate /etc/ssl/certs/crc.crt;
    ssl_certificate_key /etc/ssl/private/crc.key;
    ssl_protocols TLSv1.2 TLSv1.3;

    # Serve robots.txt directly
    location = /robots.txt {
        alias /app/robots.txt;
        add_header Content-Type text/plain;
    }

    # Proxy all application traffic to Streamlit
    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

> [!CAUTION]
> **robots.txt is NOT Access Control:** `robots.txt` is merely an advisory crawling request. Clinical research data boundaries and restricted administrative endpoints require cryptographic authentication (mTLS, OIDC, or VPN perimeter).

**Current Status:** `robots.txt deployment verification: PENDING` (verified locally; remote verification occurs upon live hosting activation).

---

## 5. Offline Fallback & Zero-External-Dependency Resilience

The entire application operates **100% offline**:
- Model inference runs locally via Scikit-learn and Platt calibration.
- Symptom rules run via deterministic local YAML logic.
- AI Assistant operates via offline token/keyword search on `content/faq.yaml` and report slot filling without external LLM API calls.
- In the event of network disruption during a live demo, the 3 pre-loaded demo profiles ensure zero downtime.
