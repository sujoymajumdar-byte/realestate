import re

from pydantic import BaseModel, EmailStr, Field, field_validator

PHONE_RE = re.compile(r"^[0-9+()\-.\s]{7,20}$")

INTEREST_OPTIONS = {"buying", "selling", "valuation", "investment", "general"}
PROPERTY_TYPE_OPTIONS = {"Single Family", "Condo / Townhouse", "Multi-Family", "Land", ""}


class ValidationErrors(Exception):
    def __init__(self, errors: dict[str, str]):
        self.errors = errors
        super().__init__("; ".join(errors.values()))


def _clean_phone(value: str) -> str:
    value = (value or "").strip()
    if value and not PHONE_RE.match(value):
        raise ValueError("Enter a valid phone number.")
    return value


class ContactLeadForm(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    phone: str = ""
    interest: str = "general"
    message: str = Field(min_length=5, max_length=2000)

    @field_validator("name", "message")
    @classmethod
    def _strip(cls, v: str) -> str:
        return v.strip()

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return _clean_phone(v)

    @field_validator("interest")
    @classmethod
    def _interest(cls, v: str) -> str:
        return v if v in INTEREST_OPTIONS else "general"


class ValuationLeadForm(BaseModel):
    address: str = Field(min_length=5, max_length=200)
    bedrooms: str = ""
    bathrooms: str = ""
    property_type: str = ""
    sqft: str = ""
    name: str = Field(min_length=2, max_length=100)
    phone: str = ""
    email: EmailStr
    notes: str = Field(default="", max_length=2000)

    @field_validator("address", "name", "notes")
    @classmethod
    def _strip(cls, v: str) -> str:
        return v.strip()

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return _clean_phone(v)


class NewsletterLeadForm(BaseModel):
    email: EmailStr


def pydantic_errors_to_dict(exc) -> dict[str, str]:
    """Flatten a pydantic ValidationError into {field: human message}."""
    out: dict[str, str] = {}
    for err in exc.errors():
        field = str(err["loc"][0]) if err["loc"] else "form"
        msg = err["msg"]
        # Pydantic prefixes custom ValueError messages with "Value error, "
        msg = msg.removeprefix("Value error, ")
        out[field] = msg
    return out
