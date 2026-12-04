import os
import sqlite3
from contextlib import asynccontextmanager, closing
from datetime import datetime
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

Status = Literal["aberto", "andamento", "fechado"]


def conectar():
    con = sqlite3.connect(os.environ.get("DB_PATH", "chamados.db"))
    con.row_factory = sqlite3.Row
    return con


def criar_tabela():
    with closing(conectar()) as con, con:
        con.execute("""CREATE TABLE IF NOT EXISTS chamados (
            id INTEGER PRIMARY KEY AUTOINCREMENT, titulo TEXT NOT NULL, descricao TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'aberto', criado_em TEXT NOT NULL)""")


@asynccontextmanager
async def lifespan(app):
    criar_tabela()
    yield


app = FastAPI(title="API de Chamados", lifespan=lifespan)


class ChamadoNovo(BaseModel):
    titulo: str = Field(min_length=3, max_length=100)
    descricao: str = ""


class StatusNovo(BaseModel):
    status: Status


def _buscar(con, id):
    linha = con.execute("SELECT * FROM chamados WHERE id = ?", (id,)).fetchone()
    if linha is None:
        raise HTTPException(404, "Chamado não encontrado")
    return dict(linha)


@app.post("/chamados", status_code=201)
def criar(c: ChamadoNovo):
    with closing(conectar()) as con, con:
        cur = con.execute("INSERT INTO chamados (titulo, descricao, criado_em) VALUES (?, ?, ?)",
                          (c.titulo, c.descricao, datetime.now().isoformat(timespec="seconds")))
        return _buscar(con, cur.lastrowid)


@app.get("/chamados")
def listar(status: Optional[Status] = None):
    with closing(conectar()) as con:
        if status:
            linhas = con.execute("SELECT * FROM chamados WHERE status = ? ORDER BY id", (status,))
        else:
            linhas = con.execute("SELECT * FROM chamados ORDER BY id")
        return [dict(l) for l in linhas]


@app.get("/chamados/{id}")
def obter(id: int):
    with closing(conectar()) as con:
        return _buscar(con, id)


@app.patch("/chamados/{id}/status")
def alterar_status(id: int, s: StatusNovo):
    with closing(conectar()) as con, con:
        _buscar(con, id)
        con.execute("UPDATE chamados SET status = ? WHERE id = ?", (s.status, id))
        return _buscar(con, id)


@app.delete("/chamados/{id}", status_code=204)
def excluir(id: int):
    with closing(conectar()) as con, con:
        _buscar(con, id)
        con.execute("DELETE FROM chamados WHERE id = ?", (id,))
    return Response(status_code=204)
