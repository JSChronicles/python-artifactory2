"""
Definition of all artifact models.
"""

from __future__ import annotations

import hashlib
from datetime import datetime
from pathlib import Path
from typing import Callable, Literal

from pydantic import BaseModel


class Checksums(BaseModel):
    """Models a checksum."""

    sha1: str
    md5: str
    sha256: str

    @staticmethod
    def get_hasher(func: Callable[..., hashlib._Hash]) -> hashlib._Hash:
        """Create a checksum hasher that remains usable in FIPS environments."""
        # In Python 3.9+, some hash algorithms (like md5, sha1, sha256) may be disabled in FIPS-compliant systems
        # unless 'usedforsecurity=False' is specified. This flag allows the hash function to be used for non-security
        # purposes such as checksums, even in FIPS environments.
        try:
            return func(usedforsecurity=False)
        except TypeError:
            return func()

    @classmethod
    def generate(cls, file_: Path) -> Checksums:
        """Calculate all supported checksums for a local file."""
        block_size: int = 65536
        mapping = {"md5": hashlib.md5, "sha1": hashlib.sha1, "sha256": hashlib.sha256}
        results: dict[str, str] = {}

        for algorithm, hashing_function in mapping.items():
            hasher = cls.get_hasher(hashing_function)
            with file_.absolute().open("rb") as fd:
                buf = fd.read(block_size)
                while len(buf) > 0:
                    hasher.update(buf)
                    buf = fd.read(block_size)
            results[algorithm] = hasher.hexdigest()

        return cls(**results)


class OriginalChecksums(BaseModel):
    """Models original checksums."""

    sha256: str | None = None
    sha1: str | None = None
    md5: str | None = None


class Child(BaseModel):
    """Models a child folder."""

    uri: str
    folder: bool


class ArtifactPropertiesResponse(BaseModel):
    """Models an artifact properties response."""

    uri: str
    properties: dict[str, list[str]]


class ArtifactInfoResponseBase(BaseModel):
    """The base information available for both file and folder"""

    repo: str
    path: str
    created: datetime | None = None
    createdBy: str | None = None
    lastModified: datetime | None = None
    modifiedBy: str | None = None
    lastUpdated: datetime | None = None
    uri: str


class ArtifactFolderInfoResponse(ArtifactInfoResponseBase):
    """Models an artifact folder info response."""

    children: list[Child]


class ArtifactFileInfoResponse(ArtifactInfoResponseBase):
    """Models an artifact file info response."""

    downloadUri: str | None = None
    remoteUrl: str | None = None
    mimeType: str | None = None
    size: int | None = None
    checksums: Checksums | None = None
    originalChecksums: OriginalChecksums | None = None


class ArtifactListEntryResponse(BaseModel):
    """Base model for an entry in an artifact list response."""

    uri: str
    size: int
    lastModified: datetime
    folder: bool


class ArtifactListFolderResponse(ArtifactListEntryResponse):
    """Models a folder in an artifact list response."""

    folder: Literal[True]


class ArtifactListFileResponse(ArtifactListEntryResponse):
    """Models a file in an artifact list response."""

    folder: Literal[False]
    sha1: str | None = None
    sha2: str | None = None


class ArtifactListResponse(BaseModel):
    """Models an artifact list response."""

    uri: str
    created: datetime
    files: list[ArtifactListFileResponse | ArtifactListFolderResponse]


class ArtifactStatsResponse(BaseModel):
    """Models an artifact statistics response."""

    uri: str
    downloadCount: int
    lastDownloaded: int
    lastDownloadedBy: str | None = None
    remoteDownloadCount: int
    remoteLastDownloaded: int


ArtifactInfoResponse = ArtifactFolderInfoResponse | ArtifactFileInfoResponse


class CopyMoveMessage(BaseModel):
    """Models one server message from a copy or move operation."""

    level: str
    message: str


class CopyMoveResult(BaseModel):
    """Models the server result from a copy or move operation."""

    messages: list[CopyMoveMessage]
