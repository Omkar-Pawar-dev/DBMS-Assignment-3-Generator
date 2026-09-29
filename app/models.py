import enum
import datetime
from sqlalchemy import Column, Integer, String, Enum, DateTime, JSON, ForeignKey, Float, LargeBinary
from sqlalchemy.orm import relationship
from app.database import Base


class RoleEnum(str, enum.Enum):
    admin = "admin"
    user = "user"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(RoleEnum), default=RoleEnum.user, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))

    histories = relationship("GenerationHistory", back_populates="user")
    payments = relationship("Payment", back_populates="user")


class Domain(Base):
    __tablename__ = "domains"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    display_name = Column(String, nullable=False)
    schema_json = Column(JSON, nullable=False)

    histories = relationship("GenerationHistory", back_populates="domain")


class GenerationHistory(Base):
    __tablename__ = "generation_histories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    domain_id = Column(Integer, ForeignKey("domains.id"), nullable=True)
    domain_key = Column(String, nullable=False)
    student_name = Column(String, nullable=False)
    roll_number = Column(String, nullable=False)
    student_class = Column(String, nullable=False)
    num_tables = Column(Integer, nullable=False)
    num_rows = Column(Integer, nullable=False)
    filename = Column(String, nullable=False)
    file_data = Column(LargeBinary, nullable=True)
    payment_id = Column(Integer, ForeignKey("payments.id"), nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))
    status = Column(String, default="completed")

    user = relationship("User", back_populates="histories")
    domain = relationship("Domain", back_populates="histories")
    payment = relationship("Payment", back_populates="generation")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="INR")
    razorpay_order_id = Column(String, nullable=True)
    razorpay_payment_id = Column(String, nullable=True)
    razorpay_signature = Column(String, nullable=True)
    status = Column(String, default="created")  # created, paid, failed
    timestamp = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))

    user = relationship("User", back_populates="payments")
    generation = relationship("GenerationHistory", back_populates="payment", uselist=False)
