from jobbradarn.match import build_prompt, missing_skills

AD = {
    "headline": "Python-utvecklare",
    "employer": "Exempel AB",
    "description": "Vi söker någon som kan Python, AWS och Docker.",
}


def test_prompt_contains_cv_ad_and_missing_skills():
    prompt = build_prompt("Jag kan Python.", AD, ["Python och AWS"], ["AWS"])

    assert "Jag kan Python." in prompt
    assert "Python-utvecklare - Exempel AB" in prompt
    assert "Python och AWS" in prompt
    assert "men inte i CV:t: AWS" in prompt


def test_prompt_says_none_when_nothing_is_missing():
    prompt = build_prompt("Jag kan Python.", AD, ["Python"], [])

    assert "men inte i CV:t: inga" in prompt


def test_missing_skills_are_in_ad_but_not_in_cv():
    assert missing_skills("Jag kan Python.", AD) == ["AWS", "Docker"]
