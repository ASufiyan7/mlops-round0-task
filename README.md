## Overview

This project implements a minimal MLOps-style batch job that demonstrates:

- Reproducibility (config + deterministic seed)
- Observability (structured logs + JSON metrics)
- Deployment readiness (Dockerized execution)

The job:
1. Loads config from YAML
2. Reads OHLCV CSV data
3. Computes rolling mean on `close`
4. Generates binary trading signal
5. Outputs structured metrics
6. Logs full execution flow

---

## Local Setup

Install dependencies:

pip install -r requirements.txt

Run:

python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

---

## Docker Setup

Build:

docker build -t mlops-task .

Run:

docker run --rm mlops-task

---

## Determinism

The pipeline sets a fixed random seed from config.yaml to ensure reproducible results.

Running the job multiple times produces identical outputs.

---

## Error Handling

The pipeline validates:

- Missing config file
- Invalid config structure
- Missing input file
- Empty CSV
- Missing `close` column

metrics.json is written in both success and failure cases.

---

## Example Output

{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4989,
  "latency_ms": 19,
  "seed": 42,
  "status": "success"
}