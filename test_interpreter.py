from mini_dmn import run_patient_through_ruleset

def test_three_patients():
    ruleset = {
        "variables": ["danger_sign", "chest_indrawing", "stridor", "fast_breathing"],
        "rules": [
            {"id": "R1", "when": "danger_sign", "then": "SEVERE"},
            {"id": "R2", "when": "chest_indrawing OR stridor", "then": "SEVERE"},
            {"id": "R3", "when": "fast_breathing", "then": "PNEUMONIA"}
        ],
        "default": "COUGH_NO_PNEUMONIA"
    }

    patients = [
        ({"danger_sign": True,  "chest_indrawing": False, "stridor": False, "fast_breathing": False}, "SEVERE"),
        ({"danger_sign": False, "chest_indrawing": False, "stridor": False, "fast_breathing": True},  "PNEUMONIA"),
        ({"danger_sign": False, "chest_indrawing": False, "stridor": False, "fast_breathing": False}, "COUGH_NO_PNEUMONIA")
    ]

    for inputs, expected in patients:
        result = run_patient_through_ruleset(ruleset, inputs)
        assert result["outcome"] == expected

if __name__ == "__main__":
    test_three_patients()
    print("All interpreter tests passed.")