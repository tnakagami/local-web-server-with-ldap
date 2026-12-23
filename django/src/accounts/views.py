from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import TemplateView
from django.utils.translation import gettext_lazy
from django.urls import reverse_lazy
from utils.views import DjangoBreadcrumbsMixin
from . import models, forms
from config.env import get_env

class Index(DjangoBreadcrumbsMixin, TemplateView):
  template_name = 'accounts/index.html'
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name='accounts:index',
    title=gettext_lazy('Home'),
  )

  def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)
    context['asset_link'] = get_env('ASSET_SERVER_NAME')
    context['irc_link'] = get_env('IRC_SERVER_NAME')

    return context

class LoginPage(DjangoBreadcrumbsMixin, LoginView):
  template_name = 'accounts/login.html'
  redirect_authenticated_user = True
  form_class = forms.LoginForm
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name='accounts:login',
    title=gettext_lazy('Login'),
    parent_view_class=Index,
  )

class LogoutPage(LogoutView):
  next_page = reverse_lazy("accounts:index")
