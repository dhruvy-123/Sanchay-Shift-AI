from modules.knowledge import load_knowledge, retrieve_knowledge


def test_knowledge_base_loads():
    assert len(load_knowledge()) >= 5


def test_sip_query_retrieves_sip_article():
    results = retrieve_knowledge("What is an SIP monthly plan?")
    assert results
    assert any("SIP" in item["title"] for item in results)
