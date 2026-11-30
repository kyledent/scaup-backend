from dataclasses import dataclass
from typing import Any, List, Optional

from pydantic import AliasChoices, AliasPath, BaseModel, Field, model_validator

from ..models.inner_db.tables import Sample
from ..utils.models import BaseExternal, BaseModelWithNameValidator

STRATEGY_OPTION_MAP = {"Better Than": "all", "Best N": "best", "None": None}

# Grid fields from the sample form, in the order they are written to BLSample.support
GRID_SUPPORT_FIELDS = ("supportMaterial", "foil", "mesh", "hole")
SUPPORT_MAX_LENGTH = 255


def build_support(details: dict[str, Any]) -> str | None:
    """Join a grid's material, foil, mesh and hole size into one line for
    BLSample.support, e.g. 'Quantifoil gold, Holey carbon, 300 mesh, R 1.2/1.3'"""
    if "film" in details and "supportMaterial" not in details:
        # Before October 2024 the form saved the material as 'foil' and the foil as 'film'
        details = {**details, "supportMaterial": details.get("foil"), "foil": details.get("film")}

    parts = []
    for key in GRID_SUPPORT_FIELDS:
        value = details.get(key)
        if value is None or value == "":
            continue
        parts.append(f"{value} mesh" if key == "mesh" else str(value))
    return ", ".join(parts)[:SUPPORT_MAX_LENGTH] or None


@dataclass(slots=True)
class InnerAlias(AliasChoices):
    def __init__(self, column: str) -> None:
        self.choices = [column, AliasPath("Sample", column)]


class BaseSample(BaseModelWithNameValidator):
    containerId: Optional[int] = Field(None, validation_alias=InnerAlias("containerId"))
    location: Optional[int] = Field(None, validation_alias=InnerAlias("location"))
    subLocation: Optional[int] = Field(None, validation_alias=InnerAlias("subLocation"))
    details: Optional[dict[str, Any]] = Field(None, validation_alias=InnerAlias("details"))
    comments: Optional[str] = Field(None, validation_alias=InnerAlias("comments"))
    name: Optional[str] = Field(
        default=None,
        description=("Sample name, if not provided, the provided protein's name followed by the sample index is used"),
        validation_alias=InnerAlias("name"),
        max_length=45,  # Because of ISPyB
    )


class SampleIn(BaseSample):
    proteinId: int
    type: Optional[str] = None
    copies: int = 1
    parents: Optional[List[int]] = None


class OptionalSample(BaseSample):
    proteinId: Optional[int] = None
    type: Optional[str] = None
    shipmentId: Optional[int] = None


class SampleOut(BaseSample):
    id: int = Field(validation_alias=AliasChoices("sampleId", "id", AliasPath("Sample", "id")))
    shipmentId: int | None = Field(default=None, validation_alias=InnerAlias("shipmentId"))
    proteinId: int = Field(validation_alias=InnerAlias("proteinId"))
    containerName: Optional[str] = None
    type: str = Field(validation_alias=InnerAlias("type"))
    dataCollectionGroupId: Optional[int] = None
    parentShipmentName: Optional[str] = None
    isInternal: Optional[bool] = None
    originSamples: Optional[List["SampleOut"]] = Field(
        default=None, validation_alias=AliasPath("Sample", "originSamples")
    )
    derivedSamples: Optional[List["SampleOut"]] = Field(
        default=None, validation_alias=AliasPath("Sample", "derivedSamples")
    )
    externalId: Optional[int] = Field(default=None, validation_alias=InnerAlias("externalId"))
    ancestorContainerId: Optional[int] = None
    ancestorContainerName: Optional[str] = None
    ancestorLocation: Optional[int] = None


class SampleExternal(BaseExternal):
    """Inner DB to ISPyB conversion model"""

    subLocation: Optional[int]
    location: Optional[int]
    name: str
    support: Optional[str] = None
    crystal: dict | None = None
    diffractionPlan: dict | None = None

    @model_validator(mode="before")
    @classmethod
    def build_diffraction_plan_and_crystal(cls, data: Sample) -> Any:
        details = data.details or {}
        support = build_support(details)
        is_mx = "anomalous" in details

        if not is_mx and support is None:
            return data

        new_data = SampleOut.model_validate(data, from_attributes=True).model_dump()
        new_data["support"] = support

        if not is_mx:
            return new_data

        # This is an MX sample - we need to populate crystals and diffraction plans
        def clean(key: str) -> Any:
            v = details.get(key)
            return None if v == "" else v

        new_data["crystal"] = {
            "spaceGroup": clean("spacegroup"),
            "name": data.name,
            "cellA": clean("unitCell_a"),
            "cellB": clean("unitCell_b"),
            "cellC": clean("unitCell_c"),
            "cellAlpha": clean("unitCell_alpha"),
            "cellBeta": clean("unitCell_beta"),
            "cellGamma": clean("unitCell_gamma"),
            "proteinId": data.proteinId,
        }

        new_data["diffractionPlan"] = {
            "name": data.name,
            "anomalousScatterer": clean("anomalous"),
            "comments": clean("comment"),
            "energy": clean("energy"),
            "experimentKind": clean("experimentKind"),
            "userPath": clean("userPath"),
            "minimalResolution": clean("minimumResolution"),
            "requiredResolution": clean("requiredResolution"),
            "strategyOption": {
                "sample_group": clean("sampleGroup"),
                "screen": STRATEGY_OPTION_MAP.get(clean("screeningMethod"), None),
                "collect_samples": (int(clean("numberToCollect")) if clean("numberToCollect") else None),
            },
        }
        return new_data


class SublocationAssignment(BaseModel):
    subLocation: int
    dataCollectionGroupId: int
