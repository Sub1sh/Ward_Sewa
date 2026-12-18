
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    CheckConstraint,
    Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


# ==========================================
# MUNICIPALITY MODEL
# ==========================================

class Municipality(Base):
    __tablename__ = "municipalities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)

    # Relationships
    wards = relationship("Ward", back_populates="municipality")
    users = relationship("User", back_populates="municipality")
    services = relationship("Service", back_populates="municipality")
    notices = relationship("Notice", back_populates="municipality")


# ==========================================
# WARD MODEL
# ==========================================

class Ward(Base):
    __tablename__ = "wards"

    __table_args__ = (
        UniqueConstraint(
            "municipality_id",
            "ward_number",
            name="uq_ward_number_per_municipality"
        ),
        CheckConstraint("ward_number > 0", name="check_ward_number"),
    )

    id = Column(Integer, primary_key=True, index=True)

    municipality_id = Column(
        Integer,
        ForeignKey("municipalities.id"),
        nullable=False,
        index=True
    )

    ward_number = Column(Integer, nullable=False)
    name = Column(String(150), nullable=False)

    # Relationships
    municipality = relationship("Municipality", back_populates="wards")
    users = relationship("User", back_populates="ward")
    services = relationship("Service", back_populates="ward")
    notices = relationship("Notice", back_populates="ward")


# ==========================================
# USER MODEL
# ==========================================

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(150), nullable=False)

    email = Column(
        String(180),
        unique=True,
        index=True,
        nullable=False
    )

    # Store password hashes only, never plain passwords.
    password_hash = Column(String(255), nullable=True)

    role = Column(
        String(40),
        nullable=False,
        default="citizen"
    )

    municipality_id = Column(
        Integer,
        ForeignKey("municipalities.id"),
        nullable=True,
        index=True
    )

    ward_id = Column(
        Integer,
        ForeignKey("wards.id"),
        nullable=True,
        index=True
    )

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # Relationships
    municipality = relationship("Municipality", back_populates="users")
    ward = relationship("Ward", back_populates="users")


# ==========================================
# SERVICE MODEL
# ==========================================

class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)

    municipality_id = Column(
        Integer,
        ForeignKey("municipalities.id"),
        nullable=False,
        index=True
    )

    ward_id = Column(
        Integer,
        ForeignKey("wards.id"),
        nullable=True,
        index=True
    )

    title = Column(String(180), nullable=False)
    description = Column(Text, nullable=False)

    required_documents = Column(Text, nullable=True)
    fee = Column(String(100), nullable=True)
    source = Column(String(300), nullable=True)

    verified = Column(Boolean, default=False, nullable=False)

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    # Relationships
    municipality = relationship("Municipality", back_populates="services")
    ward = relationship("Ward", back_populates="services")


# ==========================================
# NOTICE MODEL
# ==========================================

class Notice(Base):
    __tablename__ = "notices"

    id = Column(Integer, primary_key=True, index=True)

    municipality_id = Column(
        Integer,
        ForeignKey("municipalities.id"),
        nullable=False,
        index=True
    )

    ward_id = Column(
        Integer,
        ForeignKey("wards.id"),
        nullable=True,
        index=True
    )

    title = Column(String(180), nullable=False)
    body = Column(Text, nullable=False)

    published = Column(Boolean, default=False, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # Relationships
    municipality = relationship("Municipality", back_populates="notices")
    ward = relationship("Ward", back_populates="notices")
