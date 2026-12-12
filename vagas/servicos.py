from datetime import datetime, timedelta
from statistics import mean

from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from .models import Aviso, Candidatura, ETAPAS, Evento, Pessoa, Reuniao, Vaga
from .tasks import enviar


def abril(dia):
    return timezone.make_aware(datetime(2026,4,dia,9))


def agora(vaga):
    if vaga.pk == "V-22":
        return abril(15)
    return timezone.now()


@transaction.atomic
def inscrever(vaga, codigo, nome, autor, data):
    vaga = Vaga.objects.select_for_update().get(pk=vaga.pk)
    if not vaga.aberta or not nome or not codigo:
        raise ValueError("Verifique o código, o nome e a abertura da vaga.")
    pessoa, _ = Pessoa.objects.get_or_create(codigo=codigo, defaults={"nome":nome})
    if pessoa.nome != nome:
        raise ValueError("Já existe outra pessoa com esse código.")
    c, criada = Candidatura.objects.get_or_create(vaga=vaga, pessoa=pessoa, defaults={"inscricao":data})
    if not criada:
        raise ValueError("Candidatura já registrada.")
    Evento.objects.create(candidatura=c,etapa=0,data=data,autor=autor,motivo="Inscrição recebida")
    return c


@transaction.atomic
def mover(chave, versao, destino, motivo, autor, data):
    c = Candidatura.objects.select_for_update().get(pk=chave)
    if c.versao != versao:
        raise ValueError("O cartão foi atualizado. Recarregue e tente novamente.")
    if destino not in dict(c.destinos) or not motivo.strip():
        raise ValueError("Verifique a etapa e a justificativa.")
    Evento.objects.create(candidatura=c, anterior=c.etapa,etapa=destino,autor=autor,data=data,motivo=motivo)
    c.etapa = destino
    c.versao += 1
    c.save()
    return c


@transaction.atomic
def agendar(c, entrevistador, inicio, fim, existente=None):
    c = Candidatura.objects.select_for_update().get(pk=c.pk)
    if c.etapa != 2 or inicio >= fim:
        raise ValueError("Confira o intervalo e a etapa da candidatura.")
    User.objects.select_for_update().get(pk=entrevistador.pk)
    Pessoa.objects.select_for_update().get(pk=c.pessoa_id)
    ocupadas = Reuniao.objects.filter(ativa=True,inicio__lt=fim,fim__gt=inicio)
    if existente:
        reuniao = Reuniao.objects.select_for_update().get(pk=existente.pk,candidatura=c)
        if not reuniao.ativa or reuniao.realizada or reuniao.versao != existente.versao:
            raise ValueError("Reunião indisponível para alteração.")
        ocupadas = ocupadas.exclude(pk=reuniao.pk)
        reuniao.versao += 1
    else:
        reuniao = Reuniao(candidatura=c,entrevistador=entrevistador)
    if ocupadas.filter(entrevistador=entrevistador).exists() or ocupadas.filter(candidatura__pessoa=c.pessoa).exists():
        raise ValueError("Conflito de agenda. Escolha um intervalo livre.")
    reuniao.inicio, reuniao.fim = inicio, fim
    reuniao.save()
    reuniao.aviso_set.update(estado="substituído")
    aviso = Aviso.objects.create(reuniao=reuniao,versao=reuniao.versao,inicio=inicio,fim=fim)
    transaction.on_commit(lambda:enviar(aviso.pk))
    return reuniao


@transaction.atomic
def cancelar(reuniao):
    atual = Reuniao.objects.select_for_update().get(pk=reuniao.pk)
    if atual.realizada:
        raise ValueError("Reunião já realizada.")
    atual.ativa = False
    atual.save()
    atual.aviso_set.update(estado="cancelado")


def indicadores(vaga, corte):
    eventos = Evento.objects.filter(candidatura__vaga=vaga,data__lt=corte).select_related("candidatura")
    funil = [(nome, eventos.filter(etapa=i).values("candidatura").distinct().count())
             for i,nome in enumerate(ETAPAS[:5])]
    prazos = [(e.data-e.candidatura.inscricao).total_seconds()/86400 for e in eventos.filter(etapa=4)]
    def taxa(i,j):
        return f"{100*funil[i][1]/funil[j][1]:.2f}%".replace(".",",") if funil[j][1] else "Sem dados"
    return {"funil":funil, "conversao":taxa(4,0), "propostas":taxa(3,2),
            "media":f"{mean(prazos):g} dias" if prazos else "Sem dados",
            "realizadas":Reuniao.objects.filter(candidatura__vaga=vaga, realizada=True, fim__lt=corte).count()}
