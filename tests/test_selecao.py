from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import connections
from vagas.models import Candidatura, Reuniao, Vaga, Aviso
from vagas.servicos import abril, indicadores, agendar, mover
from vagas.tasks import entregar


@pytest.fixture
def demo(transactional_db):
    with patch("vagas.servicos.enviar"):
        call_command("carregar_demo")
        call_command("carregar_demo")
        yield User.objects.get(username="leo")


def test_funil(demo, client):
    dados = indicadores(Vaga.objects.get(),abril(16))
    assert [n for etapa,n in dados["funil"]] == [5,4,3,2,1]
    assert dados["realizadas"] == 2 and dados["media"] == "8 dias"
    client.force_login(demo)
    c = Candidatura.objects.get(pessoa_id="C05")
    assert client.get(f"/cartao/{c.pk}/").status_code == 403
    with pytest.raises(ValueError):
        mover(c.pk,c.versao,4,"pular etapas",demo,abril(15))


def test_concorrencia(demo):
    c = Candidatura.objects.get(pessoa_id="C03")
    def reservar(_):
        try:
            agendar(c,demo,abril(17),abril(17)+timedelta(hours=1))
            return True
        except ValueError:
            return False
        finally:
            connections.close_all()
    with ThreadPoolExecutor(2) as pool:
        assert sum(pool.map(reservar,range(2))) == 1


def test_agenda(demo):
    r = Reuniao.objects.get(realizada=False)
    c = r.candidatura
    with pytest.raises(ValueError):
        agendar(c,demo,r.inicio,r.fim)
    novo = agendar(c,demo,r.fim,r.fim+timedelta(minutes=30),r)
    for aviso in novo.aviso_set.all():
        entregar(aviso.pk)
        entregar(aviso.pk)
    assert novo.aviso_set.filter(estado="entregue").count() == 1
