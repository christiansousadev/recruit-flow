from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from vagas.views import quadro, cartao

urlpatterns = [
    path("entrar/", LoginView.as_view(template_name="login.html")),
    path("sair/", LogoutView.as_view()),
    path("", quadro),
    path("cartao/<int:chave>/", cartao),
]