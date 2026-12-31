from __future__ import annotations

from enum import Enum
from typing import Annotated, Generic, Self, TypeVar
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

T = TypeVar("T")

# each coordinate is normalized [0,1]
Coordinate = Annotated[float, Field(ge=0.0, le=1.0, allow_inf_nan=False)]

# [x0, y0, x1, y1]
NormalizedBBox = tuple[Coordinate, Coordinate, Coordinate, Coordinate]

class ExtractionTier(str, Enum):
    """extraction tier responsible for extracting a field"""
    
    TIER_1 = "tier_1"
    TIER_2 = "tier_2"
    TIER_3 = "tier_3"

class FieldValidationStatus(str, Enum):
    """outcome of deterministic field-level validation"""

    NOT_CHECKED = "not_checked"
    PASSED = "passed"
    FAILED = "failed"

class ExtractedField(BaseModel, Generic[T]):
    """generic container for an extracted value and its grounding/provenance.
    T represents the normalized python type of the extracted value"""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)
    value: T | None

    raw_text: str | None = Field(
        default=None,
        description="verbatim text observed in the source document"
    )

    page: int | None = Field(
        default=None,
        ge=1,
        description="1-indexed page number containing the evidence"
    )

    bbox: NormalizedBBox | None = Field(
        default=None,
        description=(
            "Normalized page-relative bounding box "
            "[x0, y0, x1, y1], with coordinates in [0,1]"
        )
    )

    extractor_tier: ExtractionTier | None = None
    extractor_name: str | None = None
    extractor_version: str | None = None
    model_version: str | None = None

    # confidence score calculated using objective signals, not LLM's self-reported confidence
    confidence: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        allow_inf_nan=False,
        description=(
            "Optional system-computed confidence score "
            "between 0 and 1"
        )
    )

    validation_status: FieldValidationStatus = (
        FieldValidationStatus.NOT_CHECKED
    )

    @field_validator("bbox")
    @classmethod
    def validate_bbox_dimensions(cls, bbox: NormalizedBBox | None) -> NormalizedBBox | None:
        """ensuring that the bounding box has +ve width and height"""

        if bbox is None:
            return None

        x0, y0, x1, y1 = bbox

        if x0 >= x1:
            raise ValueError("Bounding box must have x0 < x1")

        if y0 >= y1:
            raise ValueError("Bounding box must have y0 < y1")

        return bbox

    @model_validator(mode="after")
    def validate_provenance(self) -> Self:
        """validating relationships between provenance properties"""

        if self.bbox is not None and self.page is None:
            raise ValueError("A page number is required when bounding box is provided")

        return self
