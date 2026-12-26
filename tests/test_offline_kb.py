from services.offline_kb import load, fallback, answer


def test_dataset_and_fallback():
    assert len(load()) >= 300
    result = fallback({"property": "Thermal conductivity", "threshold": 40, "max_density": 4})
    assert result["matches"] and all(m["value"] >= 40 for m in result["matches"])
    assert "276" in answer("What is the yield strength of Al 6061-T6?")
