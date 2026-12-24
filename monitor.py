import csv
import statistics
import sys


def load_readings(path):
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            try:
                kwh = float(r["kwh"])
            except (ValueError, KeyError, TypeError):
                continue
            if kwh < 0:
                continue
            rows.append({
                "timestamp": (r.get("timestamp") or "").strip(),
                "zone": (r.get("zone") or "Unknown").strip(),
                "kwh": kwh,
            })
    return rows


def detect_anomalies(rows, multiplier=2.0):
    if len(rows) < 2:
        return []

    values = [r["kwh"] for r in rows]
    avg = statistics.mean(values)
    stdev = statistics.stdev(values)
    threshold = max(avg * multiplier, avg + 2 * stdev)

    alerts = []
    for r in rows:
        if r["kwh"] > threshold:
            ratio = r["kwh"] / avg if avg else 0
            alerts.append({
                "timestamp": r["timestamp"],
                "zone": r["zone"],
                "kwh": r["kwh"],
                "baseline_avg": round(avg, 2),
                "ratio_to_avg": round(ratio, 2),
            })
    return alerts


def save_alerts(alerts, output_path="alerts.csv"):
    fields = ["timestamp", "zone", "kwh", "baseline_avg", "ratio_to_avg"]
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(alerts)


def run_monitor(input_path, output_path="alerts.csv"):
    rows = load_readings(input_path)
    if not rows:
        print("No valid readings found.")
        return

    alerts = detect_anomalies(rows)
    save_alerts(alerts, output_path)

    print(f"Total valid readings: {len(rows)}")
    print(f"Anomalies detected: {len(alerts)}")
    for a in alerts:
        print(f"ALERT | {a['timestamp']} | {a['zone']} | {a['kwh']} kWh ({a['ratio_to_avg']}x avg)")
    print(f"Saved alerts to: {output_path}")


if __name__ == "__main__":
    source = sys.argv[1] if len(sys.argv) > 1 else "energy_readings.csv"
    run_monitor(source)
