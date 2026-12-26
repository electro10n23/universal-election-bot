from __future__ import annotations

from discord import Embed, Color
from discord.ui import View

from aiosqlite import connect
from json import loads, dumps
from datetime import datetime

from system.ids import path, date_format
from system.base_classes import BaseObject, BaseView, ObjectNotFound, Table

# This object represents a nation Discord server. It has functions which can manipulate the elections
# associated with the server in the bot's database.
class Nation(BaseObject): 
    """
    A Nation object represents one nation Discord server that uses the Universal Election Bot in the
    bot's SQLite database.

    Attributes:
        nation_id(int): The ID of the Discord server, which comes from Discord itself.
        nation_name(str): The given name of the nation.
        election_types(dict[str, dict[str, str]]): A dictionary which contains all of the election types native to the server.
    """
    def __init__(self, nation_id: int, nation_name: str, election_types: dict[str, dict[str, str]]) -> None:
        super().__init__()
        self.nation_id = nation_id
        self.nation_name = nation_name
        self.election_types = election_types

    # Creates a nation object that actions can be done on. Async version of __init__()
    @classmethod
    async def create(cls, *, nation_id: int, nation_name: str, election_types: dict[str, dict[str, str]]) -> Nation:
        return cls(nation_id, nation_name, election_types)

    # Gathers all of the elections 
    async def gather_elections(self): #-> Table
        nation_table: Table = {
                    "Election ID": [],
                    "Election Name": [],
                    "Electoral System": [],
                    "Actual Electoral System": [],
                    "Run Status": [],
                    "Start Date": [],
                    "End Date": []
                }
        
        connection = connect(path)
        cursor = await connection.execute(f"SELECT * FROM Elections where nation_id = {self.nation_id}")
        
        async for row in cursor:
            election_id: int = row[0]
            nation_table["Election ID"].append(election_id)

            election_name: str = row[1]
            nation_table["Election Name"].append(election_name)

            election_system: str = row[2]
            nation_table["Electoral System"].append(election_system)

            actual_type: str = loads(row[3])["actual_type"] # Election parameters contains the settings for one type in the election types column in nation's entry.
            nation_table["Actual Electoral System"].append(actual_type)
            
            run_status: str = row[4]
            nation_table["Run Status"].append(run_status)

            start_date: str = row[5]
            nation_table["Start Date"].append(start_date)

            end_date: str = row[6]
            nation_table["End Date"].append(end_date)

        await connection.close()
        return nation_table

    async def get_attribute(self, attribute_name: str):
        pass

    async def add_election_type(self):
        pass

    async def edit_election_type(self):
            pass

    async def remove_election_type(self):
        pass

    async def add_election(self, inputted_type: str):
        for election_type in self.election_types.keys():
            if inputted_type == election_type:
                actual_type = self.election_types[election_type]["actual_type"]

# A view that shows all the elections for one nation server.
class NationView(BaseView):
    def __init__(self, nation: Nation) -> None:
        embed = Embed(title="Election Database",
                      description=f"A table of all elections in the nation {nation.nation_name}", 
                      color=Color.blue())
        super().__init__(embed=embed)
        self.nation = nation
        self.page_number = 1
        self.column_section_num = 1

    async def refresh_page(self):
        nation_table = await self.nation.gather_elections()

        self.embed.clear_fields()
        self.embed.add_field(name=f"Page {self.page_number}", value="", inline=False)

        page_start = 25 * (self.page_number-1)

        if len(nation_table["nation_id"]) < 25 * self.page_number:
            page_stop = len(nation_table["nation_id"])
        else:
            page_stop = 25 * self.page_number

        column_section_start = 3 * (self.page_number-1)
        
        if len(nation_table["nation_id"]) < 3 * self.page_number:
            column_section_stop = len(nation_table["Election ID"])
        else:
            column_section_stop = 3 * self.page_number

        field_value = ""

        for i in range(column_section_start, column_section_stop):
            column_name = list(nation_table.keys())[i]
            rows = nation_table[column_name]
            for j in range(page_start, page_stop):
                field_value += f"{rows[j]}\n"

            self.embed.add_field(name=column_name, value=field_value)
            # For other columns that convert text val into special value, add if statements to convert,
            # then append. For enums, it won't be neccessary since text is the enum value, maybe...
            # This is done by checking for specific column name.

            field_value = ""

# Raised when a desired nation could not be found.
class NationNotFound(ObjectNotFound):
    def __init__(self, nation_id: int) -> None:
        super().__init__(msg=f"The nation with the ID {nation_id} could not be found")
