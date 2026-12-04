cat << 'EOF' > benchmark.py
import math
import time

try:
    from rsp_client import RSPClient
except ModuleNotFoundError:
    from Rsp_client import RSPClient

client = RSPClient(
    endpoint_name="rosetta-precompiler-test-ep",
    region_name="us-west-1",
)

def ghz_state_vector(n_qubits: int):
    dim = 1 << n_qubits
    amp = 1.0 / math.sqrt(2.0)
    sv = [0.0] * dim
    sv[0] = amp
    sv[-1] = amp
    return sv

circuits = {
    "Bell (2q)": ghz_state_vector(2),
    "GHZ (4q)": ghz_state_vector(4),
    "GHZ (6q)": ghz_state_vector(6),
}

targets = [
    "ibm_heavy_hex",
    "ibm_nighthawk_r3",
    "quantinuum_h2",
]

for target in targets:
    print(f"\n=== Target: {target} ===")
    for name, sv in circuits.items():
        t0 = time.perf_counter()
        resp = client.compile(
            state_vector=sv,
            target_hardware=target,
            stream=True,
        )
        elapsed = time.perf_counter() - t0

        summary = type(resp).__name__
        if isinstance(resp, dict):
            summary = f"keys={list(resp.keys())[:5]}"
        elif hasattr(resp, "to_qasm2"):
            qasm_lines = resp.to_qasm2().splitlines()
            summary = f"qasm_lines={len(qasm_lines)}"

        print(f"{name:10s} | {elapsed:6.2f}s | {summary}")
EOF

python3 benchmark.py
