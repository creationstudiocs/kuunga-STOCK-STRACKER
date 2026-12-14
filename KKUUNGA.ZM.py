# ---
# jupyter:
#   jupytext:
#     cell_metadata_filter: -all
#     custom_cell_magics: kql
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.11.2
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %%
from collections import defaultdict
from pathlib import Path
import sqlite3

# %%
import streamlit as st
import altair as alt
import pandas as pd


# %%
# Set the title and favicon that appear in the Browser's tab bar.
st.set_page_config(
    page_title="Inventory tracker",
    page_icon=":shopping_bags:",  # This is an emoji shortcode. Could be a URL too.
)


# %% [markdown]
# -----------------------------------------------------------------------------
# Declare some useful functions.


# %%
def connect_db():
    """Connects to the SQLite database."""

    DB_FILENAME = Path(__file__).parent / "kuunga_inventory.db"
    db_already_exists = DB_FILENAME.exists()

    conn = sqlite3.connect(
        DB_FILENAME,
        check_same_thread=False
    )

    db_was_just_created = not db_already_exists

    return conn, db_was_just_created


# %%
def initialize_data(conn):
    """Initializes the inventory table with some data."""
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            PRODUCT TEXT,
            PRICE REAL,
            UNITS SOLD INTEGER,
            UNITS LEFT INTEGER,
            COST PRICE REAL,
            BREAK EVEN INTEGER,
            description TEXT
        )
        """
    )

    cursor.execute(
        """
        INSERT INTO inventory
            (PRODUCT, PRICE, UNITS SOLD, UNITS LEFT, COST PRICE, BREAK EVEN, description)
        VALUES
            -- PREMIER LEAGUE
            ('LIVERPOOL (HOME)', 250.00, 115, 15, 125.00, 16, 'Hydrating bottled water'),
            ('LIVERPOOL (AWAY)', 250.00, 115, 15, 125.00, 16, 'Hydrating bottled water'),
            ('LIVERPOOL (THIRD KIT)', 250.00, 115, 15, 125.00, 16, 'Hydrating bottled water'),
            ('ARSENAL (HOME)', 250.00, 93, 8, 125.00, 10, 'Carbonated soft drink'),
            ('ARSENAL (AWAY)', 250.00, 93, 8, 125.00, 10, 'Carbonated soft drink'),
            ('ARSENAL (THIRD KIT)', 250.00, 93, 8, 125.00, 10, 'Carbonated soft drink'),
            ('MANCHESTER CITY (HOME)', 250.00, 12, 18, 125.00, 8, 'High-caffeine energy drink'),
            ('MANCHESTER CITY (AWAY)', 250.00, 12, 18, 125.00, 8, 'High-caffeine energy drink'),
            ('MANCHESTER CITY (THIRD KIT)', 250.00, 12, 18, 125.00, 8, 'High-caffeine energy drink'),
            ('MANCHESTER UNITED (HOME)', 250.00, 11, 14, 125.00, 5, 'Freshly brewed hot coffee'),
            ('MANCHESTER UNITED (AWAY)', 250.00, 11, 14, 125.00, 5, 'Freshly brewed hot coffee'),
            ('MANCHESTER UNITED (THIRD KIT)', 250.00, 11, 14, 125.00, 5, 'Freshly brewed hot coffee'),
            ('CHELSEA (HOME)', 250.00, 11, 9, 125.00, 5, 'Fruit juice blend'),
            ('CHELSEA (AWAY)', 250.00, 11, 9, 125.00, 5, 'Fruit juice blend'),
            ('CHELSEA (THIRD KIT)', 250.00, 11, 9, 125.00, 5, 'Fruit juice blend'),

            -- laliga
            ('BARCELONA (HOME)', 250.00, 34, 16, 125.00, 10, 'Salted and crispy potato chips'),
            ('BARCELONA (AWAY)', 250.00, 34, 16, 125.00, 10, 'Salted and crispy potato chips'),
            ('BARCELONA (THIRD KIT)', 250.00, 34, 16, 125.00, 10, 'Salted and crispy potato chips'),
            ('REAL MADRID (HOME)', 250.00, 6, 19, 125.00, 15, 'Chocolate and candy bar'),
            ('REAL MADRID (AWAY)', 250.00, 6, 19, 125.00, 15, 'Chocolate and candy bar'),
            ('REAL MADRID (THIRD KIT)', 250.00, 6, 19, 125.00, 15, 'Chocolate and candy bar'),
            ('ATLETICO MADRID (HOME)', 250.00, 3, 12, 125.00, 8, 'Healthy and nutritious granola bar'),
            ('ATLETICO MADRID (AWAY)', 250.00, 3, 12, 125.00, 8, 'Healthy and nutritious granola bar'),
            ('ATLETICO MADRID (THIRD KIT)', 250.00, 3, 12, 125.00, 8, 'Healthy and nutritious granola bar'),
        

            -- BUNDESLIGA
            ('BAYER MUNICH (HOME)', 250.00, 1, 9, 125.00, 5, 'Minty toothpaste for oral hygiene'),
            ('BAYER MUNICH (AWAY)', 250.00, 1, 9, 125.00, 5, 'Minty toothpaste for oral hygiene'),
            ('BAYER MUNICH (THIRD KIT)', 250.00, 1, 9, 125.00, 5, 'Minty toothpaste for oral hygiene'),
            ('DORTMUND (HOME)', 250.00, 2, 13, 125.00, 8, 'Small sanitizer bottle for on-the-go'),
            ('DORTMUND (AWAY)', 250.00, 2, 13, 125.00, 8, 'Small sanitizer bottle for on-the-go'),
            ('DORTMUND (THIRD KIT)', 250.00, 2, 13, 125.00, 8, 'Small sanitizer bottle for on-the-go'),
            

            -- LIGUE 1
            ('PSG (HOME)', 250.00, 1, 5, 125.00, 3, 'Pack of 4 AA batteries'),
            ('PSG (AWAY)', 250.00, 1, 5, 125.00, 3, 'Pack of 4 AA batteries'),
            ('PSG (THIRD KIT)', 250.00, 1, 5, 125.00, 3, 'Pack of 4 AA batteries'),
            ('LYON (HOME)', 250.00, 2, 7, 125.00, 4, 'LED flashlight for emergencies'),
            ('LYON (AWAY)', 250.00, 2, 7, 125.00, 4, 'LED flashlight for emergencies'),
            ('LYON (THIRD KIT)', 250.00, 2, 7, 125.00, 4, 'LED flashlight for emergencies'),
        

            -- SERIE A
            ('JUVENTUS (HOME)', 250.00, 17, 20, 125.00, 10, 'Assorted lottery tickets'),
            ('JUVENTUS (AWAY)', 250.00, 17, 20, 125.00, 10, 'Assorted lottery tickets'),
            ('JUVENTUS (THIRD KIT)', 250.00, 17, 20, 125.00, 10, 'Assorted lottery tickets'),
            ('INTER (HOME)', 250.00, 22, 20, 125.00, 5, 'Daily newspaper'),
            ('INTER (AWAY)', 250.00, 22, 20, 125.00, 5, 'Daily newspaper'),
            ('INTER (THIRD KIT)', 250.00, 22, 20, 125.00, 5, 'Daily newspaper')

        """
    )
    conn.commit()


# %%
def load_data(conn):
    """Loads the inventory data from the database."""
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM inventory")
        data = cursor.fetchall()
    except:
        return None

    df = pd.DataFrame(
        data,
        columns=[
            "id",
            "PRODUCT",
            "PRICE",
            "UNITS SOLD",
            "UNITS LEFT",
            "COST PRICE",
            "BREAK EVEN",
            "description",
        ],
    )

    return df


# %%
def update_data(conn, df, changes):
    """Updates the inventory data in the database."""
    cursor = conn.cursor()

    if changes["edited_rows"]:
        deltas = st.session_state.inventory_table["edited_rows"]
        rows = []

        for i, delta in deltas.items():
            row_dict = df.iloc[i].to_dict()
            row_dict.update(delta)
            rows.append(row_dict)

        cursor.executemany(
            """
            UPDATE inventory
            SET
                PRODUCT = :PRODUCT,
                PRICE = :PRICE,
                UNITS SOLD = :UNITS SOLD,
                UNITS LEFT = :UNITS LEFT,
                COST PRICE = :COST PRICE,
                BREAK EVEN = :BREAK EVEN,
                description = :description
            WHERE id = :id
            """,
            rows,
        )

    if changes["added_rows"]:
        cursor.executemany(
            """
            INSERT INTO inventory
                (id, PRODUCT, PRICE, UNITS SOLD, UNITS LEFT, COST PRICE, BREAK EVEN, description)
            VALUES
                (:id, :PRODUCT, :PRICE, :UNITS SOLD, :UNITS LEFT, :COST PRICE, :BREAK EVEN, :description)
            """,
            (defaultdict(lambda: None, row) for row in changes["added_rows"]),
        )

    if changes["deleted_rows"]:
        cursor.executemany(
            "DELETE FROM inventory WHERE id = :id",
            ({"id": int(df.loc[i, "id"])} for i in changes["deleted_rows"]),
        )

    conn.commit()


# %% [markdown]
# -----------------------------------------------------------------------------
# Draw the actual page, starting with the inventory table.

# %%
# Set the title that appears at the top of the page.
"""
# KUUNGA INVENTORY TRACKER

