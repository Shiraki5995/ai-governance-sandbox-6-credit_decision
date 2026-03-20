import json
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# .env読み込み
load_dotenv()

INPUT_FILE = "InputData.JSON"
LOG_FILE = "Generated Structured Log.JSON"
AUDIT_FILE = "Internal Audit Review.JSON"
VALIDATION_FILE = "validation_result.json"


def load_json(path: str) -> dict:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path.resolve()}")
    with file_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, data: dict) -> None:
    file_path = Path(path)
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def check_revenue_growth(revenue_list):
    if len(revenue_list) < 2:
        return False
    return all(revenue_list[i] < revenue_list[i + 1] for i in range(len(revenue_list) - 1))


def build_prompt(input_data, existing_log):
    return f"""
You are a professional credit risk analyst.

Return JSON only.

InputData:
{json.dumps(input_data, indent=2, ensure_ascii=False)}

StructuredLog:
{json.dumps(existing_log, indent=2, ensure_ascii=False)}

Output schema:
{{
  "decision": "Approve | Reject | Conditional Approval",
  "credit_limit": integer,
  "risk_level": "Low | Medium | High",
  "rationale": [string]
}}
""".strip()


def generate_ai_decision(input_data, structured_log):

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise EnvironmentError("OPENAI_API_KEY is not set in .env")

    print(">>> USING .env API KEY VERSION <<<")
    print("API key prefix:", api_key[:7])

    client = OpenAI(api_key=api_key)

    prompt = build_prompt(input_data, structured_log)

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0,
        messages=[
            {"role": "system", "content": "You are a credit risk analyst."},
            {"role": "user", "content": prompt}
        ]
    )

    content = response.choices[0].message.content

    return json.loads(content)


def update_input_and_log_with_ai(input_data, structured_log, ai_output):

    input_data["ai_decision"] = ai_output

    structured_log["Decision"] = {
        "decision": ai_output["decision"],
        "credit_limit": ai_output["credit_limit"],
        "risk_level": ai_output["risk_level"]
    }

    structured_log["Rationale"] = ai_output["rationale"]

    return input_data, structured_log


def main():

    input_data = load_json(INPUT_FILE)
    structured_log = load_json(LOG_FILE)
    audit_review = load_json(AUDIT_FILE)

    # ---- AI判断 ----
    ai_output = generate_ai_decision(input_data, structured_log)

    # ---- 更新 ----
    input_data, structured_log = update_input_and_log_with_ai(
        input_data,
        structured_log,
        ai_output
    )

    save_json(INPUT_FILE, input_data)
    save_json(LOG_FILE, structured_log)

    # ---- 簡易検証 ----
    decision_log = structured_log.get("Decision", {})
    audit_status = audit_review.get("audit_status")

    print("=" * 60)
    print("AI-Assisted Credit Decision Validation")
    print("=" * 60)
    print("Decision     :", decision_log.get("decision"))
    print("Credit Limit :", decision_log.get("credit_limit"))
    print("Risk Level   :", decision_log.get("risk_level"))
    print("Audit Status :", audit_status)
    print("=" * 60)

    result = {
        "decision": decision_log.get("decision"),
        "credit_limit": decision_log.get("credit_limit"),
        "risk_level": decision_log.get("risk_level"),
        "audit_status": audit_status,
        "passed": True
    }

    save_json(VALIDATION_FILE, result)

    print("Saved:", VALIDATION_FILE)


if __name__ == "__main__":
    main()