from jobbradarn.analysis import count_skills, find_skills


def test_finds_skills_regardless_of_case():
    assert find_skills("Vi söker någon som kan PYTHON och Sql") == {"Python", "SQL"}


def test_java_is_not_found_in_javascript():
    assert find_skills("Erfarenhet av JavaScript") == {"JavaScript"}


def test_finds_skills_with_special_characters():
    assert find_skills("Du kan C# och C++") == {"C#", "C++"}


def test_ignores_words_inside_other_words():
    assert find_skills("Vi har en flaska vatten") == set()


def test_counts_each_skill_once_per_ad():
    ads = [
        {"headline": "Python-utvecklare", "description": "Python, Python och AWS"},
        {"headline": "Backend", "description": "Python och Docker"},
    ]

    counts = count_skills(ads)

    assert counts["Python"] == 2
    assert counts["AWS"] == 1
    assert counts["Docker"] == 1
