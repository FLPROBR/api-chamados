import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "teste.db"))
    with TestClient(app) as c:
        yield c


def test_criar(client):
    r = client.post("/chamados", json={"titulo": "Impressora parada", "descricao": "Sala 2"})
    assert r.status_code == 201
    assert r.json()["status"] == "aberto" and r.json()["id"] == 1


def test_listar_com_filtro(client):
    client.post("/chamados", json={"titulo": "Chamado A"})
    client.post("/chamados", json={"titulo": "Chamado B"})
    client.patch("/chamados/2/status", json={"status": "fechado"})
    assert len(client.get("/chamados").json()) == 2
    fechados = client.get("/chamados", params={"status": "fechado"}).json()
    assert [c["titulo"] for c in fechados] == ["Chamado B"]


def test_buscar_inexistente(client):
    assert client.get("/chamados/999").status_code == 404


def test_alterar_status(client):
    client.post("/chamados", json={"titulo": "Sem rede"})
    r = client.patch("/chamados/1/status", json={"status": "andamento"})
    assert r.status_code == 200 and r.json()["status"] == "andamento"
    assert client.patch("/chamados/1/status", json={"status": "xyz"}).status_code == 422


def test_excluir(client):
    client.post("/chamados", json={"titulo": "Excluir isto"})
    assert client.delete("/chamados/1").status_code == 204
    assert client.get("/chamados/1").status_code == 404
