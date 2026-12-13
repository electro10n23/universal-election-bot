from __future__ import annotations

# Outside packages/libraries
from discord import Embed, Color, Interaction, Guild
from discord.ui import View, LayoutView, Container, Section, TextDisplay, ActionRow, Button, button, Modal, Label, TextInput
from aiosqlite import Connection, connect, Row
from typing import Any, NewType, cast, TypeAlias

# From within project
from system.base_classes import BaseView, Table
from system.ids import path
from json import loads, dumps

from nation_essentials.nation import Nation, NationView, NationNotFound

# Container for methods that query and modify nations within the SQLite database
class Database():
    """
    Container class for methods that query and modify tables given to each nation Discord server that
    has the Universal Election Bot added within the table Database, a table containing entires for
    all nation Discord servers which have the bot and which points to nation tables, in the SQLite
    database attached to the bot.
    """

    @classmethod
    async def gather_table(cls) -> Table:
        """
        A class method that gathers all rows from the Database table and returns them in a dictionary

        Returns:
            A Table, a dictionary with keys corresponding to column names in the Database table and a list value containing all values in column.
        """
        connection = await connect(path)
        database_table: Table = {
            "Nation ID": [],
            "Nation Name": []
        }

        async with connection.execute("SELECT * FROM Database") as cursor:
            async for row in cursor:
                nation_id: int = row[0]
                database_table["Nation ID"].append(nation_id)

                nation_name: str = row[1]
                database_table["Nation Name"].append(nation_name)

        await connection.close()

        return database_table

    # Class method that adds a nation's Discord server to the database
    @classmethod
    async def add_nation(cls, server_id: int, nation_name: str) -> None:
        """
        A class method that adds a entry for a nation server in the Database table and creates
        a new table for the nation server.

        Parameters:
            server_id(int): The ID of the server that will be added.
            nation_name(str): The name of the server given by the server owner upon bot joining server in DMs
        """
        connection = await connect(path)

        await connection.execute(f"INSERT INTO Database VALUES ({server_id}, \"{nation_name}\", '')")
        await connection.commit()

        # Election parameters will hold extra setting to customize how a election system operates in
        # a JSON string specific to each system. Status will hold a string which corresponds to a enum
        # value.

        # MAYBE: election_system holds enum value, which then leads to class for electoral system
        # Ex: gets ElectoralSystemEnum.FPTP, then creates an FPTP() object or uses a method in
        # container class FPTP()

        await connection.close()

    # Class method that gets a specific nation using the ID of the server associated with it.
    @classmethod
    async def get_nation(cls, server_id: int) -> Nation:
        """
        A class method that uses the server_id to query the Database table for the needed row, then uses
        column values of the row to make a Nation object.

        Parameters:
            server_id(int): The ID of the server being looked for.

        Returns:
            A Nation object representing the row in the Database table.
        """
        connection = await connect(path)

        cursor = await connection.execute(f"SELECT * FROM Database WHERE nation_id = {server_id}")
        row = await cursor.fetchone()

        if row != None:
            await connection.close()

            nation_id: int = row[0]
            nation_name: str = row[1]
            election_types: dict = loads(row[2])

            nation = await Nation.create(nation_id=nation_id, nation_name=nation_name, election_types=election_types)
            return nation
        else:
            raise NationNotFound(server_id)

# This modal takes in the ID of a specific server and then gives it to the .get_nation() method to get
# the desired nation.
class GetNationModal(Modal, title="Enter nation server ID"):
    inputted_id = Label(text="Server ID", component=TextInput())
    async def on_submit(self, interaction: Interaction) -> None:
        text_input = cast(TextInput, self.inputted_id.component)
        server_id = int(text_input.value)
        
        nation = await Database.get_nation(server_id=server_id)
        view = NationView(nation)
        await interaction.response.send_message(view=view, embed=view.embed)
    
# A view that shows all the nations in the database via an embed in attributes
class DatabaseView(BaseView):
    def __init__(self):
        # Usually I would add a separate int variable to move between columns, but that isnt neccessary here 
        # since there will only be 2 columns, below the mininum amount of inline fields Discord allows in an
        # embed, 3.
        self.page_number = 1
        super().__init__(embed=Embed(title="Nation Database (ONLY FOR DEVS)",
                                     description="A table of all nation servers using the Universal Election Bot", 
                                     color=Color.blue()))

    # Async version of __init__
    @classmethod
    async def create(cls):
        database_view = cls()
        await database_view.refresh_page()
        return database_view

    # When this button is pressed, the bot sends a modal for the user to answer in order to find
    # the Nation they are looking for.
    @button(label="Select Nation")
    async def select_nation(self, interaction: Interaction, button: Button):
        await interaction.response.send_modal(GetNationModal())

    # Refreshes the embed to change pages or to show changes within the table the embed is linked to.
    async def refresh_page(self):
        database_table = await Database.gather_table()

        self.embed.clear_fields()
        self.embed.add_field(name=f"Page {self.page_number}", value="", inline=False)

        page_start = 25 * (self.page_number-1)

        if len(database_table["Nation ID"]) < 25 * self.page_number:
            page_stop = len(database_table["Nation ID"])
        else:
            page_stop = 25 * self.page_number

        field_value = ""

        # Since there are only 2 columns, the entire dictionary can be iterated through and still be shown in its entirety.
        for column_name, rows in database_table.items():
            for i in range(page_start, page_stop):
                field_value += f"{rows[i]}\n"

            self.embed.add_field(name=column_name, value=field_value)
            # For other columns that convert text val into special value, add if statements to convert,
            # then append. For enums, it won't be neccessary since text is the enum value, maybe...
            # This is done by checking for specific column name.

            field_value = ""