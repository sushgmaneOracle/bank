from rie.extractors import extract_apis, extract_database_references

def test_extract_api_mapping():
    text = '@PostMapping("/customers")\\npublic void create() {}'
    result = extract_apis("CustomerController.java", text)
    assert result[0]["annotation"] == "PostMapping"
    assert result[0]["route"] == "/customers"

def test_extract_table():
    text = '@Entity @Table(name = "CUSTOMER") class Customer {}'
    result = extract_database_references("Customer.java", text)
    assert any(x["name"] == "CUSTOMER" for x in result)
