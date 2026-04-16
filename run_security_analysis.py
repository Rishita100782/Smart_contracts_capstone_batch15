import sys
import os
import importlib.util

# ============================================================================
# FORCE LOAD security_scorer.py (CNN VERSION ONLY)
# ============================================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SECURITY_SCORER_PATH = os.path.join(BASE_DIR, "security_scorer.py")

spec = importlib.util.spec_from_file_location(
    "security_scorer", SECURITY_SCORER_PATH
)
security_scorer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(security_scorer)

SecurityScorer = security_scorer.SecurityScorer
generate_report = security_scorer.generate_report


# ============================================================================
# ANALYSIS FUNCTIONS
# ============================================================================

def analyze_file(file_path):
    if not os.path.exists(file_path):
        print(f"❌ Error: File not found: {file_path}")
        return None

    if not file_path.endswith(".sol"):
        print(f"⚠️ Warning: File may not be a Solidity contract: {file_path}")

    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return None

    contract_name = os.path.basename(file_path)

    scorer = SecurityScorer()   # ✅ CNN-based scorer
    analysis = scorer.analyze(code, contract_name)

    return analysis


def analyze_directory(dir_path):
    results = []

    for root, _, files in os.walk(dir_path):
        for file in files:
            if file.endswith(".sol"):
                file_path = os.path.join(root, file)
                print(f"\n📄 Analyzing: {file_path}")
                analysis = analyze_file(file_path)
                if analysis:
                    results.append(analysis)

    return results


def print_summary(results):
    if not results:
        return

    print("\n" + "=" * 68)
    print("BATCH ANALYSIS SUMMARY".center(68))
    print("=" * 68)

    total = len(results)
    critical = sum(1 for r in results if r["risk_level"] == "CRITICAL")
    high = sum(1 for r in results if r["risk_level"] == "HIGH")
    medium = sum(1 for r in results if r["risk_level"] == "MEDIUM")
    low = sum(1 for r in results if r["risk_level"] == "LOW")

    avg_score = sum(r["security_score"] for r in results) / total

    print(f"\nTotal Contracts Analyzed: {total}")
    print(f"Average Security Score: {avg_score:.1f}/100")
    print(f"\nRisk Distribution:")
    print(f"  🔴 CRITICAL: {critical} ({critical/total*100:.1f}%)")
    print(f"  🟠 HIGH:     {high} ({high/total*100:.1f}%)")
    print(f"  🟡 MEDIUM:   {medium} ({medium/total*100:.1f}%)")
    print(f"  🟢 LOW:      {low} ({low/total*100:.1f}%)")


# ============================================================================
# MAIN
# ============================================================================

def main():
    print("\n" + "=" * 68)
    print("🔒 SMART CONTRACT SECURITY ANALYZER 🔒".center(68))
    print("CNN-Based Vulnerability Detection".center(68))
    print("=" * 68)

    if len(sys.argv) < 2:
        print("\n📖 Usage:")
        print("   python run_security_analysis.py <contract.sol>")
        print("   python run_security_analysis.py <directory>")
        return

    target = sys.argv[1]

    if os.path.isfile(target):
        analysis = analyze_file(target)
        if analysis:
            report = generate_report(analysis)
            print("\n" + report)

    elif os.path.isdir(target):
        results = analyze_directory(target)

        for analysis in results[:3]:
            report = generate_report(analysis)
            print("\n" + report)

        if len(results) > 3:
            print(f"\n... and {len(results) - 3} more contracts analyzed.")

        print_summary(results)

    else:
        print(f"❌ Error: Path not found: {target}")


if __name__ == "__main__":
    main()
