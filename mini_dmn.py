import json
import os
import re
from google import genai
from google.genai import types

ALLOWED_KEYWORDS = {"AND", "OR", "NOT", "true", "false"}

def validate_expression(expr: str, variables: set):
    # Ensure the expression only uses allowed variables and operators.

    tokens = re.findall(r"[A-Za-z_]+", expr)

    for token in tokens:
        if token in ALLOWED_KEYWORDS:
            continue
        if token not in variables:
            raise ValueError(f"Unknown variable in expression: {token}")

def eval_expression(expr: str, context: dict) -> bool:
    # Evaluate a validated boolean expression against patient inputs.
    python_expr = (
        expr.replace("AND", "and")
            .replace("OR", "or")
            .replace("NOT", "not")
            .replace("true", "True")
            .replace("false", "False")
    )

    return eval(python_expr, {}, context)

def generate_mermaid_flowchart(ruleset: dict) -> str:
    # Generate a Mermaid flowchart for a DMN-style ruleset.
    lines = ["flowchart TD"]

    rules = ruleset["rules"]

    for i, rule in enumerate(rules):
        rule_id = rule.get("id")

        if rule_id:
            yes_target = rule["then"]

            if i + 1 < len(rules):
                no_target = rules[i + 1]["id"]
            else:
                no_target = ruleset.get("default", "DEFAULT")

            lines.append(f'{rule_id} -->|Yes| {yes_target}')
            lines.append(f'{rule_id} -->|No| {no_target}')

    return "\n".join(lines)

def run_patient_through_ruleset(ruleset: dict, patient: dict) -> dict:
    # Run a single patient through the ruleset.

    variables = set(ruleset["variables"])
    rules = ruleset["rules"]

    path = []

    for rule in rules:
        rule_id = rule.get("id")

        # Skip default block
        if not rule_id:
            continue

        path.append(rule_id)

        when_expr = rule["when"]

        # Validate expression before evaluation
        validate_expression(when_expr, variables)

        # Evaluate against patient inputs
        if eval_expression(when_expr, patient):
            return {
                "outcome": rule["then"],
                "matched_rule": rule_id,
                "path": path,
                "evidence": rule.get("evidence")
            }

    # If no rule matched → default
    return {
        "outcome": ruleset.get("default"),
        "matched_rule": None,
        "path": path,
        "evidence": None
    }


def generate_ruleset(file_path: str):
    # Generate a ruleset from manual excerpts using Gemini model.

    # 1. Setup the client (ensure GOOGLE_API_KEY is in your environment variables)
    # Alternatively: client = genai.Client(api_key="YOUR_API_KEY")

    # Set as environment variables (recommended)
    GOOGLE_API_KEY = "YOUR_API_KEY" #Replace with your API key or set as environment variable
    #print(f"API Key: {GOOGLE_API_KEY}")
    client = genai.Client(vertexai=False, api_key=GOOGLE_API_KEY)

    try:
        # Open the file in read mode ('r')
        with open(file_path, 'r') as file:
            # Read the entire content of the file into a string
            content = file.read()
            # Print the content to standard output (the console)
            #print(content)
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
    except PermissionError:
        print(f"Error: You do not have permission to read the file '{file_path}'.")
        
    # 2. Define the prompt and model
    model_id = "gemini-3-flash-preview" # or "gemini-3-pro-preview" or "gemini-2.5-pro"
    prompt1 = "Given the list of manual excerpts \n" + content + "\n"
    prompt2 = """ please generate a Decision Modal and Notation rule set in Json format based on the given manual excerpts. Return ONLY raw JSON.
    Do NOT include markdown fences or explanations. 
    The specification for the rule set is:
    The rules should be in the same order of the excerpts, and with fields 'id', 'when', 'then', and 'evidence'. 
    Evidence field should be the chunk_id associated with the excerpt. 
    If 'Otherwise' in excerpt, it will be defined as the 'default' rule with no id, when, or then. Keep the 'default' rule outside of the rules array. Separate default into 'default' and 'default_evidence' fields.
    Define all the variables in 'variables' section in front of all the rules. Variables are referenced in 'when' fields.
    Expression language for when 
    ● Variables must come from the variables list.
    ● Literals allowed are true and false.
    ● Operators allowed are AND, OR, NOT. 
    ● Parentheses are allowed.
    ● A bare variable means that variable is true.
    """
    prompt = prompt1 + prompt2

    def load_ruleset(path):
        with open(path, 'r') as file:
            return json.load(file)

    try:
        response = client.models.generate_content(
            model=model_id,
            contents=prompt
        )
        generated_text = response.text
        print(generated_text)
        
        with open("generated_ruleset.json", "w") as f:
            f.write(generated_text)

    except Exception as e:
        print(f"Error: {e}")


def main():
    with open("sample_ruleset.json", "r") as f:
        ruleset = json.load(f)
    variables = set(ruleset["variables"])
    
    for rule in ruleset["rules"]:
        if "when" in rule:
            validate_expression(rule["when"], variables)

    # 1. Generate Mermaid flowchart
    mermaid_text = generate_mermaid_flowchart(ruleset)
    print("=== Mermaid Flowchart ===")
    mermaid = generate_mermaid_flowchart(ruleset)

    # Write to file
    with open("flowchart.mmd", "w") as f:
        f.write(mermaid)
    
    print(mermaid)
    print()

    # Load sample patients
    patients = []
    with open("sample_patients.jsonl", "r") as f:
        for line in f:
            patients.append(json.loads(line))
    
    # 2. Run patients through ruleset
    print("=== Interpreter Results ===")
    for patient in patients:
        patient_id = patient["id"]
        inputs = {k: v for k, v in patient.items() if k != "id"}

        # Ensure patient has all required variables
        missing = variables - inputs.keys()
        if missing:
            raise ValueError(
                f"Patient {patient_id} missing variables: {missing}"
            )

        result = run_patient_through_ruleset(ruleset, inputs)

        print(f"Patient: {patient_id}")
        print(f"  Outcome: {result['outcome']}")
        print(f"  Matched rule: {result['matched_rule']}")
        print(f"  Path: {result['path']}")
        print()
    
    # 3. Generate ruleset from manual excerpts
    file_path = 'sample_manual_excerpt.jsonl'
    generate_ruleset(file_path)

if __name__ == "__main__":
    main()