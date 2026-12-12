import json
from pathlib import Path
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from vagas.models import Vaga
from vagas.servicos import abril, agendar, inscrever, mover


class Command(BaseCommand):
    @transaction.atomic
    def handle(self,*args,**kwargs):
        if Vaga.objects.filter(pk="V-22").exists():
            self.stdout.write("Demonstração já carregada.")
            return
        rh = User.objects.create_user("rh", password="local-rh", is_staff=True, first_name="Alice")
        leo = User.objects.create_user("leo",password="local-leo",first_name="Léo")
        vaga = Vaga.objects.create(codigo="V-22",titulo="Analista de implantação",setor="TI",
                                   abertura=abril(1).date(),responsavel=rh)
        for codigo,nome,dia,fluxo,agenda in json.loads(Path("dados/exemplo/processo.json").read_text()):
            c = inscrever(vaga,codigo,nome,rh,abril(dia))
            for etapa,d in fluxo:
                c = mover(c.pk,c.versao,etapa,"Movimento de exemplo",rh,abril(d))
                if etapa == 2 and agenda:
                    r = agendar(c,leo,abril(agenda),abril(agenda)+timedelta(hours=1))
                    if agenda < 15:
                        r.realizada = True
                        r.save()
        self.stdout.write("Cinco candidaturas carregadas.")
