campeao_ahri = {'nome': 'Ahri', 'classe': 'Mago', 'rota': 'Meio', 'tipo_dano': 'Magico'}


def test_criar_campeao(client, token):
    response = client.post('/campeoes', json=campeao_ahri, headers={'Authorization': token})
    dados = response.get_json()

    assert response.status_code == 201
    assert dados['nome'] == 'Ahri'


def test_criar_campeao_sem_token(client):
    response = client.post('/campeoes', json=campeao_ahri)

    assert response.status_code == 401


def test_listar_campeoes(client, token):
    client.post('/campeoes', json=campeao_ahri, headers={'Authorization': token})
    response = client.get('/campeoes')

    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_buscar_campeao_inexistente(client):
    response = client.get('/campeoes/99')

    assert response.status_code == 404


def test_atualizar_campeao(client, token):
    client.post('/campeoes', json=campeao_ahri, headers={'Authorization': token})
    novos_dados = {'nome': 'Ahri', 'classe': 'Assassino', 'rota': 'Meio', 'tipo_dano': 'Magico'}
    response = client.put('/campeoes/1', json=novos_dados, headers={'Authorization': token})

    assert response.status_code == 200
    assert response.get_json()['classe'] == 'Assassino'


def test_remover_campeao(client, token):
    client.post('/campeoes', json=campeao_ahri, headers={'Authorization': token})
    response = client.delete('/campeoes/1', headers={'Authorization': token})

    assert response.status_code == 204
