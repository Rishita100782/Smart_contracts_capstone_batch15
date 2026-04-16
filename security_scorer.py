import os
import warnings
import joblib
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
warnings.filterwarnings("ignore")
tf.get_logger().setLevel("ERROR")

SEVERITY = {
    "reentrancy": 9.0,
    "access_control": 8.5,
    "arithmetic": 7.0,
    "unchecked_low_level_calls": 6.5,
    "denial_of_service": 6.0,
    "bad_randomness": 5.5,
    "time_manipulation": 5.0,
    "front_running": 4.5,
    "short_addresses": 3.0,
    "other": 4.0,
}

RECOMMENDATIONS = {
    "reentrancy": [
        "Follow checks-effects-interactions pattern",
        "Add ReentrancyGuard modifier from OpenZeppelin",
        "Update state BEFORE external calls"
    ],
    "access_control": [
        "Use Ownable or AccessControl from OpenZeppelin",
        "Avoid using tx.origin for authentication",
        "Add explicit role-based access checks"
    ],
    "arithmetic": [
        "Use Solidity 0.8+ with built-in overflow checks",
        "Use SafeMath library for older Solidity versions",
        "Add explicit bounds checking"
    ],
    "unchecked_low_level_calls": [
        "Check return values of call(), send(), and delegatecall()",
        "Use require() to enforce successful execution",
        "Avoid low-level calls when possible"
    ],
    "denial_of_service": [
        "Avoid unbounded loops",
        "Use pull payment pattern instead of push",
        "Add gas limits to iterations"
    ],
    "bad_randomness": [
        "Avoid block.timestamp and blockhash for randomness",
        "Use Chainlink VRF for secure randomness",
        "Implement commit-reveal schemes"
    ],
    "time_manipulation": [
        "Avoid strict reliance on block.timestamp",
        "Use block numbers instead of timestamps",
        "Add tolerance margins for time-based conditions"
    ],
    "front_running": [
        "Use commit-reveal mechanisms",
        "Add slippage protection checks",
        "Use private transaction pools when possible"
    ],
    "short_addresses": [
        "Validate input lengths explicitly",
        "Use modern Solidity versions with automatic padding",
        "Avoid manual calldata decoding"
    ],
    "other": [
        "Review contract logic thoroughly",
        "Follow Solidity best practices",
        "Consider a professional security audit"
    ]
}


class SecurityScorer:
    def __init__(self):
        self.model = load_model("cnn_model.h5")
        self.tokenizer = joblib.load("cnn_tokenizer.joblib")
        self.vuln_types = joblib.load("cnn_vuln_types.joblib")
        self.max_len = 400

    def detect_vulnerabilities(self, code):
        seq = self.tokenizer.texts_to_sequences([code])
        pad = pad_sequences(seq, maxlen=self.max_len)
        preds = self.model.predict(pad, verbose=0)[0]

        vulns = [
            self.vuln_types[i]
            for i, p in enumerate(preds)
            if p > 0.15 and self.vuln_types[i] not in ("safe", "vulnerable")
        ]

        return vulns if vulns else ["safe"]

    def analyze(self, code, contract_name):
        vulns = self.detect_vulnerabilities(code)

        if vulns == ["safe"]:
            score = 100
            risk = "LOW"
            emoji = "🟢"
        else:
            score = max(0, 100 - len(vulns) * 40)
            risk = "HIGH" if score < 60 else "MEDIUM"
            emoji = "🔴" if risk == "HIGH" else "🟡"

        vuln_details = [
            {"type": v, "severity": SEVERITY.get(v, 4.0)}
            for v in vulns if v != "safe"
        ]

        recs = []
        for v in vulns:
            recs.extend(RECOMMENDATIONS.get(v, []))

        return {
            "contract_name": contract_name,
            "security_score": round(score, 1),
            "risk_level": risk,
            "risk_emoji": emoji,
            "vulnerability_details": vuln_details,
            "recommendations": list(dict.fromkeys(recs)),  # remove duplicates
            "chain_penalty": 0
        }

def generate_report(a):
    w = 66
    lines = []

    lines.append("╔" + "═" * w + "╗")
    lines.append("║" + "SMART CONTRACT SECURITY ANALYSIS".center(w) + "║")
    lines.append("╠" + "═" * w + "╣")

    lines.append(f"║  Contract: {a['contract_name']}".ljust(w) + "║")
    lines.append(f"║  Security Score: {a['security_score']}/100".ljust(w) + "║")
    lines.append(f"║  Risk Level: {a['risk_emoji']} {a['risk_level']}".ljust(w) + "║")

    lines.append("╠" + "═" * w + "╣")
    lines.append("║  DETECTED VULNERABILITIES:".ljust(w) + "║")

    if not a["vulnerability_details"]:
        lines.append("║  ✓ No vulnerabilities detected".ljust(w) + "║")
    else:
        for v in a["vulnerability_details"]:
            name = v["type"].replace("_", " ").title()
            lines.append(f"║  • {name} (Severity: {v['severity']})".ljust(w) + "║")

    if a["recommendations"]:
        lines.append("╠" + "═" * w + "╣")
        lines.append("║  RECOMMENDATIONS:".ljust(w) + "║")
        for i, r in enumerate(a["recommendations"], 1):
            lines.append(f"║  {i}. {r}".ljust(w) + "║")

    lines.append("╠" + "═" * w + "╣")
    lines.append("║  Score Breakdown:".ljust(w) + "║")
    lines.append(f"║  Base vulnerabilities: {len(a['vulnerability_details'])}".ljust(w) + "║")
    lines.append(f"║  Chain penalty: -{a['chain_penalty']} points".ljust(w) + "║")
    lines.append(f"║  Final score: {a['security_score']}/100".ljust(w) + "║")

    lines.append("╚" + "═" * w + "╝")
    return "\n".join(lines)
