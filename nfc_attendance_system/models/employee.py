from dataclasses import dataclass


@dataclass
class Employee:
    uid: str
    name: str
    hourly_rate: float
    expected_start_time: str

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            uid=str(data.get("uid", "")),
            name=str(data.get("name", "")),
            hourly_rate=float(data.get("hourly_rate", 0.0)),
            expected_start_time=str(data.get("expected_start_time", "")),
        )

    def to_dict(self) -> dict:
        return {
            "uid": self.uid,
            "name": self.name,
            "hourly_rate": self.hourly_rate,
            "expected_start_time": self.expected_start_time,
        }
