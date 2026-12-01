"""Testes adicionais de validação e padronização de respostas de erro."""


def test_criar_comunicado_remove_espacos_externos(client, h_admin):
    response = client.post(
        "/comunicados",
        json={"titulo": "  Aviso importante  ", "conteudo": "  Texto do aviso  "},
        headers=h_admin,
    )
    assert response.status_code == 201
    assert response.json()["titulo"] == "Aviso importante"
    assert response.json()["conteudo"] == "Texto do aviso"
    client.delete(f"/comunicados/{response.json()['id']}", headers=h_admin)


def test_conteudo_vazio_retorna_422_padronizado(client, h_admin):
    response = client.post(
        "/comunicados",
        json={"titulo": "Aviso", "conteudo": "   "},
        headers=h_admin,
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_titulo_acima_do_limite_retorna_422(client, h_admin):
    response = client.post(
        "/comunicados",
        json={"titulo": "A" * 201, "conteudo": "Texto"},
        headers=h_admin,
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_conteudo_acima_do_limite_retorna_422(client, h_admin):
    response = client.post(
        "/comunicados",
        json={"titulo": "Aviso", "conteudo": "A" * 10001},
        headers=h_admin,
    )
    assert response.status_code == 422


def test_atualizacao_sem_campos_retorna_422(client, h_admin, comunicado):
    response = client.put(
        f"/comunicados/{comunicado}",
        json={},
        headers=h_admin,
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_atualizacao_com_texto_em_branco_retorna_422(client, h_admin, comunicado):
    response = client.put(
        f"/comunicados/{comunicado}",
        json={"titulo": "   "},
        headers=h_admin,
    )
    assert response.status_code == 422


def test_campo_extra_na_atualizacao_retorna_422(client, h_admin, comunicado):
    response = client.put(
        f"/comunicados/{comunicado}",
        json={"perfil": "administrador"},
        headers=h_admin,
    )
    assert response.status_code == 422


def test_erro_404_tem_formato_padronizado(client, h_admin):
    response = client.get("/comunicados/999999", headers=h_admin)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
    assert response.json()["error"]["message"] == "Comunicado não encontrado"


def test_erro_401_tem_formato_padronizado(client):
    response = client.get("/comunicados")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"


def test_login_invalido_tem_formato_padronizado(client):
    response = client.post(
        "/auth/login",
        data={"username": "admin@connectplus.com", "password": "senha-incorreta"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"
