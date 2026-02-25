# Local-AI-SOC-USING-DataDog
Creating a Local AI SOC platform using Data Dog
# Local AI SOC using Datadog (Student Premium Friendly)

This repository provides a starter blueprint for building a **local AI SOC platform** while still using your **Datadog Student Premium subscription** for observability, dashboards, alerting, and incident workflows.

## What this gives you

- A local, private AI triage service using **Ollama + FastAPI**.
- A **Datadog Agent** running locally to ship logs/metrics/traces to your Datadog org.
- A clear workflow to analyze security events with local AI and operationalize findings in Datadog.

## Reference architecture

1. Local security telemetry sources (host logs, app logs, network sensors, honeypots).
2. Datadog Agent collects telemetry and forwards to Datadog.
3. A local `ai-triage` API sends suspicious events to a local LLM (Ollama).
4. AI output (summary, confidence, MITRE ATT&CK mapping, next actions) is attached to Datadog events/incidents.

## Prerequisites

- Docker + Docker Compose.
- Datadog account with your student premium plan.
- Datadog API key.

## Quick start

### 1) Configure environment

```bash
cp .env.example .env
```

Create `.env` manually if you prefer, with:

```bash
DD_API_KEY=<your_datadog_api_key>
DD_SITE=datadoghq.com
OLLAMA_MODEL=llama3.1:8b
```

### 2) Start stack

```bash
docker compose up -d --build
```

### 3) Pull an Ollama model

```bash
docker exec -it ollama ollama pull llama3.1:8b
```

### 4) Test triage endpoint

```bash
curl -s http://localhost:8000/triage \
  -H 'Content-Type: application/json' \
  -d '{
    "source":"suricata",
    "title":"Multiple SSH brute force attempts",
    "severity":"high",
    "raw_log":"src=10.10.10.5 dst=192.168.1.20 msg=SSH auth failures > 20 in 2 min",
    "tags":["auth", "bruteforce", "ssh"]
  }' | jq
```


## Setup in Antigravity

If your lab/environment is called **Antigravity**, use this checklist to run the same stack there.

### 1) Verify host requirements on Antigravity

```bash
uname -a
docker --version
docker compose version
```

If Docker is missing, install Docker Engine + Compose plugin on the Antigravity host before continuing.

### 2) Clone project in Antigravity workspace

```bash
git clone <your_repo_url>
cd Local-AI-SOC-USING-DataDog
```

### 3) Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set:

```bash
DD_API_KEY=<your_datadog_api_key>
DD_SITE=datadoghq.com
OLLAMA_MODEL=llama3.1:8b
```

### 4) Start services

```bash
docker compose up -d --build
```

### 5) Download model inside Ollama container

```bash
docker exec -it ollama ollama pull ${OLLAMA_MODEL:-llama3.1:8b}
```

### 6) Validate service health

```bash
docker compose ps
curl -s http://localhost:8000/health
```

Expected health response:

```json
{"status":"ok"}
```

### 7) Send a sample triage event

```bash
curl -s http://localhost:8000/triage \
  -H 'Content-Type: application/json' \
  -d '{
    "source":"suricata",
    "title":"Multiple SSH brute force attempts",
    "severity":"high",
    "raw_log":"src=10.10.10.5 dst=192.168.1.20 msg=SSH auth failures > 20 in 2 min",
    "tags":["auth", "bruteforce", "ssh"]
  }' | jq
```

### Antigravity troubleshooting

- `permission denied /var/run/docker.sock`: run as a user in the `docker` group or with elevated privileges.
- `datadog-agent` not sending data: confirm `DD_API_KEY`/`DD_SITE` and check `docker logs datadog-agent`.
- `ai-triage` returns 502: model may not be pulled yet; run the `ollama pull` command and retry.
- Port conflicts on shared Antigravity hosts: remap ports in `docker-compose.yml` if `8000`, `8125`, `8126`, or `11434` are already in use.

## Files in this repo

- `docker-compose.yml`: Datadog Agent + Ollama + AI triage API.
- `ai-triage/main.py`: FastAPI service for local AI SOC triage.
- `ai-triage/Dockerfile`: container build for the triage service.
- `ai-triage/requirements.txt`: Python dependencies.

## Suggested Datadog setup (for Student Premium)

1. **Security dashboard**
   - Create widgets for high-severity log count, auth failure trends, suspicious source IPs.
2. **Monitors**
   - Alert on spikes in failed logins, unusual outbound traffic, and critical process starts.
3. **Incident templates**
   - Use a template that includes AI triage fields: `summary`, `confidence`, `mitre_techniques`, `next_actions`.
4. **Tag strategy**
   - Standardize tags (`env`, `service`, `threat_type`, `asset_criticality`) so triage and filtering are consistent.

## Practical next steps

- Add real sources (e.g., Suricata, Wazuh, Falco, Sysmon forwarding).
- Send AI triage output back into Datadog as custom events/log enrichment.
- Add SOAR-style playbooks (block IP, disable account, isolate host).
- Introduce evaluation datasets to measure AI triage precision/recall.

## Notes

- Keep sensitive data local where possible; only forward needed telemetry to Datadog.
- Start with smaller models for cost/performance, then iterate.
- Student plans can have usage limits—monitor ingestion and retention in Datadog.
