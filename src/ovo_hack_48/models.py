from enum import Enum
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ReplyIntent(str, Enum):
    ACCEPT = "accept"
    REJECT = "reject"
    COUNTEROFFER = "counteroffer"
    QUESTION = "question"


class CreatorReply(BaseModel):
    model_config = ConfigDict(extra="forbid")

    intent: ReplyIntent
    proposed_rate: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, pattern=r"^[A-Z]{3}$")
    reasoning: str = Field(min_length=1)