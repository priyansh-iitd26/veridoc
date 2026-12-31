import json
from decimal import Decimal

import pytest
from pydantic import ValidationError
from docs_extractor.schemas.common import ExtractionTier, ExtractedField, FieldValidationStatus

def test_decimal_field_preserves_value_and_evidence():
    """a monetary field should preserve its value and evidence"""

    field = ExtractedField[Decimal](
        value="44.39",
        raw_text="$44.39",
        page=1,
        bbox=(0.72, 0.81, 0.91, 0.85),
        extractor_tier=ExtractionTier.TIER_1,
        extractor_name="PyMuPDF",
        extractor_version="test-version",
        confidence=0.98,
        validation_status=FieldValidationStatus.PASSED
    )

    assert field.value == Decimal("44.39")
    assert isinstance(field.value, Decimal)

    assert field.raw_text == "$44.39"
    assert field.page == 1

    assert field.bbox == (0.72, 0.81, 0.91, 0.85)

    assert field.extractor_tier == ExtractionTier.TIER_1
    assert field.confidence == 0.98


def test_value_null_when_explicitly_provided():
    field = ExtractedField[str](value=None)

    assert field.value is None


def test_value_cannot_be_omitted():
    with pytest.raises(ValidationError):
        ExtractedField[str]()


def test_new_field_defaults_to_not_checked():
    field = ExtractedField[str](value="ABC Store")

    assert (field.validation_status == FieldValidationStatus.NOT_CHECKED)


def test_generic_type_is_enforced():
    with pytest.raises(ValidationError):
        ExtractedField[int](value="not-an-integer")


def test_bbox_requires_page_number():
    with pytest.raises(ValidationError):
        ExtractedField[str](value="$44.39", bbox=(0.1, 0.1, 0.5, 0.5))


@pytest.mark.parametrize(
    "bbox",
    [
        (-0.1, 0.1, 0.5, 0.5),
        (0.1, 0.1, 1.1, 0.5),
        (0.8, 0.1, 0.2, 0.5),
        (0.1, 0.8, 0.5, 0.2),
        (0.1, 0.1, 0.1, 0.5),
        (0.1, 0.1, 0.5, 0.1)
    ]
)

def test_invalid_bounding_boxes_rejected(bbox):
    with pytest.raises(ValidationError):
        ExtractedField[str](value="ABC", page=1, bbox=bbox)


def test_invalid_page_number_rejected():
    with pytest.raises(ValidationError):
        ExtractedField[str](value="ABC", page=0)


def test_confidence_outside_range_rejected():
    with pytest.raises(ValidationError):
        ExtractedField[str](value="ABC", confidence=1.01)


def test_unexpected_properties_rejected():
    with pytest.raises(ValidationError):
        ExtractedField[str](value="ABC", confidance=0.98)


def test_assignment_validated():
    field = ExtractedField[str](value="ABC Store", confidence=0.95)

    with pytest.raises(ValidationError):
        field.confidence = 1.5


def test_json_serialization_preserves_bbox_and_decimal():
    field = ExtractedField[Decimal](value=Decimal("44.39"), page=1, bbox=(0.1, 0.2, 0.8, 0.9))

    payload = json.loads(field.model_dump_json())

    assert payload["value"] == "44.39"
    assert payload["bbox"] == [0.1, 0.2, 0.8, 0.9]
    assert payload["page"] == 1