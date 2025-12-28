# app/models/user.py
import datetime
from dataclasses import dataclass


@dataclass
class User:
    id: int = None
    username: str = ''
    email: str = ''
    password_hash: str = ''
    created_at: datetime.datetime = None
    updated_at: datetime.datetime = None

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }