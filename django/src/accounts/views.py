from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import ListView
from django.utils.translation import gettext_lazy
from django.urls import reverse_lazy
from utils.views import DjangoBreadcrumbsMixin
from . import models, forms
from config.env import get_env

class Index(DjangoBreadcrumbsMixin, ListView):
  model = models.PortalLink
  template_name = 'accounts/index.html'
  context_object_name = 'portal_links'
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name='accounts:index',
    title=gettext_lazy('Home'),
  )

  def get_queryset(self):
    return super().get_queryset().filter(is_active=True)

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
