from django.db import transaction
from config.celery import app
from .models import Aviso, Reuniao


@app.task
def entregar(chave):
    with transaction.atomic():
        original = Aviso.objects.get(pk=chave)
        reuniao = Reuniao.objects.select_for_update().get(pk=original.reuniao_id)
        aviso = Aviso.objects.select_for_update().get(pk=chave)
        if aviso.estado != "pendente":
            return
        aviso.estado = "entregue" if reuniao.ativa and aviso.versao == reuniao.versao else "substituído"
        aviso.save()


def enviar(chave):
    from kombu.exceptions import OperationalError
    try:
        entregar.apply_async(args=(chave,), retry=False)
    except OperationalError:
        # O comando reprocessar_avisos recupera o registro pendente.
        return False
    return True
