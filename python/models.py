import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, BigInteger, ForeignKey, DateTime, LargeBinary
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship
from pgvector.sqlalchemy import Vector

Base = declarative_base()

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(UUID(as_uuid = True), primary_key = True, default=uuid.uuid4)
    name = Column(String, nullable = False)
    api_key = Column(String, unique = True, nullable = False)
    created_at = Column(DateTime(timezone = True), default = lambda: datetime.now(timezone.utc))

    assets = relationship("Asset", back_populates="organization")

class Asset(Base):
    __tablename__ = "assets"

    id = Column(UUID(as_uuid = True), primary_key = True, default = uuid.uuid4)
    org_id = Column(UUID(as_uuid = True), ForeignKey("organizations.id"), nullable = False)
    name = Column(String)
    asset_type = Column(String) #image or video
    storage_url = Column(String)
    registered_at = Column(DateTime(timezone = True), default = lambda: datetime.now(timezone.utc))

    organization = relationship("Organization", back_populates = "assets")
    fingerprint = relationship("Fingerprint", back_populates = "asset", uselist = False)

class Fingerprint(Base):
    __tablename__ = "fingerprints"

    id = Column(UUID(as_uuid = True), primary_key = True, default = uuid.uuid4)
    asset_id = Column(UUID(as_uuid = True), ForeignKey("assets.id"))


    phash = Column(BigInteger)
    dhash = Column(BigInteger)

    embedding = Column(Vector(1280))
    tmk_vector = Column(LargeBinary)
    created_at = Column(DateTime(timezone = True), default = lambda: datetime.now(timezone.utc))

    asset = relationship("Asset", back_populates = "fingerprint")