from django.core.management.base import BaseCommand
from vagas.models import Aviso
from vagas.tasks import enviar


class Command(BaseCommand):
    def handle(self,*args,**kwargs):
        for aviso in Aviso.objects.filter(estado="pendente"):
            self.stdout.write(f"{aviso.pk} enviado à fila: {enviar(aviso.pk)}")
