from django.db import models
from django.contrib.auth.models import User

ETAPAS = ("Inscrição","Triagem","Entrevista","Proposta","Contratação","Desistência","Encerrada")


class Vaga(models.Model):
    codigo = models.CharField(primary_key=True, max_length=16)
    titulo = models.CharField(max_length=120)
    setor = models.CharField(max_length=80)
    abertura = models.DateField()
    responsavel = models.ForeignKey(User,on_delete=models.PROTECT)
    aberta = models.BooleanField(default=True)


class Pessoa(models.Model):
    codigo = models.CharField(primary_key=True,max_length=40)
    nome = models.CharField(max_length=100)


class Candidatura(models.Model):
    pessoa = models.ForeignKey(Pessoa,on_delete=models.PROTECT)
    vaga = models.ForeignKey(Vaga,on_delete=models.PROTECT)
    inscricao = models.DateTimeField()
    etapa = models.IntegerField(default=0)
    versao = models.IntegerField(default=1)

    class Meta:
        unique_together = ("pessoa","vaga")

    @property
    def titulo(self):
        return ETAPAS[self.etapa]

    @property
    def destinos(self):
        return [(i, ETAPAS[i]) for i in (self.etapa+1,5,6)] if self.etapa < 4 else []


class Evento(models.Model):
    candidatura = models.ForeignKey(Candidatura,on_delete=models.CASCADE)
    anterior = models.IntegerField(null=True)
    etapa = models.IntegerField()
    data = models.DateTimeField()
    autor = models.ForeignKey(User,on_delete=models.PROTECT)
    motivo = models.TextField()

    @property
    def titulo(self):
        return ETAPAS[self.etapa]


class Reuniao(models.Model):
    candidatura = models.ForeignKey(Candidatura,on_delete=models.CASCADE)
    entrevistador = models.ForeignKey(User,on_delete=models.PROTECT)
    inicio = models.DateTimeField()
    fim = models.DateTimeField()
    versao = models.IntegerField(default=1)
    ativa = models.BooleanField(default=True)
    realizada = models.BooleanField(default=False)


class Aviso(models.Model):
    reuniao = models.ForeignKey(Reuniao,on_delete=models.CASCADE)
    versao = models.IntegerField()
    tipo = models.CharField(max_length=24,default="agenda")
    inicio = models.DateTimeField()
    fim = models.DateTimeField()
    estado = models.CharField(max_length=24,default="pendente")

    class Meta:
        unique_together = ("reuniao","versao","tipo")


class Feedback(models.Model):
    reuniao = models.ForeignKey(Reuniao,on_delete=models.CASCADE)
    autor = models.ForeignKey(User,on_delete=models.PROTECT)
    competencia = models.CharField(max_length=80)
    observacao = models.TextField()
    pergunta = models.TextField()
    instante = models.DateTimeField(auto_now_add=True)
