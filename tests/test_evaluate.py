from jobbradarn.evaluate import is_relevant, keyword_search, precision


def ad(ad_id, headline, description=""):
    return {
        "id": ad_id,
        "headline": headline,
        "employer": f"Företag {ad_id}",
        "description": description,
    }


def test_relevant_word_must_start_a_word():
    assert is_relevant("AI-utvecklare", ["ai"])
    assert not is_relevant("Trainee", ["ai"])


def test_relevant_word_can_be_start_of_longer_word():
    assert is_relevant("Dataanalytiker", ["data"])


def test_precision_counts_missing_results_as_wrong():
    ads = [ad("1", "Data Engineer"), ad("2", "Sjuksköterska")]

    assert precision(ads, ["data"], k=5) == 0.2


def test_keyword_search_ranks_most_matching_words_first():
    ads = [
        ad("1", "Utvecklare", "java"),
        ad("2", "Backend-utvecklare", "java och backend"),
        ad("3", "Sjuksköterska", "vård"),
    ]

    results = keyword_search("java backend", ads)

    assert [a["id"] for a in results] == ["2", "1"]


def test_keyword_search_ignores_stop_words():
    ads = [ad("1", "Kock", "Jag kan laga mat och diska")]

    assert keyword_search("jag kan och", ads) == []
