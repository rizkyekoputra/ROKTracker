import datetime

from pydantic import BaseModel, Field

from roktracker.utils.general import format_timedelta_to_HHMMSS


class AdditionalData(BaseModel):
    current_governor: int
    target_governor: int
    skipped_governors: int
    power_ok: bool | str
    kills_ok: bool | str
    reconstruction_success: bool | str
    remaining_sec: float
    current_time: datetime.datetime = datetime.datetime.now().astimezone()
    
    # City Hall verification tracking
    ch_verification_mode: bool = Field(default=False)
    ch_current_governor: int = Field(default=0)
    ch_total_governors: int = Field(default=0)
    ch_verified_count: int = Field(default=0)
    ch_last_level: int = Field(default=0)

    def eta(self) -> str:
        return format_timedelta_to_HHMMSS(
            datetime.timedelta(seconds=self.remaining_sec)
        )
