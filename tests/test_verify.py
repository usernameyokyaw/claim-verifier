import pytest

from claim_verifier.arxiv_client import Paper, _parse, is_valid_id_format
from claim_verifier.verify import Citation, check_citation, normalize


class FakeSource:
    def __init__(self, papers):
        self.papers = {p.arxiv_id: p for p in papers}

    def get(self, arxiv_id):
        return self.papers.get(arxiv_id)


PAPER = Paper("2401.00001v1", "A Test Paper", "We show that Method X reduces errors by 20%.")
SRC = FakeSource([PAPER])


def test_quote_found_ignores_case_and_punctuation():
    r = check_citation(Citation("2401.00001v1", "method x reduces errors by 20"), SRC)
    assert r.ok


def test_missing_paper_is_rejected():
    r = check_citation(Citation("2401.99999", "anything"), SRC)
    assert not r.paper_exists and not r.ok


def test_invented_quote_is_rejected():
    r = check_citation(Citation("2401.00001v1", "Method X eliminates all errors"), SRC)
    assert r.paper_exists and not r.quote_found


def test_empty_quote_is_rejected():
    assert not check_citation(Citation("2401.00001v1", "  "), SRC).ok


def test_id_format():
    assert is_valid_id_format("2309.11495")
    assert is_valid_id_format("2309.11495v2")
    assert is_valid_id_format("cs/0112017")
    assert not is_valid_id_format("not-an-id")


def test_normalize():
    assert normalize("Hello,  World!") == "hello world"


def test_parse_skips_error_entries():
    xml = """<feed xmlns="http://www.w3.org/2005/Atom">
      <entry><id>http://arxiv.org/abs/2401.00001v1</id><title>T</title><summary>S  s</summary></entry>
      <entry><id>http://arxiv.org/api/errors#x</id><title></title><summary>err</summary></entry>
    </feed>"""
    papers = _parse(xml)
    assert [p.arxiv_id for p in papers] == ["2401.00001v1"]
    assert papers[0].abstract == "S s"


@pytest.mark.parametrize("abstract, quote", [
    ("The method is unsafe for clinical use.", "safe for clinical use"),
    ("It lowers the error by 1.5 percent.", "5 percent"),
    ("It changes the rate by -5% overall.", "rate by 5% overall"),
    ("We evaluate GPT-3.5 on this task.", "We evaluate GPT-3"),
    ("Trained on 10,000 examples.", "000 examples"),
    ("A threshold of .5 works.", "threshold of 5 works"),
    ("The value is -.5 here.", "value is .5 here"),
    ("A shift of \u20135 dB.", "shift of 5 dB"),
    ("A shift of $-$5 dB.", "shift of 5 dB"),
])
def test_partial_words_and_numbers_do_not_match(abstract, quote):
    source = OnePaper(abstract)
    assert not check_citation(Citation("2309.11495v2", quote), source).quote_found


@pytest.mark.parametrize("abstract, quote", [
    ("A 4-bit model, e.g. GPT-4, works.", "4 bit model e.g. gpt 4 works"),
    ("It improves from 32.5% to 65.1%.", "from 32.5% to 65.1%"),
    ("The change is \u22125 points.", "change is -5 points"),
    ("Scores rise by 5. Costs fall.", "rise by 5"),
    ("A threshold of .5 works.", "threshold of 0.5"),
    ("A shift of \u20135 dB.", "shift of -5 dB"),
    ("Between 3\u20135 or 10$-$20 layers.", "between 3-5 or 10-20 layers"),
    ("Trained on 10{,}000 images.", "trained on 10,000 images"),
])
def test_formatting_differences_still_match(abstract, quote):
    source = OnePaper(abstract)
    assert check_citation(Citation("2309.11495v2", quote), source).ok


class OnePaper:
    def __init__(self, abstract):
        self.paper = Paper("2309.11495v2", "Test fixture", abstract)

    def get(self, arxiv_id):
        return self.paper
