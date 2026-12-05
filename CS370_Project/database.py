
import psycopg2
import streamlit as st
from psycopg2.pool import ThreadedConnectionPool


@st.cache_resource
def get_connection_pool():
    return ThreadedConnectionPool(
        minconn=1,
        maxconn=10,
        dsn=st.secrets["postgres"]["url"],
        sslmode="require",
        connect_timeout=10
    )


def get_connection():
    return get_connection_pool().getconn()


def release_connection(conn):
    if conn is not None:
        try:
            conn.rollback()
        except Exception:
            pass

        get_connection_pool().putconn(conn)

#creating table for meetings
def create_meeting_table(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tutoring_meeting (
                meeting_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                tutor_id INTEGER REFERENCES tutor(user_id),
                meeting_type VARCHAR(20) NOT NULL,
                meeting_details TEXT NOT NULL
            );
        """)
    conn.commit()