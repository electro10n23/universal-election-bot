from __future__ import annotations

from discord import Embed, Color
from discord.ui import View

from aiosqlite import connect
from enum import Enum
from datetime import datetime, timedelta
from json import loads, dumps

from system.ids import path
from system.base_classes import BaseObject, BaseView, ObjectNotFound, Table

class Election(BaseObject):
    def __init__(self, 
                 election_id: int, 
                 election_name: str,
                 run_status: RunStatus,
                 num_of_days: int): 
        self.election_id = election_id
        self.election_name = election_name
        self.run_status = run_status

# Represents an election that uses First-Past-the-Post
class FPTP_Election(Election):
    def __init__(self):
        pass

class ElectoralSystem(Enum):
    FPTP = FPTP_Election

class RunStatus(Enum):
    NOT_RUN = "Not started"
    RUNNING = "Running"
    HAS_RUN = "Already completed"