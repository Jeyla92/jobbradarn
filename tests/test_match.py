from jobbradarn.match import build_prompt, missing_skills

AD = {
    "headline": "Python-utvecklare",
    "employer": "Exempel AB",
    "description": "Vi söker någon som kan Python, AWS och Docker.",
}


def test_prompt_contains_cv_and_ad():
    prompt = build_prompt("Jag kan Python.", AD, ["Python och AWS"])

    assert "Jag kan Python." in prompt
    assert "Python-utvecklare - Exempel AB" in prompt
    assert "Python och AWS" in prompt


def test_missing_skills_are_in_ad_but_not_in_cv():
    assert missing_skills("Jag kan Python.", AD) == ["AWS", "Docker"]
