from src.parsers.link_parser import extract_aweme_id, extract_first_url


def test_extract_first_url_from_text() -> None:
    text = "看这个 https://v.douyin.com/ABCDEFG/ 很不错"
    assert extract_first_url(text) == "https://v.douyin.com/ABCDEFG/"


def test_extract_aweme_id_from_long_link() -> None:
    text = "https://www.douyin.com/video/7489165037569471754"
    assert extract_aweme_id(text) == "7489165037569471754"


def test_extract_aweme_id_from_search_modal() -> None:
    text = "https://www.douyin.com/search/abc?modal_id=7489165037569471754"
    assert extract_aweme_id(text) == "7489165037569471754"
