from dataclasses import dataclass
from typing import Optional

@dataclass
class Credential:
    credential_id: Optional[str]
    name: str
    credential_type: str
    level: str
    role: str
    product: str
    status: str
    url: str

    def to_dict(self):
        return {
            "credential_id": self.credential_id,
            "name": self.name,
            "credential_type": self.credential_type,
            "level": self.level,
            "role": self.role,
            "product": self.product,
            "status": self.status,
            "url": self.url
        }
