import json
import re
import time
import os
import ldclient
from ldclient import Context
from ldclient.config import Config

class JSONParser:
    def parse(self, line):
        try:
            obj = json.loads(line)
            return {
                "timestamp": obj["timestamp"],
                "level": obj["level"],
                "service": obj["service"],
                "message": obj["message"],
                "user_id": obj["user_id"],
                "latency_ms": obj["latency_ms"]
            }
        except:
            return None

class RegexParser:
    pattern = re.compile(
        r'"timestamp":"([^"]+)",'
        r'"level":"([^"]+)",'
        r'"service":"([^"]+)",'
        r'"message":"([^"]+)",'
        r'"user_id":(\d+),'
        r'"latency_ms":(\d+)'
    )

    def parse(self, line):
        match = self.pattern.search(line)
        if match:
            return {
                "timestamp": match.group(1),
                "level": match.group(2),
                "service": match.group(3),
                "message": match.group(4),
                "user_id": int(match.group(5)),
                "latency_ms": int(match.group(6))
            }
        return None

def run(parser, lines):
    start = time.perf_counter()
    for line in lines:
        parser.parse(line)

    end = time.perf_counter()
    return end - start

def load_logs(filename):
    with open(filename, "r") as f:
        return f.readlines()

if __name__ == "__main__":
    sdk_key = os.getenv('LD_SDK_KEY')
    ldclient.set_config(Config(sdk_key))

    client = ldclient.get()
    if not client.is_initialized():
        print("SDK failed to initialize")
        exit()
        
    context = Context.create('log-processor')
    flag_value = client.variation("parsing-strategy", context, False)
    print(f"Our first feature flag is: {flag_value}")

    if flag_value:
        parser = RegexParser()
        print("Using Regex Parser")
    else:
        parser = JSONParser()
        print("Using JSON Parser")
    
    lines = load_logs("sample_logs.txt")
    elapsed_time = run(parser, lines)

    print(f"Time: {elapsed_time:.6f} seconds")
    print(f"Throughput: {len(lines)/elapsed_time:.2f} lines/sec")
