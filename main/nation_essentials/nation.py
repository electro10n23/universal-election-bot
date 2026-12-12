from __future__ import annotations

from discord import Embed, Color
from discord.ui import View

from aiosqlite import connect

from system.ids import path
from system.base_classes import BaseObject, BaseView, ObjectNotFound, Table

# This object represents a nation Discord server. It has functions which can manipulate the elections
# associated with the server in the bot's database.
class Nation(BaseObject): 
    def __init__(self, nation_id: int, nation_name: str) -> None:
        super().__init__()
        self.nation_id = nation_id
        self.nation_name = nation_name

    # Creates a nation object that actions can be done on.
    @classmethod
    async def create(cls, *, nation_id: int, nation_name: str) -> Nation:
        return cls(nation_id, nation_name)

    async def gather_elections(self): #-> Table
        connection = connect(path)
        cursor = await connection.execute(f"SELECT * FROM Elections where nation_id = {self.nation_id}")
        async for row in cursor:
            election_id = row[1]
            election_name = row[2]
            election_system = row[3]
            election_parameters = row[4] # Unsure how election_system and election_params will be structured
            run_status = row[5]
            start_date = row[6]
            end_date = row[7]

    async def add_election(self):
        pass

# A view that shows all the elections for one nation server.
class NationView(BaseView):
    def __init__(self, nation: Nation) -> None:
        embed = Embed()
        super().__init__(embed=Embed(title="Election Database (TEST)",
                                     description="A table of all nation servers using the Universal Election Bot", 
                                     color=Color.blue()))
        self.nation = nation

# Raised when a desired nation could not be found.
class NationNotFound(ObjectNotFound):
    def __init__(self, nation_id: int) -> None:
        super().__init__(msg=f"The nation with the ID {nation_id} could not be found")