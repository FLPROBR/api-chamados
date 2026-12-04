# API de Chamados

![CI](https://github.com/FLPROBR/api-chamados/actions/workflows/ci.yml/badge.svg)

API REST de chamados de suporte técnico com FastAPI e SQLite.

## Funcionalidades
- CRUD de chamados com validação Pydantic (título de 3 a 100 caracteres)
- Status `aberto`, `andamento` e `fechado`, com filtro por `?status=`
- Banco SQLite (stdlib), caminho configurável pela variável `DB_PATH` (padrão `chamados.db`)

## Instalação
pip install -r requirements.txt

## Uso
```
uvicorn main:app --reload
```
Documentação interativa: http://127.0.0.1:8000/docs

| Método | Rota | Descrição |
|---|---|---|
| POST | `/chamados` | Cria chamado (201) |
| GET | `/chamados` | Lista, com `?status=` opcional |
| GET | `/chamados/{id}` | Busca (404 se não existir) |
| PATCH | `/chamados/{id}/status` | Altera o status |
| DELETE | `/chamados/{id}` | Exclui (204) |

## Exemplo de saída
```
POST /chamados -> 201
{
  "id": 1,
  "titulo": "Impressora parada",
  "descricao": "Sala 2",
  "status": "aberto",
  "criado_em": "2026-12-04T14:01:27"
}
PATCH /chamados/1/status -> 200
{
  "id": 1,
  "titulo": "Impressora parada",
  "descricao": "Sala 2",
  "status": "andamento",
  "criado_em": "2026-12-04T14:01:27"
}
```

## Testes
pytest -q

## Relação com o curso
Aplica desenvolvimento de APIs e banco de dados na construção de um sistema de chamados de suporte.

## Autor
Filipe Ribeiro de Oliveira — [@FLPROBR](https://github.com/FLPROBR)
