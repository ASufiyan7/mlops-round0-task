import argparse
import yaml
import pandas as pd
import numpy as np
import json
import logging
import time
import sys
from pathlib import Path


# Logging Setup
def setup_logging(log_file: str):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ],
    )


# Config Loading & Validation
def load_and_validate_config(config_path: str):
    if not Path(config_path).exists():
        raise FileNotFoundError("Config file not found")

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    required_fields = ["seed", "window", "version"]

    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing config field: {field}")

    if not isinstance(config["seed"], int):
        raise TypeError("seed must be an integer")

    if not isinstance(config["window"], int) or config["window"] <= 0:
        raise ValueError("window must be a positive integer")

    if not isinstance(config["version"], str):
        raise TypeError("version must be a string")

    return config


# Dataset Loading & Validation
def load_and_validate_dataset(input_path: str):
    path = Path(input_path)

    if not path.exists():
        raise FileNotFoundError("Input CSV file not found")

    df = pd.read_csv(path)

    if df.empty:
        raise ValueError("CSV file is empty")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    return df


# Processing Logic
def compute_signals(df: pd.DataFrame, window: int):
    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    # Only compute signal where rolling_mean is not NaN
    df["signal"] = np.where(
        df["rolling_mean"].notna() & (df["close"] > df["rolling_mean"]),
        1,
        0,
    )

    return df


# Metrics Generation
def generate_metrics(df: pd.DataFrame, config: dict, latency_ms: int):
    valid_signals = df["signal"].dropna()

    signal_rate = float(valid_signals.mean())

    return {
        "version": config["version"],
        "rows_processed": len(df),
        "metric": "signal_rate",
        "value": round(signal_rate, 4),
        "latency_ms": latency_ms,
        "seed": config["seed"],
        "status": "success",
    }


# Error Metrics Writer
def write_error_metrics(output_path: str, version: str, message: str):
    error_output = {
        "version": version,
        "status": "error",
        "error_message": message,
    }

    with open(output_path, "w") as f:
        json.dump(error_output, f, indent=2)

    print(json.dumps(error_output, indent=2))


# Main Execution
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)
    args = parser.parse_args()

    setup_logging(args.log_file)
    logging.info("Job started")

    start_time = time.time()

    try:
        config = load_and_validate_config(args.config)
        np.random.seed(config["seed"])
        logging.info(f"Config loaded: {config}")

        df = load_and_validate_dataset(args.input)
        logging.info(f"Rows loaded: {len(df)}")

        df = compute_signals(df, config["window"])
        logging.info("Rolling mean and signal computed")

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = generate_metrics(df, config, latency_ms)

        with open(args.output, "w") as f:
            json.dump(metrics, f, indent=2)

        logging.info(f"Metrics generated: {metrics}")
        logging.info("Job completed successfully")

        print(json.dumps(metrics, indent=2))
        sys.exit(0)

    except Exception as e:
        logging.error(f"Error occurred: {str(e)}")

        version = "unknown"
        if "config" in locals():
            version = config.get("version", "unknown")

        write_error_metrics(args.output, version, str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()