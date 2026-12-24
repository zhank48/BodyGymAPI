import os
from datetime import date

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from psycopg.rows import dict_row
from pydantic import BaseModel

load_dotenv()

app = FastAPI(title="Body Gym API")


def query(sql, params=()):
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        row_factory=dict_row,
    ) as conn:
        rows = conn.execute(sql, params).fetchall()
    if not rows:
        raise HTTPException(404, "Data tidak ditemukan")
    return rows


# Email ganda atau trainer_id yang tidak ada
@app.exception_handler(psycopg.IntegrityError)
def data_ditolak(request, exc):
    return JSONResponse({"detail": str(exc)}, status_code=400)


class Member(BaseModel):
    full_name: str
    email: str
    phone: str
    join_date: date
    trainer_id: int | None = None


# Soal 1: CRUD tabel members

@app.post("/members", status_code=201)
def create_member(m: Member):
    return query(
        "INSERT INTO members (full_name, email, phone, join_date, trainer_id) "
        "VALUES (%s, %s, %s, %s, %s) RETURNING *",
        (m.full_name, m.email, m.phone, m.join_date, m.trainer_id),
    )[0]


@app.get("/members")
def get_members():
    return query("SELECT * FROM members ORDER BY member_id")


@app.get("/members/{member_id}")
def get_member(member_id: int):
    return query("SELECT * FROM members WHERE member_id = %s", (member_id,))[0]


@app.put("/members/{member_id}")
def update_member(member_id: int, m: Member):
    return query(
        "UPDATE members SET full_name = %s, email = %s, phone = %s, "
        "join_date = %s, trainer_id = %s WHERE member_id = %s RETURNING *",
        (m.full_name, m.email, m.phone, m.join_date, m.trainer_id, member_id),
    )[0]


@app.delete("/members/{member_id}")
def delete_member(member_id: int):
    return query("DELETE FROM members WHERE member_id = %s RETURNING *", (member_id,))[0]


# Soal 2: tampil data tabel membership_plans

@app.get("/plans")
def get_plans():
    return query("SELECT * FROM membership_plans ORDER BY plan_id")


@app.get("/plans/{plan_id}")
def get_plan(plan_id: int):
    return query("SELECT * FROM membership_plans WHERE plan_id = %s", (plan_id,))[0]


# Soal 3: member dengan subscription-nya, satu baris per subscription

MEMBER_SUBSCRIPTION = """
    SELECT m.member_id, m.full_name, p.plan_name, s.start_date, s.end_date, s.status
    FROM members m
    LEFT JOIN subscriptions s ON s.member_id = m.member_id
    LEFT JOIN membership_plans p ON p.plan_id = s.plan_id
"""


@app.get("/member-subscriptions")
def get_member_subscriptions():
    return query(MEMBER_SUBSCRIPTION + "ORDER BY m.member_id, s.start_date")


@app.get("/member-subscriptions/{member_id}")
def get_member_subscription(member_id: int):
    return query(
        MEMBER_SUBSCRIPTION + "WHERE m.member_id = %s ORDER BY s.start_date",
        (member_id,),
    )
