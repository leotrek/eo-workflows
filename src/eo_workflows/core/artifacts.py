from datetime import datetime
from pathlib import PurePosixPath

from pydantic import Field, model_validator

from .contracts import Format, Identifier, Versioned


class Artifact(Versioned):
    id: Identifier
    type: str
    format: Format
    path: str | None = None
    uri: str | None = None
    media_type: str
    size_bytes: int = Field(ge=0)
    sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    acquisition_timestamp: datetime | None = None
    sensor: str | None = None
    crs: str | None = None
    bbox: tuple[float, float, float, float] | None = None
    raster_dimensions: tuple[int, int] | None = None
    bands: list[str] = []
    spatial_resolution: tuple[float, float] | None = None
    nodata: float | str | None = None
    confidence: dict[str, object] | None = None

    @model_validator(mode="after")
    def portable(self) -> "Artifact":
        if (self.path is None) == (self.uri is None):
            raise ValueError("provide exactly one of path or uri")
        if self.path is not None:
            p = PurePosixPath(self.path)
            if p.is_absolute() or ".." in p.parts or "\\" in self.path or ":" in self.path:
                raise ValueError("artifact paths must be portable relative paths")
        if self.bbox and (self.bbox[0] > self.bbox[2] or self.bbox[1] > self.bbox[3]):
            raise ValueError("invalid bounding box")
        if self.raster_dimensions and min(self.raster_dimensions) <= 0:
            raise ValueError("raster dimensions must be positive")
        return self


class ArtifactManifest(Versioned):
    artifacts: list[Artifact]

    @model_validator(mode="after")
    def unique(self) -> "ArtifactManifest":
        if len({a.id for a in self.artifacts}) != len(self.artifacts):
            raise ValueError("duplicate artifact identifier")
        return self