**Welcome to the inventory tracker!**
This page reads and writes directly from/to our inventory database.
"""

# %%
st.info(
    """
    Use the table below to add, remove, and edit items.
    And don't forget to commit your changes when you're done.
    """
)

# %%
# Connect to database and create table if needed
conn, db_was_just_created = connect_db()

# %%
# Initialize data.
if db_was_just_created:
    initialize_data(conn)
    st.toast("Database initialized with some sample data.")

# %%
# Load data from database
df = load_data(conn)

# %%
# Display data with editable table
edited_df = st.data_editor(
    df,
    disabled=["id"],  # Don't allow editing the 'id' column.
    num_rows="dynamic",  # Allow appending/deleting rows.
    column_config={
        # Show dollar sign before price columns.
        "PRICE": st.column_config.NumberColumn(format="$%.2f"),
        "COST PRICE": st.column_config.NumberColumn(format="$%.2f"),
    },
    key="inventory_table",
)

# %%
has_uncommitted_changes = any(len(v) for v in st.session_state.inventory_table.values())

# %%
st.button(
    "Commit changes",
    type="primary",
    disabled=not has_uncommitted_changes,
    # Update data in database
    on_click=update_data,
    args=(conn, df, st.session_state.inventory_table),
)


# %% [markdown]
# -----------------------------------------------------------------------------
# Now some cool charts

# %%
# Add some space
""
""
""

# %%
st.subheader("UNITS LEFT", divider="red")

# %%
need_to_reorder = df[df["UNITS LEFT"] < df["BREAK EVEN"]].loc[:, "PRODUCT"]

# %%
if len(need_to_reorder) > 0:
    items = "\n".join(f"* {name}" for name in need_to_reorder)

    st.error(f"We're running dangerously low on the items below:\n {items}")

# %%
""
""

# %%
st.altair_chart(
    # Layer 1: Bar chart.
    alt.Chart(df)
    .mark_bar(
        orient="horizontal",
    )
    .encode(
        x="UNITS LEFT",
        y="PRODUCT",
    )
    # Layer 2: Chart showing the reorder point.
    + alt.Chart(df)
    .mark_point(
        shape="diamond",
        filled=True,
        size=50,
        color="salmon",
        opacity=1,
    )
    .encode(
        x="BREAK EVEN",
        y="PRODUCT",
    ),
    use_container_width=True,
)

# %%
st.caption("NOTE: The :diamonds: location shows the reorder point.")

# %%
""
""
""

# %% [markdown]
# -----------------------------------------------------------------------------

# %%
st.subheader("Best sellers", divider="orange")

# %%
""
""

# %%
st.altair_chart(
    alt.Chart(df)
    .mark_bar(orient="horizontal")
    .encode(
        x="UNITS SOLD",
        y=alt.Y("PRODUCT").sort("-x"),
    ),
    use_container_width=True,
)
