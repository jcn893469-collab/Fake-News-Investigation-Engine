from models.classifier import FakeNewsClassifier


def test_untrained_classifier_uses_heuristic_and_does_not_crash():
    clf = FakeNewsClassifier(model_path="/tmp/does_not_exist.pkl")
    result = clf.predict("This is a perfectly ordinary sentence about the weather.")
    assert result["model_status"] == "heuristic_fallback"
    assert 0 <= result["fake_probability"] <= 1
    assert 0 <= result["real_probability"] <= 1


def test_empty_input_is_handled():
    clf = FakeNewsClassifier(model_path="/tmp/does_not_exist.pkl")
    result = clf.predict("")
    assert result["model_status"] == "empty_input"
    assert result["is_fake"] is False


def test_train_and_predict_roundtrip(tmp_path):
    clf = FakeNewsClassifier(model_path=str(tmp_path / "model.pkl"))
    texts = ["real news happened today"] * 10 + ["SHOCKING miracle cure banned by doctors"] * 10
    labels = [0] * 10 + [1] * 10
    clf.train(texts, labels)
    assert clf.is_trained

    result = clf.predict("SHOCKING miracle cure banned by doctors, click here!")
    assert result["model_status"] == "trained_model"
