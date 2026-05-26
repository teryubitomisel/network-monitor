import subprocess, time, json, statistics
from datetime import datetime

class NetworkMonitor:
    def __init__(self, targets=None):
        self.targets = targets or ["8.8.8.8", "1.1.1.1", "google.com"]
        self.history = {t: [] for t in self.targets}
    
    def ping(self, host, count=3):
        try:
            result = subprocess.run(
                ["ping", "-c", str(count), "-W", "2", host],
                capture_output=True, text=True, timeout=10
            )
            times = []
            for line in result.stdout.split("
"):
                if "time=" in line:
                    t = float(line.split("time=")[1].split()[0])
                    times.append(t)
            return {"host": host, "alive": len(times) > 0, "avg": statistics.mean(times) if times else None,
                    "min": min(times) if times else None, "max": max(times) if times else None,
                    "loss": round((1 - len(times)/count) * 100)}
        except Exception as e:
            return {"host": host, "alive": False, "error": str(e)}
    
    def check_all(self):
        results = []
        for target in self.targets:
            r = self.ping(target)
            r["timestamp"] = datetime.now().isoformat()
            self.history[target].append(r)
            results.append(r)
        return results
    
    def report(self):
        print(f"
{'='*50}")
        print(f"Network Monitor Report - {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*50}")
        for target in self.targets:
            data = self.history[target]
            if data:
                latest = data[-1]
                status = "UP" if latest.get("alive") else "DOWN"
                avg = f"{latest.get('avg', 0):.1f}ms" if latest.get("avg") else "N/A"
                print(f"  {target:20s} [{status}] avg={avg} loss={latest.get('loss', 100)}%")

if __name__ == "__main__":
    mon = NetworkMonitor()
    mon.check_all()
    mon.report()
