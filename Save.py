import json
from pathlib import Path
from datetime import datetime, timezone


INPUT_FILE = "InputData.JSON"
LOG_FILE = "Generated Structured Log.JSON"
AUDIT_FILE = "Internal Audit Review.JSON"
VALIDATION_FILE = "validation_result.json"
CBP_NODE_STORE = "cbp_node_store.json"


def load_json(path: str) -> dict:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path.resolve()}")
    with file_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def generate_node_id(prefix: str = "CBP-CREDIT") -> str:
    now = datetime.now(timezone.utc)
    return f"{prefix}-{now.strftime('%Y%m%dT%H%M%SZ')}"


def build_cbp_node(
    input_data: dict,
    structured_log: dict,
    audit_review: dict,
    validation_result: dict
) -> dict:
    now = datetime.now(timezone.utc).isoformat()

    node_id = generate_node_id()

    cbp_node = {
        "node_id": node_id,
        "node_type": "CreditDecision",
        "timestamp": now,
        "status": "active",

        "Context": {
            "company": input_data.get("company"),
            "domain": "New Counterparty Onboarding",
            "use_case": "AI-Assisted Credit Decision with Built-in Audit Logging"
        },

        "Concept": structured_log.get("Concept", {}),
        "Intent": structured_log.get("Intent"),
        "Boundary": structured_log.get("Boundary", {}),
        "Rationale": structured_log.get("Rationale", []),

        "InputData": {
            "financials": input_data.get("financials", {}),
            "payment_history": input_data.get("payment_history", {}),
            "risk_factors": input_data.get("risk_factors", {}),
            "compliance": input_data.get("compliance", {})
        },

        "Decision": structured_log.get("Decision", {}),

        "Audit": {
            "decision_reference": audit_review.get("decision_reference"),
            "audit_check": audit_review.get("audit_check", {}),
            "audit_comment": audit_review.get("audit_comment"),
            "audit_status": audit_review.get("audit_status")
        },

        "Validation": validation_result,

        "Meta": {
            "human_override": structured_log.get("Human_Override", False),
            "reviewer": structured_log.get("Reviewer"),
            "source_files": [
                INPUT_FILE,
                LOG_FILE,
                AUDIT_FILE,
                VALIDATION_FILE
            ]
        }
    }

    return cbp_node


def save_cbp_node(node: dict, store_path: str = CBP_NODE_STORE) -> None:
    file_path = Path(store_path)

    if file_path.exists():
        with file_path.open("r", encoding="utf-8") as f:
            try:
                store = json.load(f)
            except json.JSONDecodeError:
                store = []
    else:
        store = []

    if not isinstance(store, list):
        store = [store]

    store.append(node)

    with file_path.open("w", encoding="utf-8") as f:
        json.dump(store, f, indent=2, ensure_ascii=False)


def main() -> None:
    input_data = load_json(INPUT_FILE)
    structured_log = load_json(LOG_FILE)
    audit_review = load_json(AUDIT_FILE)
    validation_result = load_json(VALIDATION_FILE)

    cbp_node = build_cbp_node(
        input_data=input_data,
        structured_log=structured_log,
        audit_review=audit_review,
        validation_result=validation_result
    )

    save_cbp_node(cbp_node)

    print("=" * 60)
    print("CBP Node Saved")
    print("=" * 60)
    print(f"Node ID        : {cbp_node['node_id']}")
    print(f"Node Type      : {cbp_node['node_type']}")
    print(f"Company        : {cbp_node['Context']['company']}")
    print(f"Decision       : {cbp_node['Decision'].get('decision')}")
    print(f"Credit Limit   : {cbp_node['Decision'].get('credit_limit')}")
    print(f"Risk Level     : {cbp_node['Decision'].get('risk_level')}")
    print(f"Audit Status   : {cbp_node['Audit'].get('audit_status')}")
    print(f"Validation Pass: {cbp_node['Validation'].get('passed')}")
    print("-" * 60)
    print(f"Saved to       : {Path(CBP_NODE_STORE).resolve()}")
    print("=" * 60)


if __name__ == "__main__":
    main()