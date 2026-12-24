# Smart Energy Anomaly Monitor

A lightweight Python script that reads energy consumption logs, computes a statistical baseline, flags unusual spikes, and exports alerts to CSV.

## How It Works
- Loads valid `kwh` readings from a CSV file
- Computes the mean and standard deviation to set an upper spike threshold
- Flags readings above the threshold and writes them to `alerts.csv`

## Usage
```bash
python monitor.py
