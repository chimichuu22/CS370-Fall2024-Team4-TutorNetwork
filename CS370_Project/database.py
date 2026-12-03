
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
