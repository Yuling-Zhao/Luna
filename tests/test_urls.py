from lrz_docs.urls import is_external_link, is_lrz_doc_url, normalize_url, page_id_from_url


def test_normalize_relative_lrz_url():
    base = "https://doku.lrz.de/linux-cluster-10745672.html"
    assert normalize_url("/access-and-login-to-the-linux-cluster-10745974.html", base) == (
        "https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html"
    )


def test_lrz_doc_scope_and_external_links():
    assert is_lrz_doc_url("https://doku.lrz.de/linux-cluster-10745672.html")
    assert is_lrz_doc_url("https://DOKU.LRZ.DE/linux-cluster-10745672.html")
    assert is_lrz_doc_url("https://doku.lrz.de:443/linux-cluster-10745672.html")
    assert not is_lrz_doc_url("https://servicedesk.lrz.de/")
    assert is_external_link("https://servicedesk.lrz.de/")
    assert not is_external_link("https://doku.lrz.de:443/linux-cluster-10745672.html")
    assert not is_external_link("https://doku.lrz.de/linux-cluster-10745672.html")


def test_page_id_from_url():
    assert page_id_from_url("https://doku.lrz.de/linux-cluster-10745672.html") == "linux-cluster-10745672"
