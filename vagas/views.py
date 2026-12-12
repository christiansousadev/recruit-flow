from datetime import datetime, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .models import Aviso, Candidatura, ETAPAS, Feedback, Reuniao, Vaga
from .servicos import agora, agendar, cancelar, indicadores, inscrever, mover


def instante(texto):
    return timezone.make_aware(datetime.fromisoformat(texto))


@login_required
def quadro(request):
    if not request.user.is_staff:
        return render(request,"agenda.html",{"reunioes":Reuniao.objects.filter(entrevistador=request.user,ativa=True).order_by("inicio")})
    vagas = Vaga.objects.order_by("codigo")
    vaga = get_object_or_404(vagas,pk=request.GET.get("vaga","V-22"))
    if request.method == "POST":
        d = request.POST
        try:
            if d["acao"] == "vaga":
                vaga = Vaga.objects.create(codigo=d["codigo"].strip(),titulo=d["titulo"],setor=d["setor"],
                                          responsavel=request.user,abertura=timezone.localdate())
            elif d["acao"] == "fechar":
                vaga.aberta = False
                vaga.save(update_fields=["aberta"])
            else:
                inscrever(vaga,d["codigo"].strip(),d["nome"].strip(),request.user,agora(vaga))
        except (ValueError, IntegrityError):
            messages.error(request,"Confira nomes, códigos repetidos ou se a vaga está aberta.")
        return redirect("/?vaga="+vaga.pk)
    data = request.GET.get("corte",agora(vaga).date().isoformat())
    corte = instante(data)+timedelta(days=1)
    colunas = [(i,nome,vaga.candidatura_set.filter(etapa=i).select_related("pessoa").order_by("pessoa"))
               for i,nome in enumerate(ETAPAS)]
    return render(request,"quadro.html",dict(vaga=vaga, vagas=vagas, colunas=colunas, data=data,
                  **indicadores(vaga,corte)))


@login_required
def cartao(request,chave):
    c = get_object_or_404(Candidatura,pk=chave)
    reunioes = c.reuniao_set.all().order_by("-inicio")
    if not request.user.is_staff:
        reunioes = reunioes.filter(entrevistador=request.user,ativa=True)
        if not reunioes.exists():
            return HttpResponseForbidden()
    if request.method == "POST":
        d = request.POST
        try:
            if d["acao"] == "feedback":
                r = get_object_or_404(reunioes,pk=d["id"],ativa=True)
                Feedback.objects.create(reuniao=r,autor=request.user,competencia=d["competencia"],
                                        observacao=d["observacao"],pergunta=d["pergunta"])
                r.realizada = True
                r.save(update_fields=["realizada"])
            elif not request.user.is_staff:
                return HttpResponseForbidden()
            elif d["acao"] == "mover":
                mover(chave,int(d["versao"]),int(d["etapa"]),d["motivo"],request.user,agora(c.vaga))
            elif d["acao"] == "cancelar":
                cancelar(get_object_or_404(reunioes,pk=d["id"]))
            elif d["acao"] == "agendar":
                r = get_object_or_404(reunioes,pk=d["id"]) if d.get("id") else None
                entrevistador = r.entrevistador if r else get_object_or_404(User,pk=d["entrevistador"],is_staff=False)
                agendar(c,entrevistador,instante(d["inicio"]),instante(d["fim"]),r)
            messages.success(request,"Alteração registrada.")
        except ValueError as exc:
            messages.error(request,str(exc))
        return redirect(f"/cartao/{chave}/")
    return render(request,"cartao.html",dict(c=c,reunioes=reunioes,
        eventos=c.evento_set.order_by("-data","-pk"), entrevistadores=User.objects.filter(is_staff=False)))
