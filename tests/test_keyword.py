from lrz_docs.keyword import keyword_score


def test_keyword_score_rewards_exact_terms():
    assert keyword_score("2FA recovery token", "Use a TAN list as a recovery token for 2FA.") > 0
    assert keyword_score("SCRATCH_DSS", "Use SCRATCH_DSS for temporary output.") > keyword_score("SCRATCH_DSS", "Use HOME.")
